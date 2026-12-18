from django.conf import settings
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import SMSOTPVerification  # እንደ models.py ስምዎ ያረጋግጡ
from .sms_service import send_real_sms_otp  # send_real_sms_otp ያለበትን ፋይል ያረጋግጡ


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def request_sms_otp(request):
    phone_number = request.data.get('phone_number', '').strip()
    if not phone_number:
        return Response({'detail': 'Phone number is required.'}, status=status.HTTP_400_BAD_REQUEST)

    otp_obj = SMSOTPVerification.generate_otp(phone_number)

    # Try sending real SMS via Africa's Talking or Twilio
    sms_result = send_real_sms_otp(phone_number, otp_obj.otp_code)

    # In production (DEBUG=False), never expose OTP in API response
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

    # Only show dev preview when running locally with DEBUG=True
    if not sms_result.get('delivered') and settings.DEBUG:
        response_payload['dev_otp_preview'] = otp_obj.otp_code

    return Response(response_payload, status=status.HTTP_200_OK)