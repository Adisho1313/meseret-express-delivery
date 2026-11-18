from rest_framework import serializers
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from .models import User, DeliveryOrder, OrderTrackingEvent


class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        model = User
        fields = ('id', 'phone_number', 'username', 'full_name', 'role', 'password')


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'phone_number', 'username', 'full_name', 'role', 'is_phone_verified')


class OrderTrackingEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTrackingEvent
        fields = ('id', 'status', 'latitude', 'longitude', 'note', 'timestamp')


class DeliveryOrderSerializer(serializers.ModelSerializer):
    tracking_events = OrderTrackingEventSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    courier_name = serializers.CharField(source='courier.full_name', read_only=True)

    class Meta:
        model = DeliveryOrder
        fields = [
            'id',
            'tracking_number',
            'customer',
            'customer_name',
            'courier',
            'courier_name',
            'pickup_address',
            'pickup_lat',
            'pickup_lng',
            'sender_phone',
            'destination_address',
            'destination_lat',
            'destination_lng',
            'recipient_name',
            'recipient_phone',
            'package_description',
            'package_weight_kg',
            'delivery_type',
            'distance_km',
            'delivery_fee_etb',
            'status',
            'current_lat',
            'current_lng',
            'estimated_minutes',
            'created_at',
            'updated_at',
            'tracking_events',
        ]
        read_only_fields = [
            'id',
            'tracking_number',
            'customer',
            'distance_km',
            'delivery_fee_etb',
            'created_at',
            'updated_at',
        ]
