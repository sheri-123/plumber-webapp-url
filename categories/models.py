from mongoengine import (
    Document, StringField, IntField, BooleanField,
    DateTimeField, ReferenceField, DecimalField, EmailField
)
from django.utils import timezone


class ServiceCategory(Document):
    name = StringField(max_length=100, required=True)
    description = StringField()
    image = StringField(max_length=500)  # Store URL
    badge = StringField(max_length=20, default="")
    projects_count = IntField(default=0)
    satisfaction_rate = IntField(default=0)
    response_time = StringField(max_length=20)

    created_at = DateTimeField(default=timezone.now)
    updated_at = DateTimeField(default=timezone.now)

    meta = {
        'collection': 'service_categories',  # MongoDB collection name
        'app_label': 'categories'
    }

    def __str__(self):
        return self.name


class Service(Document):
    category = ReferenceField(ServiceCategory, required=True, reverse_delete_rule=2)  # CASCADE = 2
    name = StringField(max_length=100, required=True)
    description = StringField()
    icon = StringField(max_length=20, default='🚰')
    price_range = StringField(max_length=50)  # e.g. "$150 - $400"
    duration = StringField(max_length=50)
    warranty = StringField(max_length=50)
    difficulty = StringField(max_length=20)

    created_at = DateTimeField(default=timezone.now)
    updated_at = DateTimeField(default=timezone.now)

    meta = {
        'collection': 'services',
        'app_label': 'categories'
    }

    def __str__(self):
        return self.name


class ServicePackage(Document):
    name = StringField(max_length=100, required=True)
    price = DecimalField(precision=2, required=True)  # Decimal for money
    duration = StringField(max_length=50)
    is_popular = BooleanField(default=False)

    created_at = DateTimeField(default=timezone.now)
    updated_at = DateTimeField(default=timezone.now)

    meta = {
        'collection': 'service_packages',
        'app_label': 'categories'
    }

    def __str__(self):
        return self.name


class CustomerOrder(Document):
    PAYMENT_STATUS_CHOICES = ('pending', 'confirmed', 'failed', 'cancelled')

    # اگر یوزر login نہ ہو تب بھی record save ہو جائے
    customer_name = StringField(max_length=100, required=True)
    customer_email = EmailField(required=True)
    customer_phone = StringField(max_length=20)

    package = ReferenceField(ServicePackage, null=True)
    package_name = StringField(max_length=100)
    total_amount = DecimalField(precision=2, required=True)

    order_date = DateTimeField(default=timezone.now)
    payment_status = StringField(
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )
    payment_id = StringField(max_length=100, default="")

    created_at = DateTimeField(default=timezone.now)
    updated_at = DateTimeField(default=timezone.now)

    meta = {
        'collection': 'customer_orders',
        'app_label': 'categories'
    }

    def __str__(self):
        return f"Order - {self.customer_name}"
