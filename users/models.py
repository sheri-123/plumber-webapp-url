from mongoengine import Document, StringField, EmailField, DateTimeField
from datetime import datetime

class User(Document):
    email = EmailField(required=True, unique=True)
    username = StringField(required=True, max_length=150)
    phone = StringField(max_length=20)
    address = StringField()
    role = StringField(
        choices=('homeowner', 'plumber', 'seller', 'admin'),
        default='homeowner'
    )
    password = StringField(required=True)  # store hashed password

    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {
        'collection': 'users'
    }

    def __str__(self):
        return self.email
