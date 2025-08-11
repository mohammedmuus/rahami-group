from django.db import models
import jsonfield

class RCNOrder(models.Model):
    PRODUCT_CHOICES = [
        ('premium', 'Premium Processed Kernels'),
        ('semi', 'Semi Processed Kernels'),
    ]

    customer_name = models.CharField(max_length=100)
    quantity_kg = models.FloatField()
    product_type = models.CharField(max_length=20, choices=PRODUCT_CHOICES)
    cost_other_type = models.CharField(max_length=20, default="CIF")
    cost_other_value = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    form_data = jsonfield.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.customer_name} - {self.quantity_kg}kg"


