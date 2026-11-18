import React, { useState } from 'react';
import { View, Text, TouchableOpacity, ScrollView, StyleSheet, ActivityIndicator } from 'react-native';
import OpenStreetMapView from '../components/OpenStreetMapView';
import api from '../services/api';

export default function OrderTrackingScreen({ order: initialOrder, onBack, onOrderUpdated }) {
  const [order, setOrder] = useState(initialOrder);
  const [simulating, setSimulating] = useState(false);

  const handleSimulateMovement = async () => {
    setSimulating(true);
    try {
      const res = await api.post(`/orders/${order.id}/simulate-step/`);
      setOrder(res.data);
      if (onOrderUpdated) onOrderUpdated(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setSimulating(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ paddingBottom: 32 }}>
      <View style={styles.topRow}>
        <TouchableOpacity onPress={onBack}>
          <Text style={styles.backBtn}>← All Orders</Text>
        </TouchableOpacity>
        <Text style={styles.trackingCode}>{order.tracking_number}</Text>
      </View>

      <OpenStreetMapView
        pickup={{
          lat: order.pickup_lat,
          lng: order.pickup_lng,
          address: order.pickup_address,
        }}
        destination={{
          lat: order.destination_lat,
          lng: order.destination_lng,
          address: order.destination_address,
        }}
        courierLocation={
          order.current_lat
            ? { lat: order.current_lat, lng: order.current_lng }
            : null
        }
        height={290}
      />

      <View style={styles.statusCard}>
        <View style={styles.statusHeader}>
          <View>
            <Text style={styles.statusLabel}>Live Delivery Status</Text>
            <Text style={styles.statusValue}>{order.status}</Text>
          </View>
          <View style={styles.etaBox}>
            <Text style={styles.etaNum}>{order.estimated_minutes} min</Text>
            <Text style={styles.etaSub}>ETA</Text>
          </View>
        </View>

        <Text style={styles.metaText}>
          Route: {order.pickup_address} → {order.destination_address}
        </Text>
        <Text style={styles.metaText}>
          Recipient: {order.recipient_name} ({order.recipient_phone}) • Fee: {order.delivery_fee_etb} ETB
        </Text>

        {order.status !== 'DELIVERED' && (
          <TouchableOpacity
            style={styles.simBtn}
            onPress={handleSimulateMovement}
            disabled={simulating}
          >
            {simulating ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.simBtnText}>
                Simulate Live Courier GPS Step (OpenStreetMap + Firebase)
              </Text>
            )}
          </TouchableOpacity>
        )}
      </View>

      <View style={styles.timelineCard}>
        <Text style={styles.timelineTitle}>Real-Time Telemetry Timeline</Text>
        {(order.tracking_events || []).map((ev) => (
          <View key={ev.id} style={styles.eventItem}>
            <View style={styles.dot} />
            <View style={{ flex: 1 }}>
              <Text style={styles.eventStatus}>{ev.status}</Text>
              <Text style={styles.eventNote}>{ev.note}</Text>
              <Text style={styles.eventCoords}>
                GPS: {ev.latitude}, {ev.longitude}
              </Text>
            </View>
          </View>
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f8fafc', padding: 16 },
  topRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  backBtn: { color: '#059669', fontWeight: '700', fontSize: 15 },
  trackingCode: { fontWeight: '800', fontSize: 15, color: '#0f172a' },
  statusCard: {
    backgroundColor: '#ffffff',
    borderRadius: 14,
    padding: 16,
    marginTop: 14,
    elevation: 2,
  },
  statusHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  statusLabel: { fontSize: 11, color: '#64748b' },
  statusValue: { fontSize: 18, fontWeight: '800', color: '#059669' },
  etaBox: {
    backgroundColor: '#ecfdf5',
    paddingHorizontal: 14,
    paddingVertical: 6,
    borderRadius: 10,
    alignItems: 'center',
  },
  etaNum: { fontSize: 15, fontWeight: '800', color: '#065f46' },
  etaSub: { fontSize: 10, color: '#047857' },
  metaText: { fontSize: 13, color: '#334155', marginTop: 4 },
  simBtn: {
    backgroundColor: '#0284c7',
    borderRadius: 10,
    paddingVertical: 12,
    alignItems: 'center',
    marginTop: 14,
  },
  simBtnText: { color: '#fff', fontWeight: '700', fontSize: 13 },
  timelineCard: {
    backgroundColor: '#ffffff',
    borderRadius: 14,
    padding: 16,
    marginTop: 14,
    elevation: 2,
  },
  timelineTitle: { fontSize: 15, fontWeight: '700', color: '#0f172a', marginBottom: 12 },
  eventItem: { flexDirection: 'row', gap: 10, marginBottom: 12 },
  dot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    backgroundColor: '#059669',
    marginTop: 5,
  },
  eventStatus: { fontSize: 12, fontWeight: '700', color: '#0f172a' },
  eventNote: { fontSize: 13, color: '#475569' },
  eventCoords: { fontSize: 11, color: '#94a3b8', marginTop: 2 },
});
