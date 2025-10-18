from django.db import models

# Vendor Model
class Vendor(models.Model):
    CATEGORY_CHOICES = [
        ("Pipes & Fittings", "Pipes & Fittings"),
        ("Tools & Equipment", "Tools & Equipment"),
        ("Fixtures", "Fixtures"),
        ("Chemicals", "Chemicals"),
    ]

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    phone = models.CharField(max_length=20, help_text="WhatsApp number in international format, e.g., 923001234567")
    email = models.EmailField()
    address = models.TextField()
    services = models.TextField(blank=True, help_text="Comma separated list of services")

    def __str__(self):
        return self.name
