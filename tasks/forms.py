from django import forms
from .models import Task, Event, TaskResponse

# Common styling for form inputs
common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = [
            "title",
            "description",
            "assigned_to_user",
            "assigned_to_module",
            "due_date",
            "task_type",
            "requires_approval"
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": common_input_class}),
            "description": forms.Textarea(attrs={
                "class": common_input_class,
                "rows": 4,
                "placeholder": "Describe the task in detail..."
            }),
            "assigned_to_user": forms.Select(attrs={"class": common_input_class}),
            "assigned_to_module": forms.Select(attrs={"class": common_input_class}),
            "due_date": forms.DateInput(attrs={"type": "date", "class": common_input_class}),
            "task_type": forms.Select(attrs={"class": common_input_class}),
            "requires_approval": forms.CheckboxInput(attrs={"class": "form-checkbox h-5 w-5 text-green-600"})
        }

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["label", "category", "module"]
        widgets = {
            "label": forms.TextInput(attrs={"class": common_input_class}),
            "category": forms.TextInput(attrs={"class": common_input_class}),
            "module": forms.Select(attrs={"class": common_input_class})
        }

class TaskResponseForm(forms.ModelForm):
    class Meta:
        model = TaskResponse
        fields = ["message", "attachment"]
        widgets = {
            "message": forms.Textarea(attrs={
                "class": common_input_class,
                "rows": 4,
                "placeholder": "Enter your response or clarification..."
            }),
            "attachment": forms.ClearableFileInput(attrs={
                "class": "block w-full text-sm text-gray-700 border-gray-300 rounded-md focus:ring-green-600 focus:border-green-600"
            })
        }