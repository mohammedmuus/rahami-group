# buyers/models.py

from django.db import models

class Buyer(models.Model):
    TIER_CHOICES = [
        ("gold", "Gold"),
        ("silver", "Silver"),
        ("bronze", "Bronze"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]
    COMPANY_TYPES = [
        ("processor", "Processor"),
        ("exporter", "Exporter"),
        ("trader", "Trader"),
    ]

    buyer_id = models.AutoField(primary_key=True)
    companyName = models.CharField(max_length=100, null=True)
    buyerCode = models.CharField(max_length=50, unique=True, null=True)
    contactPerson = models.CharField(max_length=100, null=True)
    email = models.EmailField(null=True)
    phone = models.CharField(max_length=20, null=True)
    country = models.CharField(max_length=50, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, null=True)
    tier = models.CharField(max_length=10, choices=TIER_CHOICES, default="bronze")

    # Added from warehouse
    license_number = models.CharField(max_length=100, null=True, blank=True)
    tin_number = models.CharField(max_length=100, null=True, blank=True)
    company_type = models.CharField(max_length=20, choices=COMPANY_TYPES, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    registered_on = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.companyName} ({self.buyerCode})"
