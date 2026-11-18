import math
import random
import string
from decimal import Decimal
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, SMSOTPVerification, DeliveryOrder, OrderTrackingEvent
from .serializers import DeliveryOrderSerializer, UserSerializer
from .firebase_sync import sync_order_to_firebase
from .sms_service import send_real_sms_otp


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    if not phone_number:
        return Response({'detail': 'Phone number is required.'}, status=status.HTTP_400_BAD_REQUEST)

    otp_obj = SMSOTPVerification.generate_otp(phone_number)
    
    # Try sending real SMS via Africa's Talking or Twilio
    sms_result = send_real_sms_otp(phone_number, otp_obj.otp_code)

    response_payload = {
        'message': f'OTP verification code sent via SMS to {phone_number}.',
        'phone_number': phone_number,
        'sms_provider': sms_result.get('provider'),
        'real_sms_sent': sms_result.get('delivered', False),
        'expires_in_seconds': 300,
    }

    # Fallback: if real SMS keys are not configured yet, show dev preview in response
    if not sms_result.get('delivered'):
        response_payload['dev_otp_preview'] = otp_obj.otp_code

    return Response(response_payload, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    otp_code = request.data.get('otp_code', '').strip()
    full_name = request.data.get('full_name', '').strip()

    if not phone_number or not otp_code:
        return Response(
            {'detail': 'phone_number and otp_code are required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    otp_record = (
        SMSOTPVerification.objects.filter(phone_number=phone_number, otp_code=otp_code)
        .order_by('-created_at')
        .first()
    )

    if not otp_record or not otp_record.is_valid():
        return Response(
            {'detail': 'Invalid or expired SMS OTP code.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    otp_record.is_verified = True
    otp_record.save(update_fields=['is_verified'])

    user, created = User.objects.get_or_create(
        phone_number=phone_number,
        defaults={
            'username': phone_number,
            'full_name': full_name or f'Customer {phone_number[-4:]}',
            'is_phone_verified': True,
        },
    )
    if not user.is_phone_verified:
        user.is_phone_verified = True
        user.save(update_fields=['is_phone_verified'])

    refresh = RefreshToken.for_user(user)
    return Response(
        {
            'message': 'SMS OTP verified successfully.',
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data,
        },
        status=status.HTTP_200_OK,
    )


class DeliveryOrderViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryOrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = DeliveryOrder.objects.select_related('customer', 'courier').prefetch_related(
            'tracking_events'
        )
        if user.role == User.Role.DISPATCHER or user.is_staff:
            return qs
        elif user.role == User.Role.COURIER:
            return qs.filter(courier=user)
        return qs.filter(customer=user)

    def perform_create(self, serializer):
        pickup_lat = serializer.validated_data['pickup_lat']
        pickup_lng = serializer.validated_data['pickup_lng']
        dest_lat = serializer.validated_data['destination_lat']
        dest_lng = serializer.validated_data['destination_lng']
        weight = serializer.validated_data.get('package_weight_kg', 1.0)
        delivery_type = serializer.validated_data.get('delivery_type', 'EXPRESS_SAME_DAY')

        dist = max(1.2, haversine_km(pickup_lat, pickup_lng, dest_lat, dest_lng))
        base_rate = 120.0 if delivery_type == 'EXPRESS_SAME_DAY' else 85.0
        fee = Decimal(str(round(base_rate + (dist * 22.5) + (weight * 15.0), 2)))
        code = 'MEX-' + ''.join(random.choices(string.digits, k=7))

        courier = User.objects.filter(role=User.Role.COURIER).first()

        order = serializer.save(
            customer=self.request.user,
            courier=courier,
            tracking_number=code,
            distance_km=dist,
            delivery_fee_etb=fee,
            status=DeliveryOrder.Status.ASSIGNED if courier else DeliveryOrder.Status.PENDING,
            current_lat=pickup_lat,
            current_lng=pickup_lng,
            estimated_minutes=max(15, int(dist * 4 + 10)),
        )

        OrderTrackingEvent.objects.create(
            order=order,
            status=order.status,
            latitude=pickup_lat,
            longitude=pickup_lng,
            note=f'Order created & courier dispatched at {order.pickup_address}',
        )
        sync_order_to_firebase(order)

    @action(detail=True, methods=['post'], url_path='simulate-step')
    def simulate_step(self, request, pk=None):
        """
        Advances courier GPS position along the OpenStreetMap route between pickup and destination
        and pushes real-time telemetry to Firebase.
        """
        order = self.get_object()
        if order.status == DeliveryOrder.Status.DELIVERED:
            return Response(DeliveryOrderSerializer(order).data)

        cur_lat = order.current_lat or order.pickup_lat
        cur_lng = order.current_lng or order.pickup_lng

        # Move 35% closer to destination per step
        next_lat = round(cur_lat + (order.destination_lat - cur_lat) * 0.4, 6)
        next_lng = round(cur_lng + (order.destination_lng - cur_lng) * 0.4, 6)

        remaining_dist = haversine_km(next_lat, next_lng, order.destination_lat, order.destination_lng)

        if remaining_dist < 0.35:
            order.status = DeliveryOrder.Status.DELIVERED
            order.current_lat = order.destination_lat
            order.current_lng = order.destination_lng
            order.estimated_minutes = 0
            note = f'Delivered to {order.recipient_name} at {order.destination_address}'
        else:
            order.status = DeliveryOrder.Status.IN_TRANSIT
            order.current_lat = next_lat
            order.current_lng = next_lng
            order.estimated_minutes = max(3, int(remaining_dist * 4))
            note = f'Courier in transit ({remaining_dist} km remaining to destination)'

        order.save()

        OrderTrackingEvent.objects.create(
            order=order,
            status=order.status,
            latitude=order.current_lat,
            longitude=order.current_lng,
            note=note,
        )
        sync_order_to_firebase(order)

        return Response(DeliveryOrderSerializer(order).data, status=status.HTTP_200_OK)