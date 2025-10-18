from mongoengine import (
    Document, StringField, DateTimeField, IntField,
    FloatField, ReferenceField, ListField
)
import datetime

class Client(Document):
    meta = {'collection': 'clients'}
    name = StringField(required=True)
    client_type = StringField(choices=['Residential', 'Commercial'], default='Residential')
    phone = StringField()
    email = StringField()
    jobs_completed = IntField(default=0)
    last_job_date = DateTimeField(default=datetime.datetime.utcnow)

class Job(Document):
    meta = {'collection': 'jobs'}
    job_id = StringField(required=True, unique=True)
    client = ReferenceField(Client)
    service_type = StringField()
    assigned_to = StringField()
    date = DateTimeField(default=datetime.datetime.utcnow)
    priority = StringField(choices=['Low', 'Medium', 'High', 'Urgent'], default='Medium')
    status = StringField(choices=['Pending', 'In Progress', 'Completed', 'Urgent'], default='Pending')
    description = StringField()

    def save(self, *args, **kwargs):
        # Agar job_id empty hai to automatically generate karo
        if not self.job_id:
            last_job = Job.objects.order_by("-date").first()
            if last_job and last_job.job_id and last_job.job_id.startswith("JOB-"):
                try:
                    last_number = int(last_job.job_id.split("-")[1])
                    self.job_id = f"JOB-{last_number+1:04d}"
                except Exception:
                    self.job_id = "JOB-0001"
            else:
                self.job_id = "JOB-0001"

        super().save(*args, **kwargs)


class Invoice(Document):
    meta = {'collection': 'invoices'}
    invoice_number = StringField(required=True, unique=True)
    client = ReferenceField(Client)
    amount = FloatField()
    issued_date = DateTimeField(default=datetime.datetime.utcnow)
    due_date = DateTimeField()
    status = StringField(choices=['Paid', 'Pending'], default='Pending')

class InventoryItem(Document):
    meta = {'collection': 'inventory_items'}
    name = StringField(required=True)
    stock = IntField(default=0)
    last_order_date = DateTimeField(default=datetime.datetime.utcnow)
    alert_level = IntField(default=0)  # threshold for low stock

class Order(Document):
    meta = {'collection': 'orders'}
    order_id = StringField(required=True, unique=True)
    supplier = StringField()
    items = ListField(ReferenceField(InventoryItem))
    order_date = DateTimeField(default=datetime.datetime.utcnow)
    status = StringField(choices=['Pending', 'Delivered'], default='Pending')
    total = FloatField()

class Expense(Document):
    meta = {'collection': 'expenses'}
    date = DateTimeField(default=datetime.datetime.utcnow)
    category = StringField(choices=['Supplies', 'Maintenance', 'Transport', 'Other'])
    description = StringField()
    amount = FloatField()
    payment_method = StringField(choices=['Cash', 'Card', 'Bank Transfer'])
