from django.db import models

class FarmerCalculation(models.Model):
    farmer_name = models.CharField(max_length=100)
    rcn_quantity_kg = models.FloatField()
    waste_percentage = models.FloatField(default=73.0)  # default waste
    uplift_percentage = models.FloatField(default=20.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.farmer_name} - {self.rcn_quantity_kg}kg"