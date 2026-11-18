import random
import string
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER', 'Customer'
        COURIER = 'COURIER', 'Delivery Courier'
        DISPATCHER = 'DISPATCHER', 'Operations Dispatcher'

    phone_number = models.CharField(max_length=20, unique=True, db_index=True)
    full_name = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    is_phone_verified = models.BooleanField(default=False)
    fcm_device_token = models.CharField(max_length=255, blank=True, null=True)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"{self.full_name or self.phone_number} ({self.role})"


class SMSOTPVerification(models.Model):
    phone_number = models.CharField(max_length=20, db_index=True)
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def generate_otp(cls, phone_number: str):
        code = ''.join(random.choices(string.digits, k=6))
        expires = timezone.now() + timezone.timedelta(minutes=5)
        return cls.objects.create(
            phone_number=phone_number,
            otp_code=code,
            expires_at=expires,
        )

    def is_valid(self):
        return not self.is_verified and timezone.now() <= self.expires_at

    def __str__(self):
        return f"OTP {self.phone_number} -> {self.otp_code}"


class DeliveryOrder(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Confirmation'
        ASSIGNED = 'ASSIGNED', 'Courier Assigned'
        PICKED_UP = 'PICKED_UP', 'Package Picked Up'
        IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
        DELIVERED = 'DELIVERED', 'Delivered'
        CANCELLED = 'CANCELLED', 'Cancelled'

    tracking_number = models.CharField(max_length=24, unique=True, db_index=True)
    customer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='customer_orders'
    )
    courier = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_deliveries',
    )

    # Step 1: Pickup Location (OpenStreetMap Coordinates + Address)
    pickup_address = models.CharField(max_length=255)
    pickup_lat = models.FloatField()
    pickup_lng = models.FloatField()
    sender_phone = models.CharField(max_length=20)

    # Step 2: Destination Location (OpenStreetMap Coordinates + Address)
    destination_address = models.CharField(max_length=255)
    destination_lat = models.FloatField()
    destination_lng = models.FloatField()
    recipient_name = models.CharField(max_length=120)
    recipient_phone = models.CharField(max_length=20)

    # Step 3: Package & Pricing Details
    package_description = models.CharField(max_length=255)
    package_weight_kg = models.FloatField(default=1.0)
    delivery_type = models.CharField(max_length=30, default='EXPRESS_SAME_DAY')
    distance_km = models.FloatField(default=0.0)
    delivery_fee_etb = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    # Real-Time Tracking Coordinates (Synced with OpenStreetMap & Firebase)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    estimated_minutes = models.IntegerField(default=35)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tracking_number} ({self.status})"


class OrderTrackingEvent(models.Model):
    order = models.ForeignKey(
        DeliveryOrder, on_delete=models.CASCADE, related_name='tracking_events'
    )
    status = models.CharField(max_length=20)
    latitude = models.FloatField()
    longitude = models.FloatField()
    note = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']
