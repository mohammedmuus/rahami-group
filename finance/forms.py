from django import forms
from .models import (
    Expense, ExpenseCategory, Income, IncomeCategory,
    Asset, AssetCategory, Liability, LiabilityCategory,
    Invoice, InvoiceDetail
)

# Common CSS class for all inputs
common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

# ──────────────── EXPENSE FORMS ────────────────
class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["date", "category", "description", "amount", "project", "department"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "category": forms.Select(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3}),
            "amount": forms.NumberInput(attrs={"class": common_input_class}),
            "project": forms.Select(attrs={"class": common_input_class}),
            "department": forms.TextInput(attrs={"class": common_input_class}),
        }


class ExpenseCategoryForm(forms.ModelForm):
    class Meta:
        model = ExpenseCategory
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3, "placeholder": "Optional"}),
        }

# ──────────────── INCOME FORMS ────────────────
class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ["date", "category", "project", "description", "amount", "client"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "category": forms.Select(attrs={"class": common_input_class}),
            "project": forms.Select(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3}),
            "amount": forms.NumberInput(attrs={"class": common_input_class}),
            "client": forms.TextInput(attrs={"class": common_input_class}),
        }


class IncomeCategoryForm(forms.ModelForm):
    class Meta:
        model = IncomeCategory
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3, "placeholder": "Optional"}),
        }

# ──────────────── ASSET FORMS ────────────────
class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = ["name", "category", "value", "purchase_date", "depreciation_rate", "current_value", "project"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "category": forms.Select(attrs={"class": common_input_class}),
            "value": forms.NumberInput(attrs={"class": common_input_class}),
            "purchase_date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "depreciation_rate": forms.NumberInput(attrs={"class": common_input_class}),
            "current_value": forms.NumberInput(attrs={"class": common_input_class}),
            "project": forms.Select(attrs={"class": common_input_class}),
        }


class AssetCategoryForm(forms.ModelForm):
    class Meta:
        model = AssetCategory
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3, "placeholder": "Optional"}),
        }

# ──────────────── LIABILITY FORMS ────────────────
class LiabilityForm(forms.ModelForm):
    class Meta:
        model = Liability
        fields = ["name", "category", "amount", "due_date", "description", "project"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "category": forms.Select(attrs={"class": common_input_class}),
            "amount": forms.NumberInput(attrs={"class": common_input_class}),
            "due_date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3}),
            "project": forms.Select(attrs={"class": common_input_class}),
        }


class LiabilityCategoryForm(forms.ModelForm):
    class Meta:
        model = LiabilityCategory
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={"class": common_input_class, "rows": 3, "placeholder": "Optional"}),
        }


# ──────────────── INVOICE FORMS ────────────────
input_class = "w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"




# finance/forms.py
from django import forms
from processor_allocation.models import Allocation
from sales_logistics.models import Order

