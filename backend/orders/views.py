from django.conf import settings
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import SMSOTPVerification
from .sms_service import send_real_sms_otp


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    if not phone_number:
        return Response({'detail': 'Phone number is required.'}, status=status.HTTP_400_BAD_REQUEST)

    otp_obj = SMSOTPVerification.generate_otp(phone_number)
    sms_result = send_real_sms_otp(phone_number, otp_obj.otp_code)

    if not sms_result.get('delivered') and not settings.DEBUG:
        return Response(
            {'detail': 'Failed to send SMS verification code. Please check SMS configuration or try again later.'},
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

    if not otp_obj:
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