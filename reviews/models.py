from django.db import models
from django.conf import settings

# TODO: Implement reviews models in detail.
class ReviewsPlaceholder(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"reviews placeholder {self.id}"
