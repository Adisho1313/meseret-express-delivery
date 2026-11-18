import React, { useState, useEffect, useCallback } from 'react';
import {
  SafeAreaView,
  View,
  Text,
  TouchableOpacity,
  FlatList,
  StyleSheet,
  RefreshControl,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { StatusBar } from 'expo-status-bar';
import OtpLoginScreen from './src/screens/OtpLoginScreen';
import CreateOrderWizardScreen from './src/screens/CreateOrderWizardScreen';
import OrderTrackingScreen from './src/screens/OrderTrackingScreen';
import api from './src/services/api';

export default function App() {
  const [user, setUser] = useState(null);
  const [orders, setOrders] = useState([]);
  const [refreshing, setRefreshing] = useState(false);
  const [activeView, setActiveView] = useState('LIST'); // 'LIST' | 'CREATE' | 'TRACK'
  const [selectedOrder, setSelectedOrder] = useState(null);

  useEffect(() => {
    (async () => {
      const savedUser = await AsyncStorage.getItem('user_profile');
      const token = await AsyncStorage.getItem('access_token');
      if (savedUser && token) {
        setUser(JSON.parse(savedUser));
      }
    })();
  }, []);

  const loadOrders = useCallback(async () => {
    if (!user) return;
    setRefreshing(true);
    try {
      const res = await api.get('/orders/');
      setOrders(res.data.results || res.data);
    } catch (err) {
      console.error('Failed to load delivery orders:', err);
    } finally {
      setRefreshing(false);
    }
  }, [user]);

  useEffect(() => {
    loadOrders();
  }, [loadOrders]);

  const handleLogout = async () => {
    await AsyncStorage.clear();
    setUser(null);
    setOrders([]);
  };

  if (!user) {
    return (
      <>
        <StatusBar style="light" />
        <OtpLoginScreen onAuthSuccess={(u) => setUser(u)} />
      </>
    );
  }

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />
      <View style={styles.navbar}>
        <View>
          <Text style={styles.navTitle}>Meseret Express Delivery</Text>
          <Text style={styles.navSub}>
            {user.full_name || user.phone_number} ({user.role})
          </Text>
        </View>
        <TouchableOpacity onPress={handleLogout} style={styles.logoutBtn}>
          <Text style={styles.logoutText}>Logout</Text>
        </TouchableOpacity>
      </View>

      {activeView === 'CREATE' && (
        <CreateOrderWizardScreen
          user={user}
          onCancel={() => setActiveView('LIST')}
          onOrderCreated={(newOrder) => {
            setOrders([newOrder, ...orders]);
            setSelectedOrder(newOrder);
            setActiveView('TRACK');
          }}
        />
      )}

      {activeView === 'TRACK' && selectedOrder && (
        <OrderTrackingScreen
          order={selectedOrder}
          onBack={() => {
            setActiveView('LIST');
            loadOrders();
          }}
          onOrderUpdated={(updated) => {
            setOrders((prev) => prev.map((o) => (o.id === updated.id ? updated : o)));
          }}
        />
      )}

      {activeView === 'LIST' && (
        <View style={styles.body}>
          <TouchableOpacity style={styles.newOrderBtn} onPress={() => setActiveView('CREATE')}>
            <Text style={styles.newOrderBtnText}>+ Create New Express Delivery Order</Text>
          </TouchableOpacity>

          <Text style={styles.sectionHeader}>Active & Past Deliveries ({orders.length})</Text>

          <FlatList
            data={orders}
            keyExtractor={(item) => String(item.id)}
            refreshControl={<RefreshControl refreshing={refreshing} onRefresh={loadOrders} />}
            renderItem={({ item }) => (
              <TouchableOpacity
                style={styles.orderCard}
                onPress={() => {
                  setSelectedOrder(item);
                  setActiveView('TRACK');
                }}
              >
                <View style={styles.cardTop}>
                  <Text style={styles.trackNum}>{item.tracking_number}</Text>
                  <View style={styles.badge}>
                    <Text style={styles.badgeText}>{item.status}</Text>
                  </View>
                </View>
                <Text style={styles.routeLine}>
                  From: {item.pickup_address}
                </Text>
                <Text style={styles.routeLine}>
                  To: {item.destination_address}
                </Text>
                <View style={styles.cardFooter}>
                  <Text style={styles.feeText}>
                    {item.distance_km} km • {item.delivery_fee_etb} ETB
                  </Text>
                  <Text style={styles.trackLink}>Track on Map →</Text>
                </View>
              </TouchableOpacity>
            )}
          />
        </View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: '#f8fafc' },
  navbar: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 14,
    backgroundColor: '#ffffff',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  navTitle: { fontSize: 16, fontWeight: '800', color: '#059669' },
  navSub: { fontSize: 12, color: '#64748b' },
  logoutBtn: {
    backgroundColor: '#fee2e2',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  logoutText: { color: '#b91c1c', fontWeight: '700', fontSize: 12 },
  body: { flex: 1, padding: 16 },
  newOrderBtn: {
    backgroundColor: '#059669',
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 16,
  },
  newOrderBtnText: { color: '#ffffff', fontWeight: '700', fontSize: 15 },
  sectionHeader: { fontSize: 14, fontWeight: '700', color: '#334155', marginBottom: 10 },
  orderCard: {
    backgroundColor: '#ffffff',
    borderRadius: 14,
    padding: 15,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  cardTop: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 8 },
  trackNum: { fontWeight: '800', fontSize: 15, color: '#0f172a' },
  badge: {
    backgroundColor: '#ecfdf5',
    paddingHorizontal: 10,
    paddingVertical: 3,
    borderRadius: 12,
  },
  badgeText: { fontSize: 11, fontWeight: '700', color: '#059669' },
  routeLine: { fontSize: 13, color: '#475569', marginBottom: 2 },
  cardFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 10,
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#f1f5f9',
  },
  feeText: { fontSize: 12, fontWeight: '700', color: '#0f172a' },
  trackLink: { fontSize: 12, fontWeight: '700', color: '#0284c7' },
});
