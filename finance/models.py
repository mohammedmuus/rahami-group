# finance/models.py
from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product
from buyers.models import Buyer
User = get_user_model()


# ──────────────── EXPENSES ────────────────
class ExpenseCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def _str_(self):
        return self.name


class Expense(models.Model):
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True)
    description = models.TextField(blank=True)
    department = models.CharField(max_length=100, blank=True)
    project = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.category} - {self.amount}"


# ──────────────── INCOME (REVENUE) ────────────────
class IncomeCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Income(models.Model):
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.ForeignKey(IncomeCategory, on_delete=models.SET_NULL, null=True)
    client = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    project = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.category} - {self.amount}"


# ──────────────── ASSETS ────────────────
class AssetCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Asset(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(AssetCategory, on_delete=models.SET_NULL, null=True)
    value = models.DecimalField(max_digits=12, decimal_places=2)
    purchase_date = models.DateField()
    depreciation_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # optional
    current_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    project = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.current_value}"


# ──────────────── LIABILITIES ────────────────
class LiabilityCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Liability(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(LiabilityCategory, on_delete=models.SET_NULL, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    project = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.amount}"














# INVOICES

from django.db import models
from django.utils import timezone
from processor_allocation.models import Allocation  # External module for weightReturned
from buyers.models import Buyer  # External module for buyer details
from sales_logistics.models import Order  # External module for order details
from products.models import Product  # External module for product type (referenced via Order)


from django.db import models, transaction
from django.utils import timezone

class Invoice(models.Model):
    """
    Model to store invoice information and financial summary for PDF and history.
    Supports one invoice per allocation to prevent duplicates.
    """
    INVOICE_TYPE_CHOICES = [
        ('cashew', 'Cashew'),
        ('other', 'Other'),
    ]

    invoice_type = models.CharField(max_length=10, choices=INVOICE_TYPE_CHOICES, default='cashew')

    # Only ONE invoice per allocation
    allocation = models.OneToOneField(
        'processor_allocation.Allocation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoice'
    )

    # Optional for non-cashew products
    order = models.ForeignKey(
        'sales_logistics.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices'
    )

    buyer = models.ForeignKey(
        'buyers.Buyer',  # ✅ use string
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Buyer and customer info

    customer_name = models.CharField(max_length=255)
    quantity_kg = models.FloatField(default=0)
    product_type = models.CharField(max_length=50, default='cashew')

    # Financial summary
    total_cost = models.FloatField(default=0)
    total_revenue = models.FloatField(default=0)
    net_profit = models.FloatField(default=0)
    margin = models.FloatField(default=0)

    # Processing & grade summary
    processing_summary = models.JSONField(default=dict, blank=True)  # Stage-wise breakdown
    grade_percentages = models.JSONField(default=dict, blank=True)   # e.g., {"w180":30,"w240":40}
    grade_quantities = models.JSONField(default=dict, blank=True)    # e.g., {"w180":500,"w240":600}

    # Cost configuration history
    other_cost_type = models.CharField(max_length=100, default='CIF')
    other_cost_value = models.FloatField(default=0)

    # Unique invoice number
    invoice_number = models.CharField(max_length=30, unique=True, null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Invoice {self.invoice_number or 'Draft'} - {self.customer_name}"

    def save(self, *args, **kwargs):
        """
        Generate a unique invoice number only once when creating the record.
        Uses a transaction to prevent duplicates under high concurrency.
        """
        if not self.invoice_number:
            with transaction.atomic():
                prefix = 'INV-' + timezone.now().strftime('%Y%m%d')
                last_invoice = (
                    Invoice.objects.select_for_update()
                    .filter(invoice_number__startswith=prefix)
                    .order_by('invoice_number')
                    .last()
                )
                seq = 1
                if last_invoice:
                    try:
                        last_seq = int(last_invoice.invoice_number.split('-')[-1])
                        seq = last_seq + 1
                    except ValueError:
                        seq = 1
                self.invoice_number = f"{prefix}-{seq:04d}"

        super().save(*args, **kwargs)


from django.db import models
from django.utils import timezone
from processor_allocation.models import Allocation
from sales_logistics.models import Order
from buyers.models import Buyer
import jsonfield

class InvoiceDetail(models.Model):
    """
    Model to store detailed invoice data for both cashew and other products, including save functionality.
    """
    INVOICE_TYPE_CHOICES = [
        ('cashew', 'Cashew'),
        ('other', 'Other'),
    ]

    invoice_type = models.CharField(max_length=10, choices=INVOICE_TYPE_CHOICES)
    allocation = models.ForeignKey(Allocation, on_delete=models.SET_NULL, null=True, blank=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
    buyer = models.ForeignKey(Buyer, on_delete=models.SET_NULL, null=True, blank=True)
    customer_name = models.CharField(max_length=255)
    quantity_kg = models.FloatField()
    product_type = models.CharField(max_length=50)
    total_cost = models.FloatField(default=0)
    total_revenue = models.FloatField(default=0)
    net_profit = models.FloatField(default=0)
    margin = models.FloatField(default=0)
    processing_summary = models.JSONField(default=dict)
    grade_percentages = models.JSONField(default=dict)
    grade_quantities = models.JSONField(default=dict)
    other_cost_type = models.CharField(max_length=50, null=True, blank=True)
    form_data = models.JSONField(default=dict)
    waste_breakdown = models.JSONField(default=dict)
    other_cost_value = models.FloatField(null=True, blank=True)
    generated_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    prices = models.JSONField(default=dict)  # New field to store prices like {'w180': 8.0, ...}

    def __str__(self):
        return f"{self.customer_name} - {self.invoice_type} Invoice ({self.generated_at})"

    class Meta:
        verbose_name = "Invoice Detail"
        verbose_name_plural = "Invoice Details"
        ordering = ['-generated_at']