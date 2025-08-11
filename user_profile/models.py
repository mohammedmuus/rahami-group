# user_profile/models.py
from django.db import models
from django.contrib.auth.models import User

MODULE_CHOICES = [
    ("dashboard", "Dashboard"),
    ("finance", "Finance"),
    ("sales", "Sales"),
    ("warehouse", "Warehouse"),
    ("processors", "Processors"),
    ("buyers", "Buyers"),
    ("reports", "Reports"),
    ("tasks", "Tasks"),
    ("farmers", "Farmers"),
    ("data_entry", "Data Entry"),
    ("user_profile", "Settings"),
]

GROUP_CHOICES = [
    ("admin", "Admin Group"),
    ("finance", "Finance Group"),
    ("sales", "Sales Group"),
    ("warehouse", "Warehouse Group"),
    ("data_entry", "Data Entry Group"),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    group = models.CharField(max_length=50, choices=GROUP_CHOICES)
    modules_access = models.ManyToManyField("Module", blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.role}"

class Module(models.Model):
    code = models.CharField(max_length=50, choices=MODULE_CHOICES, unique=True)
    label = models.CharField(max_length=100)

    def __str__(self):
        return self.label
