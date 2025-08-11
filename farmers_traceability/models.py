from django.db import models
from products.models import Product  # adjust the import as needed

GENDER_CHOICES = [
    ("male", "Male"),
    ("female", "Female"),
    ("other", "Other"),
]

class Farmer(models.Model):
    farmerId = models.AutoField(primary_key=True)
    firstName = models.CharField(max_length=100)
    lastName = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    nationalId = models.CharField(max_length=50, unique=True)
    phoneNumber = models.CharField(max_length=20)
    gpsLocation = models.CharField(max_length=100)
    farmerGroup = models.CharField(max_length=100, blank=True, null=True)
    landSize = models.DecimalField(max_digits=6, decimal_places=2)
    cropType = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    registrationDate = models.DateField(auto_now_add=True)
    bankDetails = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.firstName} {self.lastName}"