import React from 'react';
import { View, StyleSheet } from 'react-native';
import { WebView } from 'react-native-webview';

/**
 * Interactive OpenStreetMap (Leaflet.js) component for:
 * 1) Location-based Pickup & Destination selection
 * 2) Real-time Courier GPS tracking along the delivery route
 */
export default function OpenStreetMapView({
  pickup,
  destination,
  courierLocation,
  selectionMode = null, // 'pickup' | 'destination' | null
  onSelectLocation,
  height = 280,
}) {
  const centerLat = courierLocation?.lat || pickup?.lat || 9.0054;
  const centerLng = courierLocation?.lng || pickup?.lng || 38.7636;

  const html = `
    <!DOCTYPE html>
    <html>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <style>
          html, body, #map { height: 100%; width: 100%; margin: 0; padding: 0; }
        </style>
      </head>
      <body>
        <div id="map"></div>
        <script>
          const map = L.map('map').setView([${centerLat}, ${centerLng}], 13);
          L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '© OpenStreetMap'
          }).addTo(map);

          const pickupData = ${JSON.stringify(pickup || null)};
          const destData = ${JSON.stringify(destination || null)};
          const courierData = ${JSON.stringify(courierLocation || null)};
          const mode = ${JSON.stringify(selectionMode)};

          const points = [];

          if (pickupData) {
            L.marker([pickupData.lat, pickupData.lng])
              .addTo(map)
              .bindPopup('<b>Pickup:</b> ' + (pickupData.address || 'Selected Point'));
            points.push([pickupData.lat, pickupData.lng]);
          }

          if (destData) {
            L.marker([destData.lat, destData.lng])
              .addTo(map)
              .bindPopup('<b>Destination:</b> ' + (destData.address || 'Selected Point'));
            points.push([destData.lat, destData.lng]);
          }

          if (courierData) {
            const courierIcon = L.divIcon({
              html: '<div style="background:#10b981;color:white;border-radius:50%;width:28px;height:28px;display:flex;align-items:center;justify-content:center;font-weight:bold;border:2px solid white;box-shadow:0 2px 6px rgba(0,0,0,0.4);">🛵</div>',
              className: '',
              iconSize: [28, 28]
            });
            L.marker([courierData.lat, courierData.lng], { icon: courierIcon })
              .addTo(map)
              .bindPopup('<b>Meseret Express Courier</b><br/>Live GPS Telemetry');
            points.push([courierData.lat, courierData.lng]);
          }

          if (pickupData && destData) {
            L.polyline([
              [pickupData.lat, pickupData.lng],
              ...(courierData ? [[courierData.lat, courierData.lng]] : []),
              [destData.lat, destData.lng]
            ], { color: '#059669', weight: 4, dashArray: '6, 6' }).addTo(map);
          }

          if (points.length > 1) {
            map.fitBounds(points, { padding: [35, 35] });
          }

          map.on('click', function(e) {
            if (window.ReactNativeWebView && mode) {
              window.ReactNativeWebView.postMessage(JSON.stringify({
                type: 'MAP_CLICK',
                mode: mode,
                lat: Number(e.latlng.lat.toFixed(6)),
                lng: Number(e.latlng.lng.toFixed(6))
              }));
            }
          });
        </script>
      </body>
    </html>
  `;

  const handleMessage = (event) => {
    try {
      const data = JSON.parse(event.nativeEvent.data);
      if (data.type === 'MAP_CLICK' && onSelectLocation) {
        onSelectLocation(data.mode, { lat: data.lat, lng: data.lng });
      }
    } catch (e) {}
  };

  return (
    <View style={[styles.container, { height }]}>
      <WebView
        originWhitelist={['*']}
        source={{ html }}
        onMessage={handleMessage}
        style={styles.webview}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
    borderRadius: 14,
    overflow: 'hidden',
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  webview: {
    flex: 1,
  },
});
