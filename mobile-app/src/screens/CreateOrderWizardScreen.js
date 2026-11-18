import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  Alert,
  ActivityIndicator,
} from 'react-native';
import OpenStreetMapView from '../components/OpenStreetMapView';
import api from '../services/api';

const PRESET_HUBS = [
  { name: 'Bole Medhanialem', lat: 8.9984, lng: 38.7869 },
  { name: 'Mexico Square', lat: 9.0103, lng: 38.7445 },
  { name: 'CMC Michael', lat: 9.0195, lng: 38.8472 },
  { name: 'Piazza (Arada)', lat: 9.0358, lng: 38.7523 },
];

export default function CreateOrderWizardScreen({ user, onOrderCreated, onCancel }) {
  const [step, setStep] = useState(1); // 1: Pickup, 2: Destination, 3: Package & Confirm
  const [submitting, setSubmitting] = useState(false);

  const [pickup, setPickup] = useState({
    address: 'Bole Medhanialem, Addis Ababa',
    lat: 8.9984,
    lng: 38.7869,
  });
  const [senderPhone, setSenderPhone] = useState(user?.phone_number || '+251913136056');

  const [destination, setDestination] = useState({
    address: 'Mexico Square, Addis Ababa',
    lat: 9.0103,
    lng: 38.7445,
  });
  const [recipientName, setRecipientName] = useState('');
  const [recipientPhone, setRecipientPhone] = useState('+251913000000');

  const [packageDescription, setPackageDescription] = useState('');
  const [packageWeight, setPackageWeight] = useState('2.0');
  const [deliveryType, setDeliveryType] = useState('EXPRESS_SAME_DAY');

  const handleMapClick = (mode, coords) => {
    if (mode === 'pickup') {
      setPickup({
        address: `Pinned Pickup (${coords.lat}, ${coords.lng})`,
        lat: coords.lat,
        lng: coords.lng,
      });
    } else if (mode === 'destination') {
      setDestination({
        address: `Pinned Drop-off (${coords.lat}, ${coords.lng})`,
        lat: coords.lat,
        lng: coords.lng,
      });
    }
  };

  const handleSubmitOrder = async () => {
    console.log("1. Button clicked");
    
    if (!recipientName.trim() || !packageDescription.trim()) {
      console.log("2. Validation failed: missing fields");
      Alert.alert('Missing Info', 'Please enter recipient name and package description.');
      return;
    }

    console.log("3. Validation passed, setting submitting to true");
    setSubmitting(true);

    try {
      console.log("4. About to call api.post('/orders/')");
      const res = await api.post('/orders/', {
        pickup_address: pickup.address,
        pickup_lat: pickup.lat,
        pickup_lng: pickup.lng,
        sender_phone: senderPhone,
        destination_address: destination.address,
        destination_lat: destination.lat,
        destination_lng: destination.lng,
        recipient_name: recipientName,
        recipient_phone: recipientPhone,
        package_description: packageDescription,
        package_weight_kg: parseFloat(packageWeight) || 1.0,
        delivery_type: deliveryType,
      });
      console.log("5. API Success response:", res.data);
      onOrderCreated(res.data);
    } catch (err) {
      console.log("6. API Error caught:", err);
      console.log("7. Error response data:", err.response?.data);
      console.log("8. Error message:", err.message);
      Alert.alert('Order Failed', 'Unable to submit delivery order.');
    } finally {
      console.log("9. Finally block executed");
      setSubmitting(false);
    }
  };
  return (
    <ScrollView style={styles.container} contentContainerStyle={{ paddingBottom: 32 }}>
      <View style={styles.headerRow}>
        <Text style={styles.title}>New Express Delivery (Step {step} of 3)</Text>
        <TouchableOpacity onPress={onCancel}>
          <Text style={styles.cancelText}>Close</Text>
        </TouchableOpacity>
      </View>

      {/* Stepper Indicator */}
      <View style={styles.stepper}>
        {['1. Pickup', '2. Destination', '3. Package'].map((label, index) => (
          <View
            key={label}
            style={[styles.stepPill, step === index + 1 && styles.stepPillActive]}
          >
            <Text style={[styles.stepText, step === index + 1 && styles.stepTextActive]}>
              {label}
            </Text>
          </View>
        ))}
      </View>

      {step === 1 && (
        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Select Pickup Location on OpenStreetMap</Text>
          <Text style={styles.hint}>Tap anywhere on the map or choose a quick hub below:</Text>

          <OpenStreetMapView
            pickup={pickup}
            selectionMode="pickup"
            onSelectLocation={handleMapClick}
            height={230}
          />

          <View style={styles.hubRow}>
            {PRESET_HUBS.map((hub) => (
              <TouchableOpacity
                key={hub.name}
                style={styles.hubChip}
                onPress={() => setPickup({ address: hub.name, lat: hub.lat, lng: hub.lng })}
              >
                <Text style={styles.hubChipText}>{hub.name}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <Text style={styles.label}>Pickup Address Label</Text>
          <TextInput
            style={styles.input}
            value={pickup.address}
            onChangeText={(txt) => setPickup({ ...pickup, address: txt })}
          />

          <Text style={styles.label}>Sender Phone</Text>
          <TextInput style={styles.input} value={senderPhone} onChangeText={setSenderPhone} />

          <TouchableOpacity style={styles.primaryBtn} onPress={() => setStep(2)}>
            <Text style={styles.btnText}>Next: Destination Location →</Text>
          </TouchableOpacity>
        </View>
      )}

      {step === 2 && (
        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Select Destination Location on OpenStreetMap</Text>
          <Text style={styles.hint}>Tap on the map to pin drop-off coordinates:</Text>

          <OpenStreetMapView
            pickup={pickup}
            destination={destination}
            selectionMode="destination"
            onSelectLocation={handleMapClick}
            height={230}
          />

          <View style={styles.hubRow}>
            {PRESET_HUBS.map((hub) => (
              <TouchableOpacity
                key={hub.name}
                style={styles.hubChip}
                onPress={() => setDestination({ address: hub.name, lat: hub.lat, lng: hub.lng })}
              >
                <Text style={styles.hubChipText}>{hub.name}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <Text style={styles.label}>Destination Address</Text>
          <TextInput
            style={styles.input}
            value={destination.address}
            onChangeText={(txt) => setDestination({ ...destination, address: txt })}
          />

          <Text style={styles.label}>Recipient Full Name</Text>
          <TextInput
            style={styles.input}
            placeholder="e.g., Selamawit Bekele"
            value={recipientName}
            onChangeText={setRecipientName}
          />

          <Text style={styles.label}>Recipient Phone Number</Text>
          <TextInput
            style={styles.input}
            value={recipientPhone}
            onChangeText={setRecipientPhone}
          />

          <View style={styles.rowBtns}>
            <TouchableOpacity style={styles.secondaryBtn} onPress={() => setStep(1)}>
              <Text style={styles.secondaryBtnText}>← Back</Text>
            </TouchableOpacity>
            <TouchableOpacity style={[styles.primaryBtn, { flex: 1 }]} onPress={() => setStep(3)}>
              <Text style={styles.btnText}>Next: Package Details →</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {step === 3 && (
        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Package & Delivery Speed</Text>

          <Text style={styles.label}>Package Contents</Text>
          <TextInput
            style={styles.input}
            placeholder="Documents, Electronics, Box..."
            value={packageDescription}
            onChangeText={setPackageDescription}
          />

          <Text style={styles.label}>Estimated Weight (KG)</Text>
          <TextInput
            style={styles.input}
            keyboardType="decimal-pad"
            value={packageWeight}
            onChangeText={setPackageWeight}
          />

          <View style={styles.summaryBox}>
            <Text style={styles.summaryLine}>From: {pickup.address}</Text>
            <Text style={styles.summaryLine}>To: {destination.address}</Text>
            <Text style={styles.summaryLine}>Recipient: {recipientName || 'N/A'}</Text>
            <Text style={styles.summaryLine}>Service: {deliveryType}</Text>
          </View>

          <View style={styles.rowBtns}>
            <TouchableOpacity style={styles.secondaryBtn} onPress={() => setStep(2)}>
              <Text style={styles.secondaryBtnText}>← Back</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.primaryBtn, { flex: 1 }]}
              onPress={handleSubmitOrder}
              disabled={submitting}
            >
              {submitting ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.btnText}>Confirm & Dispatch Courier</Text>
              )}
            </TouchableOpacity>
          </View>
        </View>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f8fafc', padding: 16 },
  headerRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  title: { fontSize: 17, fontWeight: '800', color: '#0f172a' },
  cancelText: { color: '#ef4444', fontWeight: '700', fontSize: 14 },
  stepper: { flexDirection: 'row', gap: 8, marginBottom: 14 },
  stepPill: {
    flex: 1,
    paddingVertical: 8,
    borderRadius: 8,
    backgroundColor: '#e2e8f0',
    alignItems: 'center',
  },
  stepPillActive: { backgroundColor: '#059669' },
  stepText: { fontSize: 12, fontWeight: '600', color: '#475569' },
  stepTextActive: { color: '#ffffff' },
  card: { backgroundColor: '#ffffff', borderRadius: 14, padding: 16, elevation: 2 },
  sectionTitle: { fontSize: 15, fontWeight: '700', color: '#0f172a', marginBottom: 4 },
  hint: { fontSize: 12, color: '#64748b', marginBottom: 10 },
  hubRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 10 },
  hubChip: {
    backgroundColor: '#ecfdf5',
    borderColor: '#a7f3d0',
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 20,
  },
  hubChipText: { fontSize: 11, color: '#065f46', fontWeight: '600' },
  label: { fontSize: 12, fontWeight: '600', color: '#334155', marginTop: 8, marginBottom: 4 },
  input: {
    borderWidth: 1,
    borderColor: '#cbd5e1',
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 9,
    fontSize: 14,
    color: '#0f172a',
  },
  summaryBox: {
    backgroundColor: '#f1f5f9',
    padding: 12,
    borderRadius: 10,
    marginVertical: 14,
    gap: 4,
  },
  summaryLine: { fontSize: 13, color: '#1e293b', fontWeight: '500' },
  rowBtns: { flexDirection: 'row', gap: 10, marginTop: 14 },
  primaryBtn: {
    backgroundColor: '#059669',
    borderRadius: 10,
    paddingVertical: 13,
    alignItems: 'center',
    marginTop: 12,
  },
  btnText: { color: '#fff', fontWeight: '700', fontSize: 14 },
  secondaryBtn: {
    backgroundColor: '#e2e8f0',
    borderRadius: 10,
    paddingHorizontal: 16,
    justifyContent: 'center',
    marginTop: 12,
  },
  secondaryBtnText: { color: '#334155', fontWeight: '700', fontSize: 14 },
});
