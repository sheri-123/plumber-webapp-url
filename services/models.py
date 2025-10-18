from mongoengine import Document, fields
import uuid
from datetime import datetime

class Service(Document):
    meta = {"collection": "services"}  # MongoDB collection name

    id = fields.UUIDField(primary_key=True, default=uuid.uuid4)
    name = fields.StringField(required=True, max_length=200)
    description = fields.StringField(required=True)
    category = fields.StringField(choices=['repair', 'installation', 'maintenance', 'emergency'], required=True)
    type = fields.StringField(choices=['residential', 'commercial', 'both'], required=True)
    price = fields.StringField(required=True)   # e.g., "$100-$300"
    time = fields.StringField(required=True)    # e.g., "2-4 hours"
    rating = fields.FloatField(default=0.0)
    popularity = fields.StringField(choices=['low', 'medium', 'high'], default='medium')
    status = fields.StringField(choices=['active', 'inactive'], default='active')
    requests = fields.IntField(default=0)
    created_at = fields.DateTimeField(default=datetime.utcnow)
    updated_at = fields.DateTimeField(default=datetime.utcnow)

    def __str__(self):
        return self.name


class MaintenanceSchedule(Document):
    meta = {"collection": "maintenance_schedules"}

    id = fields.UUIDField(primary_key=True, default=uuid.uuid4)
    service = fields.ReferenceField(Service, reverse_delete_rule=2)  # CASCADE
    customer_name = fields.StringField(required=True, max_length=200)
    customer_phone = fields.StringField(required=True, max_length=20)
    customer_address = fields.StringField(required=True)
    scheduled_date = fields.DateTimeField(required=True)
    notes = fields.StringField()
    status = fields.StringField(
        choices=['scheduled', 'in_progress', 'completed', 'cancelled'],
        default='scheduled'
    )
    created_at = fields.DateTimeField(default=datetime.utcnow)
    updated_at = fields.DateTimeField(default=datetime.utcnow)

    def __str__(self):
        return f"{self.customer_name} - {self.service.name}"


class Report(Document):
    meta = {"collection": "reports"}

    id = fields.UUIDField(primary_key=True, default=uuid.uuid4)
    report_type = fields.StringField(required=True, max_length=50)
    generated_by = fields.StringField(required=True)  # store user id/email/username
    generated_at = fields.DateTimeField(default=datetime.utcnow)
    file_path = fields.StringField()
    parameters = fields.DictField(default=dict)

    def __str__(self):
        return f"{self.report_type} - {self.generated_at}"
