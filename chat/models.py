from django.db import models
from django.conf import settings

# TODO: Implement chat models in detail.
class ChatPlaceholder(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"chat placeholder {self.id}"
