from django.conf import settings
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import SMSOTPVerification  # እንደ models.py ስምዎ ያረጋግጡ
from .sms_service import send_real_sms_otp  # send_real_sms_otp ያለበትን ፋይል ያረጋግጡ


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