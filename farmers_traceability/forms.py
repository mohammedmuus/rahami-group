from django import forms
from .models import Farmer

input_class = "w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class FarmerForm(forms.ModelForm):
    class Meta:
        model = Farmer
        fields = '__all__'
        widgets = {
            'firstName': forms.TextInput(attrs={'class': input_class}),
            'lastName': forms.TextInput(attrs={'class': input_class}),
            'gender': forms.Select(attrs={'class': input_class}),
            'nationalId': forms.TextInput(attrs={'class': input_class}),
            'phoneNumber': forms.TextInput(attrs={'class': input_class}),
            'gpsLocation': forms.TextInput(attrs={'class': input_class}),
            'farmerGroup': forms.TextInput(attrs={'class': input_class}),
            'landSize': forms.NumberInput(attrs={'class': input_class}),
            'cropType': forms.Select(attrs={'class': input_class}),
            'bankDetails': forms.Textarea(
                attrs={'class': input_class, 'rows': 3, 'placeholder': 'Enter bank account info...'}),
        }