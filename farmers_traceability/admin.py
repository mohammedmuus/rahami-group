
# farmers_traceability/admin.py
from django.contrib import admin
from .models import Farmer

@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ('firstName', 'lastName', 'phoneNumber', 'cropType', 'registrationDate')
    search_fields = ('firstName', 'lastName', 'phoneNumber', 'cropType')
