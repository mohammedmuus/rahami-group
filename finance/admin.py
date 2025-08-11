from django.contrib import admin
from .models import (
    Expense, ExpenseCategory, Income, IncomeCategory,
    Asset, AssetCategory, Liability, LiabilityCategory
)

admin.site.register([
    Expense, ExpenseCategory, Income, IncomeCategory,
    Asset, AssetCategory, Liability, LiabilityCategory
])