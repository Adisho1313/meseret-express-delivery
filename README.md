# Meseret Express Delivery App — Order Management System
**Client:** Meseret Express Delivery  
**Technologies:** React Native (Expo), Django REST Framework, Djoser (JWT Auth), SMS OTP Verification, OpenStreetMap (Leaflet), Firebase

---

## Project Structure
```text
meseret-express-delivery/
├── backend/                  # Django REST Framework + Djoser + SMS OTP + Firebase Sync
│   ├── core/                 # Settings, Djoser & JWT URLs
│   ├── orders/               # User, SMSOTPVerification, DeliveryOrder, OpenStreetMap Haversine & GPS Step API
│   ├── manage.py
│   └── requirements.txt
├── mobile-app/               # React Native (Expo) Mobile Application
│   ├── src/
│   │   ├── components/       # OpenStreetMapView (Interactive Leaflet Map)
│   │   ├── screens/          # OtpLoginScreen, CreateOrderWizardScreen, OrderTrackingScreen
│   │   └── services/         # Axios JWT client & Firebase config
│   ├── App.js
│   └── package.json
└── README.md
```

---

## Step 1: Run the Django + Djoser Backend (VS Code Terminal 1)
```bash
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations orders
python manage.py migrate
python manage.py seed_orders
python manage.py runserver 8000
```

---

## Step 2: Run the React Native Mobile App (VS Code Terminal 2)
```bash
cd mobile-app
npm install
npx expo start
```
* Press **`w`** to launch immediately in your browser, **`a`** for Android Emulator, or scan the QR code with **Expo Go** on your phone.
* **Demo SMS OTP Login:** Enter `+251911223344`, tap **Send SMS Verification OTP**, and the generated 6-digit OTP auto-fills for instant verification.
