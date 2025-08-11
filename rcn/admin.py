from django.contrib import admin
from .models import RCNOrder

@admin.register(RCNOrder)
class RCNOrderAdmin(admin.ModelAdmin):
    list_display = ['customer_name', 'quantity_kg', 'product_type', 'created_at']
    search_fields = ['customer_name']
