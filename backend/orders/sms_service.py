import os
import logging

logger = logging.getLogger(__name__)


def send_real_sms_otp(phone_number: str, otp_code: str) -> dict:
    """
    Sends a real SMS OTP to +251... numbers via Africa's Talking or Twilio
    without requiring a direct Ethio telecom enterprise contract.
    """
    provider = os.getenv('SMS_PROVIDER', 'console').lower().strip()
    message_body = (
        f"Meseret Express Delivery: Your verification code is {otp_code}. "
        f"Valid for 5 minutes."
    )

    # 1. Africa's Talking SMS Gateway
    if provider == 'africastalking':
        api_key = os.getenv('AT_API_KEY', '').strip()
        username = os.getenv('AT_USERNAME', 'sandbox').strip()
        sender_id = os.getenv('AT_SENDER_ID', '').strip() or None

        if api_key and not api_key.startswith('your_'):
            try:
                import africastalking
                africastalking.initialize(username, api_key)
                sms = africastalking.SMS
                response = sms.send(message_body, [phone_number], sender_id)
                logger.info(f"[Africa's Talking SMS Sent] {response}")
                return {
                    'delivered': True,
                    'provider': 'africastalking',
                    'raw_response': str(response),
                }
            except Exception as exc:
                logger.error(f"Africa's Talking SMS error: {exc}")
                return {'delivered': False, 'provider': 'africastalking', 'error': str(exc)}

    # 2. Twilio SMS Gateway
    elif provider == 'twilio':
        sid = os.getenv('TWILIO_ACCOUNT_SID', '').strip()
        token = os.getenv('TWILIO_AUTH_TOKEN', '').strip()
        from_num = os.getenv('TWILIO_PHONE_NUMBER', '').strip()

        if sid and token and not sid.startswith('your_'):
            try:
                from twilio.rest import Client
                client = Client(sid, token)
                msg = client.messages.create(
                    body=message_body,
                    from_=from_num,
                    to=phone_number,
                )
                logger.info(f"[Twilio SMS Sent] SID: {msg.sid}")
                return {
                    'delivered': True,
                    'provider': 'twilio',
                    'sid': msg.sid,
                }
            except Exception as exc:
                logger.error(f"Twilio SMS error: {exc}")
                return {'delivered': False, 'provider': 'twilio', 'error': str(exc)}

    # 3. Fallback Console Mode (if API keys are not yet configured)
    print(f"[Meseret Express SMS Console] To {phone_number}: {message_body}")
    return {'delivered': False, 'provider': 'console'}