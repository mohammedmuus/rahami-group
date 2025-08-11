# processors/forms.py
from django import forms
from .models import Processor, Skill, Facility

common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class}),
        }

class ProcessorForm(forms.ModelForm):
    skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={"class": common_input_class})
    )

    class Meta:
        model = Processor
        fields = "__all__"
        widgets = {
            "processor_code": forms.TextInput(attrs={"class": common_input_class}),
            "first_name": forms.TextInput(attrs={"class": common_input_class}),
            "last_name": forms.TextInput(attrs={"class": common_input_class}),
            "gender": forms.Select(attrs={"class": common_input_class}),
            "phone": forms.TextInput(attrs={"class": common_input_class}),
            "facility": forms.Select(attrs={"class": common_input_class}),
            "status": forms.Select(attrs={"class": common_input_class}),
            "join_date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
        }