class InvoiceSelectionForm(forms.Form):
    """
    Form for initial invoice selection (product type and allocation/order).
    """
    customer_name = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={'class': 'border rounded p-2 w-full', 'placeholder': 'Customer name'})
    )
    quantity_kg = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'border rounded p-2 w-full', 'placeholder': 'Enter quantity (kg)', 'readonly': 'readonly'})
    )
    product_type = forms.ChoiceField(
        choices=[('cashew', 'Cashew'), ('other', 'Other Products')],
        widget=forms.Select(attrs={'class': 'border rounded p-2 w-full', 'id': 'id_product_type'})
    )
    allocation = forms.ModelChoiceField(
        queryset=Allocation.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'border rounded p-2 w-full', 'id': 'id_allocation'})
    )
    order = forms.ModelChoiceField(
        queryset=Order.objects.exclude(product_type__iexact='cashew'),
        required=False,
        widget=forms.Select(attrs={'class': 'border rounded p-2 w-full', 'id': 'id_order'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['allocation'].queryset = Allocation.objects.all()
        self.fields['order'].queryset = Order.objects.exclude(product_type__iexact='cashew')
        self.fields['product_type'].initial = 'cashew'

    def clean(self):
        cleaned_data = super().clean()
        product_type = cleaned_data.get('product_type')
        allocation = cleaned_data.get('allocation')
        order = cleaned_data.get('order')

        if product_type == 'cashew' and not allocation:
            raise forms.ValidationError("Please select an allocation for Cashew invoices.")
        elif product_type == 'other' and not order:
            raise forms.ValidationError("Please select an order for Other invoices.")
        return cleaned_data



class InvoiceOrderForm(forms.Form):
    """
    Form for selecting allocation or order to generate an invoice.
    """
    customer_name = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={'class': input_class, 'placeholder': 'Customer name'})
    )
    quantity_kg = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': input_class, 'placeholder': 'Enter quantity (kg)'})
    )
    product_type = forms.ChoiceField(
        choices=[('cashew', 'Cashew'), ('other', 'Other Products')],
        widget=forms.Select(attrs={'class': input_class, 'onchange': 'toggleForm(this.value)'})
    )
    allocation = forms.ModelChoiceField(
        queryset=None,  # Lazy-loaded in __init__
        required=False,
        widget=forms.Select(attrs={'class': input_class, 'id': 'id_allocation'})
    )
    order = forms.ModelChoiceField(
        queryset=None,  # Lazy-loaded in __init__
        required=False,
        widget=forms.Select(attrs={'class': input_class, 'id': 'id_order'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lazy import to prevent circular import
        from processor_allocation.models import Allocation
        from sales_logistics.models import Order

        self.fields['allocation'].queryset = Allocation.objects.all()
        self.fields['order'].queryset = Order.objects.exclude(product_type__iexact='cashew')
        self.fields['product_type'].initial = 'cashew'


class InvoiceForm(forms.ModelForm):
    """Form for creating or updating an Invoice instance."""
    class Meta:
        model = Invoice
        fields = [
            'invoice_type', 'allocation', 'order', 'buyer',
            'customer_name', 'quantity_kg', 'product_type'
        ]
        widgets = {
            'invoice_type': forms.Select(attrs={'class': input_class}),
            'customer_name': forms.TextInput(attrs={'class': input_class, 'placeholder': 'Customer name'}),
            'quantity_kg': forms.NumberInput(attrs={'class': input_class, 'placeholder': 'Quantity (kg)'}),
            'product_type': forms.TextInput(attrs={'class': input_class, 'readonly': 'readonly'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lazy imports
        from processor_allocation.models import Allocation
        from sales_logistics.models import Order
        from buyers.models import Buyer

        self.fields['allocation'].queryset = Allocation.objects.all()
        self.fields['order'].queryset = Order.objects.all()
        self.fields['buyer'].queryset = Buyer.objects.all()


class InvoiceDetailForm(forms.ModelForm):
    """Form for creating or updating an InvoiceDetail instance."""
    class Meta:
        model = InvoiceDetail
        fields = [
            'invoice_type', 'allocation', 'order', 'buyer', 'customer_name',
            'quantity_kg', 'product_type', 'total_cost', 'total_revenue',
            'net_profit', 'margin', 'processing_summary', 'grade_percentages',
            'grade_quantities', 'other_cost_type', 'other_cost_value'
        ]
        widgets = {
            'invoice_type': forms.Select(attrs={'class': input_class}),
            'customer_name': forms.TextInput(attrs={'class': input_class}),
            'quantity_kg': forms.NumberInput(attrs={'class': input_class}),
            'product_type': forms.TextInput(attrs={'class': input_class, 'readonly': 'readonly'}),
            'total_cost': forms.NumberInput(attrs={'class': input_class, 'readonly': 'readonly'}),
            'total_revenue': forms.NumberInput(attrs={'class': input_class, 'readonly': 'readonly'}),
            'net_profit': forms.NumberInput(attrs={'class': input_class, 'readonly': 'readonly'}),
            'margin': forms.NumberInput(attrs={'class': input_class, 'readonly': 'readonly'}),
            'other_cost_type': forms.TextInput(attrs={'class': input_class}),
            'other_cost_value': forms.NumberInput(attrs={'class': input_class}),
            'processing_summary': forms.HiddenInput(),
            'grade_percentages': forms.HiddenInput(),
            'grade_quantities': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Lazy imports to avoid circular import
        from processor_allocation.models import Allocation
        from sales_logistics.models import Order
        from buyers.models import Buyer

        self.fields['allocation'].queryset = Allocation.objects.all()
        self.fields['order'].queryset = Order.objects.all()
        self.fields['buyer'].queryset = Buyer.objects.all()

        # Make JSON fields read-only in the browser
        for field in ['processing_summary', 'grade_percentages', 'grade_quantities']:
            if field in self.fields:
                self.fields[field].widget.attrs['readonly'] = True