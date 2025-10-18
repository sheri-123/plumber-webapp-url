from django.db import models
from django.conf import settings

# TODO: Implement payments models in detail.
class PaymentsPlaceholder(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"payments placeholder {self.id}"
