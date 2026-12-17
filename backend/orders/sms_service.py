import os
import logging

logger = logging.getLogger(__name__)


def send_real_sms_otp(phone_number: str, otp_code: str) -> dict:
    """
    Sends a real SMS OTP via Africa's Talking or Twilio.
    Verifies gateway response status so 'delivered' is True only when accepted.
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

        if not api_key or api_key.startswith('your_'):
            logger.warning("Africa's Talking AT_API_KEY is missing or placeholder.")
            return {'delivered': False, 'provider': 'africastalking', 'error': 'Missing AT_API_KEY'}

        try:
            import africastalking
            africastalking.initialize(username, api_key)
            sms = africastalking.SMS
            response = sms.send(message_body, [phone_number], sender_id)
            logger.info(f"[Africa's Talking SMS Response] {response}")

            recipients = (
                response.get('SMSMessageData', {}).get('Recipients', [])
                if isinstance(response, dict)
                else []
            )
            if recipients:
                first = recipients[0]
                status_text = str(first.get('status', '')).lower()
                status_code = str(first.get('statusCode', ''))
                is_ok = status_text == 'success' or status_code == '101'
                return {
                    'delivered': is_ok,
                    'provider': 'africastalking',
                    'status': first.get('status'),
                    'raw_response': str(response),
                }

            return {
                'delivered': False,
                'provider': 'africastalking',
                'error': 'No recipient status returned',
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

        if not sid or not token or not from_num or sid.startswith('your_'):
            logger.warning("Twilio credentials or TWILIO_PHONE_NUMBER missing.")
            return {'delivered': False, 'provider': 'twilio', 'error': 'Missing Twilio config'}

        try:
            from twilio.rest import Client
            client = Client(sid, token)
            msg = client.messages.create(
                body=message_body,
                from_=from_num,
                to=phone_number,
            )
            logger.info(f"[Twilio SMS Sent] SID: {msg.sid}, Status: {msg.status}")
            delivered = msg.status not in ('failed', 'undelivered', 'canceled')
            return {
                'delivered': delivered,
                'provider': 'twilio',
                'sid': msg.sid,
                'status': msg.status,
            }
        except Exception as exc:
            logger.error(f"Twilio SMS error: {exc}")
            return {'delivered': False, 'provider': 'twilio', 'error': str(exc)}

    # 3. Fallback Console Mode (Local development only)
    print(f"[Meseret Express SMS Console] To {phone_number}: {message_body}")
    return {'delivered': False, 'provider': 'console'}