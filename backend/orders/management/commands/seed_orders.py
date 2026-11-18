from decimal import Decimal
from django.core.management.base import BaseCommand
from orders.models import User, DeliveryOrder, OrderTrackingEvent


class Command(BaseCommand):
    help = 'Seeds demo customer, courier, dispatcher, and sample Addis Ababa delivery orders'

    def handle(self, *args, **options):
        customer, created = User.objects.get_or_create(
            phone_number='+251911223344',
            defaults={
                'username': '+251911223344',
                'full_name': 'Abebe Kebede',
                'role': User.Role.CUSTOMER,
                'is_phone_verified': True,
            },
        )
        if created:
            customer.set_password('Meseret@2026!')
            customer.save()

        courier, created = User.objects.get_or_create(
            phone_number='+251922334455',
            defaults={
                'username': '+251922334455',
                'full_name': 'Dawit Tadesse (Express Rider)',
                'role': User.Role.COURIER,
                'is_phone_verified': True,
            },
        )
        if created:
            courier.set_password('Courier@2026!')
            courier.save()

        if DeliveryOrder.objects.count() == 0:
            order1 = DeliveryOrder.objects.create(
                tracking_number='MEX-2026001',
                customer=customer,
                courier=courier,
                pickup_address='Bole Medhanialem, Addis Ababa',
                pickup_lat=8.9984,
                pickup_lng=38.7869,
                sender_phone='+251911223344',
                destination_address='Mexico Square, Addis Ababa',
                destination_lat=9.0103,
                destination_lng=38.7445,
                recipient_name='Sara Mekonnen',
                recipient_phone='+251913556677',
                package_description='Legal Contracts & Electronics Parcel',
                package_weight_kg=2.5,
                delivery_type='EXPRESS_SAME_DAY',
                distance_km=4.85,
                delivery_fee_etb=Decimal('266.63'),
                status=DeliveryOrder.Status.IN_TRANSIT,
                current_lat=9.0038,
                current_lng=38.7652,
                estimated_minutes=14,
            )

            OrderTrackingEvent.objects.create(
                order=order1,
                status='PICKED_UP',
                latitude=8.9984,
                longitude=38.7869,
                note='Parcel picked up at Bole Medhanialem',
            )
            OrderTrackingEvent.objects.create(
                order=order1,
                status='IN_TRANSIT',
                latitude=9.0038,
                longitude=38.7652,
                note='Rider passing Meskel Square corridor via OpenStreetMap route',
            )

            order2 = DeliveryOrder.objects.create(
                tracking_number='MEX-2026002',
                customer=customer,
                courier=courier,
                pickup_address='CMC Michael, Addis Ababa',
                pickup_lat=9.0195,
                pickup_lng=38.8472,
                sender_phone='+251911223344',
                destination_address='Piazza (Arada), Addis Ababa',
                destination_lat=9.0358,
                destination_lng=38.7523,
                recipient_name='Hanna Girma',
                recipient_phone='+251918998877',
                package_description='Medical Supplies Box',
                package_weight_kg=4.0,
                delivery_type='EXPRESS_SAME_DAY',
                distance_km=10.6,
                delivery_fee_etb=Decimal('418.50'),
                status=DeliveryOrder.Status.DELIVERED,
                current_lat=9.0358,
                current_lng=38.7523,
                estimated_minutes=0,
            )
            OrderTrackingEvent.objects.create(
                order=order2,
                status='DELIVERED',
                latitude=9.0358,
                longitude=38.7523,
                note='Delivered & signed by Hanna Girma at Piazza',
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Successfully seeded Meseret Express Delivery users (+251911223344) and Addis Ababa orders!'
            )
        )
