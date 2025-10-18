from django.db import models
from django.conf import settings

# TODO: Implement maps models in detail.
class MapsPlaceholder(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"maps placeholder {self.id}"
