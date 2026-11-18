import os
import logging

logger = logging.getLogger(__name__)

_firebase_initialized = False


def sync_order_to_firebase(order):
    """
    Publishes real-time order status & OpenStreetMap GPS telemetry to Firebase Realtime DB / Firestore
    when FIREBASE_CREDENTIALS_PATH is configured; safely logs in local offline mode.
    """
    global _firebase_initialized
    cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH', '')

    payload = {
        'tracking_number': order.tracking_number,
        'status': order.status,
        'current_lat': order.current_lat,
        'current_lng': order.current_lng,
        'estimated_minutes': order.estimated_minutes,
        'updated_at': order.updated_at.isoformat() if order.updated_at else None,
    }

    if not cred_path or not os.path.exists(cred_path):
        logger.info(f"[Firebase Local Stream Simulation] {payload}")
        return payload

    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not _firebase_initialized and not firebase_admin._apps:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            _firebase_initialized = True

        db = firestore.client()
        db.collection('active_deliveries').document(order.tracking_number).set(payload, merge=True)
    except Exception as exc:
        logger.warning(f"Firebase sync skipped: {exc}")

    return payload
