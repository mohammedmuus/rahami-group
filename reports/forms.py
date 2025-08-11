from django import forms
from .models import ProfitLossAdjustment


common_input_class = "w-full px-3 py-2 border border-green-200 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class ProfitLossForm(forms.ModelForm):
    class Meta:
        model = ProfitLossAdjustment
        fields = ['category', 'amount', 'group']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': common_input_class}),
        }