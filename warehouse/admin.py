# warehouse/admin.py
from django.contrib import admin
from .models import Delivery, WarehouseReceipt, AuctionBid, AuctionPurchase, PaymentDistribution, Traceability
from django.utils.html import format_html

admin.site.register(Delivery)
admin.site.register(WarehouseReceipt)
admin.site.register(AuctionBid)
admin.site.register(AuctionPurchase)
admin.site.register(PaymentDistribution)


@admin.register(Traceability)
class TraceabilityAdmin(admin.ModelAdmin):
    list_display = ('purchase', 'get_farmers', 'qr_code_image')

    def get_farmers(self, obj):
        return ", ".join(str(f) for f in obj.farmer_ids.all()) if hasattr(obj.farmer_ids, 'all') else obj.farmer_ids

    get_farmers.short_description = 'Farmers'


