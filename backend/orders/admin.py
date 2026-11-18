from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, SMSOTPVerification, DeliveryOrder, OrderTrackingEvent


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Meseret Express Profile', {'fields': ('phone_number', 'full_name', 'role', 'is_phone_verified')}),
    )
    list_display = ('phone_number', 'full_name', 'role', 'is_phone_verified')


@admin.register(DeliveryOrder)
class DeliveryOrderAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'customer', 'courier', 'status', 'distance_km', 'delivery_fee_etb', 'created_at')
    list_filter = ('status', 'delivery_type')


@admin.register(SMSOTPVerification)
class SMSOTPAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'otp_code', 'is_verified', 'expires_at')


@admin.register(OrderTrackingEvent)
class TrackingEventAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'latitude', 'longitude', 'timestamp')
