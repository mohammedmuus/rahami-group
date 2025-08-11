from django.db import models
from buyers.models import Buyer
from products.models import Product

ORDER_STATUSES = [
    ("draft", "Draft"),
    ("confirmed", "Confirmed"),
    ("processing", "Processing"),
    ("shipped", "Shipped"),
    ("delivered", "Delivered"),
    ("completed", "Completed"),
]

SHIPMENT_STATUSES = [
    ("preparing", "Preparing"),
    ("in_transit", "In Transit"),
    ("delivered", "Delivered"),
    ("cancelled", "Cancelled"),
]

SHIPPING_METHOD_CHOICES = [
    ("air", "Air"),
    ("sea", "Sea"),
    ("road", "Road"),
    ("rail", "Rail"),
]

CURRENCY_CHOICES = [
    ("USD", "US Dollars"),
    ("TZS", "Tanzanian Shillings"),
]

class Order(models.Model):
    ORDER_TYPES = [
        ("premium", "Premium Processed Kernels"),
        ("semi", "Semi Processed Kernels"),
    ]

    orderNumber = models.CharField(max_length=50, unique=True, blank=True)
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name="orders")
    product_type = models.CharField(max_length=20, choices=ORDER_TYPES, default="premium")
    quantity_kg = models.FloatField(null=True)
    orderDate = models.DateField()
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="TZS")
    status = models.CharField(max_length=20, choices=ORDER_STATUSES, default="draft")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True)

    # Cost fields for RCN calculations
    cost_purchasing = models.FloatField(default=0)
    cost_semi = models.FloatField(default=0)
    cost_dry = models.FloatField(default=0)
    cost_pill = models.FloatField(default=0)
    cost_grade = models.FloatField(default=0)
    cost_fumigation = models.FloatField(default=0)
    cost_box = models.FloatField(default=0)
    cost_contingency = models.FloatField(default=0)
    cost_admin = models.FloatField(default=0)
    cost_other_type = models.FloatField(default=0)
    cost_other_value = models.FloatField(default=0)

    # Price fields
    price_w180 = models.FloatField(default=0)
    price_w240 = models.FloatField(default=0)
    price_w320 = models.FloatField(default=0)
    price_pieces = models.FloatField(default=0)
    price_dots = models.FloatField(default=0)

    # Grade distribution fields
    grade_w180 = models.FloatField(default=0)
    grade_w240 = models.FloatField(default=0)
    grade_w320 = models.FloatField(default=0)
    grade_wb = models.FloatField(default=0)
    grade_lwp = models.FloatField(default=0)
    grade_lwp2 = models.FloatField(default=0)
    grade_lwp3 = models.FloatField(default=0)

    exchange_rate = models.FloatField(default=2400)

    def __str__(self):
        return f"Order {self.orderNumber} - {self.buyer.companyName}"

    def save(self, *args, **kwargs):
        if not self.orderNumber:
            last_order = Order.objects.order_by('-id').first()
            last_number = int(last_order.orderNumber) if last_order and last_order.orderNumber.isdigit() else 999
            self.orderNumber = str(last_number + 1)
        # Enforce RCN defaults on save
        if self.exchange_rate <= 100:  # Filter out unreasonable values like 1.0
            self.exchange_rate = 2400
        if not self.cost_other_type or self.cost_other_value <= 0:
            self.cost_other_value = 0
        # Reset prices to 0 to rely on view defaults
        for field in ['price_w180', 'price_w240', 'price_w320', 'price_pieces', 'price_dots']:
            if getattr(self, field) <= 0:
                setattr(self, field, 0)
        super().save(*args, **kwargs)

class Shipment(models.Model):
    shipmentNumber = models.CharField(max_length=50, unique=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="shipments")
    shippingMethod = models.CharField(max_length=50, choices=SHIPPING_METHOD_CHOICES)
    departureDate = models.DateField()
    status = models.CharField(max_length=20, choices=SHIPMENT_STATUSES, default="preparing")

    def __str__(self):
        return f"Shipment {self.shipmentNumber} for {self.order.buyer.companyName}"