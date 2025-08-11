# user_profile/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile

common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class UserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": common_input_class}))
    class Meta:
        model = User
        fields = ["username", "email", "password", "first_name", "last_name"]
        widgets = {
            "username": forms.TextInput(attrs={"class": common_input_class}),
            "email": forms.EmailInput(attrs={"class": common_input_class}),
            "first_name": forms.TextInput(attrs={"class": common_input_class}),
            "last_name": forms.TextInput(attrs={"class": common_input_class}),
        }

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["role", "group", "modules_access", "is_active"]
        widgets = {
            "role": forms.TextInput(attrs={"class": common_input_class}),
            "group": forms.Select(attrs={"class": common_input_class}),
            "modules_access": forms.CheckboxSelectMultiple(),
            "is_active": forms.CheckboxInput(attrs={"class": "ml-2"}),
        }




class ChangePasswordForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label="Select User",
        widget=forms.Select(attrs={"class": common_input_class})
    )
    new_password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={"class": common_input_class}),
    )
    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={"class": common_input_class}),
    )

    def clean(self):
        cleaned_data = super().clean()
        pw1 = cleaned_data.get("new_password")
        pw2 = cleaned_data.get("confirm_password")
        if pw1 != pw2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data