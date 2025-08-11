from django import forms
from .models import FarmerCalculation

input_class = "w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class FarmerCalculationForm(forms.ModelForm):
    class Meta:
        model = FarmerCalculation
        fields = ['farmer_name', 'rcn_quantity_kg', 'waste_percentage', 'uplift_percentage']
        widgets = {
            'farmer_name': forms.TextInput(attrs={'class': input_class, 'placeholder': 'Farmer name'}),
            'rcn_quantity_kg': forms.NumberInput(attrs={'class': input_class, 'placeholder': 'RCN Quantity in KG'}),
            'waste_percentage': forms.NumberInput(attrs={'class': input_class}),
            'uplift_percentage': forms.NumberInput(attrs={'class': input_class}),
        }