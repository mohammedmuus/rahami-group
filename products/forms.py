# products/forms.py
from django import forms
from .models import Product

input_class = "w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"



class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': input_class}),
            'description': forms.Textarea(attrs={'class': input_class}),
            'category': forms.Select(attrs={'class': input_class}),  # ✅ Add dropdown for category
        }