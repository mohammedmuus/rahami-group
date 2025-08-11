# processors/models.py
from django.db import models

STATUS_CHOICES = [
    ("active", "Active"),
    ("inactive", "Inactive"),
    ("on_leave", "On Leave"),
    ("terminated", "Terminated"),
]

GENDER_CHOICES = [
    ("male", "Male"),
    ("female", "Female"),
    ("other", "Other"),
]
#
# FACILITY_TYPES = [
#     ("warehouse", "Warehouse"),
#     ("industry", "Industry"),
#     ("other", "Other"),
# ]

class Facility(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Skill(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Processor(models.Model):
    processor_code = models.CharField(max_length=50, unique=True, null=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=20)
    facility = models.ForeignKey(Facility, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    join_date = models.DateField()
    skills = models.ManyToManyField(Skill, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.processor_code})"
