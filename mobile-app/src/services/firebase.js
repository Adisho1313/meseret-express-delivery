import { initializeApp } from 'firebase/app';
import { getFirestore } from 'firebase/firestore';

// Replace with your Firebase project config to enable live cloud push updates
const firebaseConfig = {
  apiKey: 'AIzaSyDemoMeseretExpressKey2026',
  authDomain: 'meseret-express-delivery.firebaseapp.com',
  projectId: 'meseret-express-delivery',
  storageBucket: 'meseret-express-delivery.appspot.com',
  messagingSenderId: '102938475610',
  appId: '1:102938475610:web:abcdef123456',
};

const app = initializeApp(firebaseConfig);
export const firestoreDb = getFirestore(app);
export default app;
