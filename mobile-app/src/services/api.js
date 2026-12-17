import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

// Use EXPO_PUBLIC_API_URL in production builds (e.g., https://your-backend.onrender.com)
// Falls back to local backend when running locally
const rawBaseUrl =
  process.env.EXPO_PUBLIC_API_URL || 'http://127.0.0.1:8000';

const cleanBaseUrl = rawBaseUrl.replace(/\/+$/, '').replace(/\/api$/, '');
export const API_URL = `${cleanBaseUrl}/api`;

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 20000,
});

api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;