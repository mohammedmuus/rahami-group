from django import forms
from .models import Buyer

common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class BuyerForm(forms.ModelForm):
    class Meta:
        model = Buyer
        fields = "__all__"
        widgets = {
            "companyName": forms.TextInput(attrs={"class": common_input_class}),
            "buyerCode": forms.TextInput(attrs={"class": common_input_class}),
            "contactPerson": forms.TextInput(attrs={"class": common_input_class}),
            "email": forms.EmailInput(attrs={"class": common_input_class}),
            "phone": forms.TextInput(attrs={"class": common_input_class}),
            "country": forms.TextInput(attrs={"class": common_input_class}),
            "status": forms.Select(attrs={"class": common_input_class}),
            "tier": forms.Select(attrs={"class": common_input_class}),
            "license_number": forms.TextInput(attrs={"class": common_input_class}),
            "tin_number": forms.TextInput(attrs={"class": common_input_class}),
            "company_type": forms.Select(attrs={"class": common_input_class}),
            "address": forms.TextInput(attrs={"class": common_input_class}),
            "registered_on": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
        }