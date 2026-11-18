from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import request_sms_otp, verify_sms_otp, DeliveryOrderViewSet

router = DefaultRouter()
router.register(r'orders', DeliveryOrderViewSet, basename='delivery-order')

urlpatterns = [
    path('otp/request/', request_sms_otp, name='request_sms_otp'),
    path('otp/verify/', verify_sms_otp, name='verify_sms_otp'),
    path('', include(router.urls)),
]
