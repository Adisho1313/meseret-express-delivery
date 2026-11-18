import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import api from '../services/api';

export default function OtpLoginScreen({ onAuthSuccess }) {
  const [step, setStep] = useState(1); // 1 = Enter Phone, 2 = Enter SMS OTP
  const [phoneNumber, setPhoneNumber] = useState('+251913136056');
  const [fullName, setFullName] = useState('Adem Assen');
  const [otpCode, setOtpCode] = useState('');
  const [devPreview, setDevPreview] = useState('');
  const [isRealSms, setIsRealSms] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleRequestOtp = async () => {
    if (!phoneNumber.trim()) return;
    setLoading(true);
    try {
      const res = await api.post('/otp/request/', { phone_number: phoneNumber });
      
      if (res.data.real_sms_sent) {
        setIsRealSms(true);
        setDevPreview('');
        setOtpCode(''); // User enters real SMS received on their phone
      } else {
        setIsRealSms(false);
        setDevPreview(res.data.dev_otp_preview || '');
        setOtpCode(res.data.dev_otp_preview || '');
      }
      setStep(2);
    } catch (err) {
      Alert.alert(
        'Connection Error',
        'Could not reach Meseret Express Django server on port 8000.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOtp = async () => {
    setLoading(true);
    try {
      const res = await api.post('/otp/verify/', {
        phone_number: phoneNumber,
        otp_code: otpCode,
        full_name: fullName,
      });
      await AsyncStorage.setItem('access_token', res.data.access);
      await AsyncStorage.setItem('refresh_token', res.data.refresh);
      await AsyncStorage.setItem('user_profile', JSON.stringify(res.data.user));
      onAuthSuccess(res.data.user);
    } catch (err) {
      Alert.alert('Verification Failed', err.response?.data?.detail || 'Invalid OTP code');
    } finally {
      setLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.card}>
        <Text style={styles.brand}>MESERET EXPRESS DELIVERY</Text>
        <Text style={styles.subtitle}>Fast & Reliable Courier • SMS OTP & Djoser Auth</Text>

        {step === 1 ? (
          <>
            <Text style={styles.label}>Full Name</Text>
            <TextInput
              style={styles.input}
              value={fullName}
              onChangeText={setFullName}
              placeholder="Enter your full name"
            />

            <Text style={styles.label}>Phone Number (Ethiopia)</Text>
            <TextInput
              style={styles.input}
              value={phoneNumber}
              onChangeText={setPhoneNumber}
              keyboardType="phone-pad"
              placeholder="+251913136056"
            />

            <TouchableOpacity style={styles.primaryBtn} onPress={handleRequestOtp} disabled={loading}>
              {loading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.btnText}>Send SMS Verification OTP</Text>
              )}
            </TouchableOpacity>
          </>
        ) : (
          <>
            <Text style={styles.infoBanner}>
              {isRealSms
                ? `Real SMS OTP successfully sent via Gateway to ${phoneNumber}.`
                : `SMS OTP sent to ${phoneNumber}. (Dev Demo Code: ${devPreview})`}
            </Text>

            <Text style={styles.label}>6-Digit SMS OTP Code</Text>
            <TextInput
              style={[styles.input, styles.otpInput]}
              value={otpCode}
              onChangeText={setOtpCode}
              keyboardType="number-pad"
              maxLength={6}
              placeholder="------"
            />

            <TouchableOpacity style={styles.primaryBtn} onPress={handleVerifyOtp} disabled={loading}>
              {loading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.btnText}>Verify & Enter App</Text>
              )}
            </TouchableOpacity>

            <TouchableOpacity onPress={() => setStep(1)} style={styles.linkBtn}>
              <Text style={styles.linkText}>Change Phone Number</Text>
            </TouchableOpacity>
          </>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
    justifyContent: 'center',
    padding: 20,
  },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 24,
    shadowColor: '#000',
    shadowOpacity: 0.15,
    shadowRadius: 12,
    elevation: 6,
  },
  brand: {
    fontSize: 20,
    fontWeight: '800',
    color: '#059669',
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 12,
    color: '#64748b',
    textAlign: 'center',
    marginTop: 4,
    marginBottom: 22,
  },
  label: {
    fontSize: 12,
    fontWeight: '600',
    color: '#334155',
    marginBottom: 6,
  },
  input: {
    borderWidth: 1,
    borderColor: '#cbd5e1',
    borderRadius: 10,
    paddingHorizontal: 14,
    paddingVertical: 11,
    fontSize: 15,
    marginBottom: 14,
    color: '#0f172a',
  },
  otpInput: {
    textAlign: 'center',
    letterSpacing: 8,
    fontSize: 20,
    fontWeight: '700',
  },
  primaryBtn: {
    backgroundColor: '#059669',
    borderRadius: 10,
    paddingVertical: 14,
    alignItems: 'center',
    marginTop: 4,
  },
  btnText: {
    color: '#ffffff',
    fontWeight: '700',
    fontSize: 15,
  },
  infoBanner: {
    backgroundColor: '#ecfdf5',
    color: '#065f46',
    padding: 10,
    borderRadius: 8,
    fontSize: 12,
    marginBottom: 14,
    textAlign: 'center',
  },
  linkBtn: {
    marginTop: 14,
    alignItems: 'center',
  },
  linkText: {
    color: '#0284c7',
    fontSize: 13,
    fontWeight: '600',
  },
});