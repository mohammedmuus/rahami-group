from django import forms
from .models import RCNOrder

input_class = "w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class RCNOrderForm(forms.ModelForm):
    class Meta:
        model = RCNOrder
        fields = ['customer_name', 'quantity_kg', 'product_type']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': input_class, 'placeholder': 'Customer name'}),
            'quantity_kg': forms.NumberInput(attrs={'class': input_class, 'placeholder': 'Enter quantity (e.g., 5582.58)'}),
            'product_type': forms.Select(attrs={'class': input_class}),
        }

    # Set the default value for product_type to 'premium'
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product_type'].initial = 'premium'
