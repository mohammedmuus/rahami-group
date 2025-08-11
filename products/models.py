# products/models.py
from django.db import models

PRODUCT_CATEGORIES = [
    ('rcn', 'Raw Cashew'),
    ('charcoal', 'Charcoal'),
    ('beans', 'Beans'),
    ('other', 'Other'),
]

class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=PRODUCT_CATEGORIES, default='other')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
