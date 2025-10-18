from django.db import models
from django.conf import settings

# TODO: Implement projects models in detail.
class ProjectsPlaceholder(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"projects placeholder {self.id}"
