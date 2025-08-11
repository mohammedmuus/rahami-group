from django.contrib import admin
from .models import Buyer

@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ("companyName", "buyerCode", "contactPerson", "status", "tier")
    search_fields = ("companyName", "buyerCode", "contactPerson")
    list_filter = ("status", "tier", "country")
