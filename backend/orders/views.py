import math
import uuid

from django.conf import settings
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import DeliveryOrder, OrderTrackingEvent, SMSOTPVerification
from .serializers import DeliveryOrderSerializer, OrderTrackingEventSerializer
from .sms_service import send_real_sms_otp


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    earth_radius_km = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(earth_radius_km * c, 2)


def _calculate_delivery_fee_etb(distance_km: float, weight_kg: float, delivery_type: str) -> float:
    base_fee = 120.0 if delivery_type == 'EXPRESS_SAME_DAY' else 80.0
    distance_fee = max(distance_km, 1.0) * 18.0
    weight_fee = max(weight_kg - 1.0, 0.0) * 15.0
    return round(base_fee + distance_fee + weight_fee, 2)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    if not phone_number:
        return Response(
            {'detail': 'Phone number is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    otp_obj = SMSOTPVerification.generate_otp(phone_number)
    sms_result = send_real_sms_otp(phone_number, otp_obj.otp_code)

    if not sms_result.get('delivered') and not settings.DEBUG:
        return Response(
            {
                'detail': (
                    'Failed to send SMS verification code. '
                    'Please check SMS configuration or try again later.'
                )
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    response_payload = {
        'message': f'OTP verification code sent via SMS to {phone_number}.',
        'phone_number': phone_number,
        'sms_provider': sms_result.get('provider'),
        'real_sms_sent': sms_result.get('delivered', False),
        'expires_in_seconds': 300,
    }

    if not sms_result.get('delivered') and settings.DEBUG:
        response_payload['dev_otp_preview'] = otp_obj.otp_code

    return Response(response_payload, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    otp_code = str(request.data.get('otp_code', '')).strip()

    if not phone_number or not otp_code:
        return Response(
            {'detail': 'Phone number and OTP code are required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    otp_obj = (
        SMSOTPVerification.objects.filter(
            phone_number=phone_number,
            otp_code=otp_code,
            is_verified=False,
        )
        .order_by('-created_at')
        .first()
    )

    if not otp_obj or not otp_obj.is_valid():
        return Response(
            {'detail': 'Invalid or expired OTP code.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    otp_obj.is_verified = True
    otp_obj.save(update_fields=['is_verified'])

    return Response(
        {'verified': True, 'message': 'OTP verified successfully.'},
        status=status.HTTP_200_OK,
    )


class DeliveryOrderViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryOrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        base_qs = DeliveryOrder.objects.select_related('customer', 'courier').prefetch_related(
            'tracking_events'
        )
        if getattr(user, 'role', None) == 'DISPATCHER' or user.is_staff:
            return base_qs
        if getattr(user, 'role', None) == 'COURIER':
            return base_qs.filter(courier=user)
        return base_qs.filter(customer=user)

    def perform_create(self, serializer):
        validated = serializer.validated_data
        distance_km = _haversine_km(
            validated['pickup_lat'],
            validated['pickup_lng'],
            validated['destination_lat'],
            validated['destination_lng'],
        )
        weight_kg = validated.get('package_weight_kg', 1.0)
        delivery_type = validated.get('delivery_type', 'EXPRESS_SAME_DAY')
        fee = _calculate_delivery_fee_etb(distance_km, weight_kg, delivery_type)

        tracking_number = f"MSD-{timezone.now().strftime('%y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

        order = serializer.save(
            customer=self.request.user,
            tracking_number=tracking_number,
            distance_km=distance_km,
            delivery_fee_etb=fee,
            current_lat=validated['pickup_lat'],
            current_lng=validated['pickup_lng'],
        )

        OrderTrackingEvent.objects.create(
            order=order,
            status=order.status,
            latitude=validated['pickup_lat'],
            longitude=validated['pickup_lng'],
            note='Order created and queued for dispatch.',
        )

    @action(detail=True, methods=['post'], url_path='tracking-events')
    def add_tracking_event(self, request, pk=None):
        order = self.get_object()
        lat = request.data.get('latitude', order.current_lat or order.pickup_lat)
        lng = request.data.get('longitude', order.current_lng or order.pickup_lng)
        new_status = request.data.get('status', order.status)
        note = request.data.get('note', f'Status updated to {new_status}.')

        event = OrderTrackingEvent.objects.create(
            order=order,
            status=new_status,
            latitude=lat,
            longitude=lng,
            note=note,
        )

        order.status = new_status
        order.current_lat = lat
        order.current_lng = lng
        order.save(update_fields=['status', 'current_lat', 'current_lng', 'updated_at'])

        return Response(
            OrderTrackingEventSerializer(event).data,
            status=status.HTTP_201_CREATED,
        )