from django import forms
from .models import Order, Shipment, Product

common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"



class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["buyer", "product", "product_type", "quantity_kg", "orderDate", "currency", "status"]
        widgets = {
            "buyer": forms.Select(attrs={"class": common_input_class}),
            "product": forms.Select(attrs={"class": common_input_class}),  # ✅ show dropdown
            "product_type": forms.Select(attrs={"class": common_input_class}),
            "quantity_kg": forms.NumberInput(attrs={"class": common_input_class}),
            "orderDate": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "currency": forms.Select(attrs={"class": common_input_class}),
            "status": forms.Select(attrs={"class": common_input_class}),
        }

class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ["shipmentNumber", "order", "shippingMethod", "departureDate", "status"]
        widgets = {
            "shipmentNumber": forms.TextInput(attrs={"class": common_input_class}),
            "order": forms.Select(attrs={"class": common_input_class}),
            "shippingMethod": forms.Select(attrs={"class": common_input_class}),
            "departureDate": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "status": forms.Select(attrs={"class": common_input_class}),
        }