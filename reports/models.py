# reports/models.py
from django.db import models
from django.contrib.auth.models import User

class ReportLog(models.Model):
    REPORT_CATEGORIES = [
        ("finance", "Finance"),
        ("sales", "Sales"),
        ("inventory", "Inventory"),
        ("traceability", "Traceability"),
        ("operations", "Operations"),
        ("processor", "Processor Performance"),
        ("custom", "Custom")
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=30, choices=REPORT_CATEGORIES)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_on = models.DateTimeField(auto_now_add=True)
    format = models.CharField(max_length=10, choices=[("pdf", "PDF"), ("excel", "Excel")])
    filters_applied = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.category})"


from django.db import models
from finance.models import Income, Expense

class ProfitLossAdjustment(models.Model):
    category = models.CharField(max_length=100)
    amount = models.DecimalField(decimal_places=2, default=0.00, max_digits=15)
    group = models.CharField(max_length=50, choices=[
        ('revenue', 'Revenue'),
        ('cogs', 'COGS'),
        ('sga', 'SG&A'),
        ('other', 'Other Expenses'),
        ('taxes', 'Taxes')
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.category} - {self.amount}"