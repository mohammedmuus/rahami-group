from django import forms
from .models import Allocation, EnhancedAllocation
from processors.models import Processor
from sales_logistics.models import Order
from processor_allocation.models import Supervisor
from warehouse.models import Consignment
common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class SupervisorForm(forms.ModelForm):
    class Meta:
        model = Supervisor
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(attrs={"class": common_input_class})
        }

STATUS_CHOICES = [
    ("allocated", "Allocated"),
    ("in_progress", "In Progress"),
    ("returned", "Returned"),
    ("completed", "Completed"),
]

class AllocationForm(forms.ModelForm):
    processorName = forms.ModelChoiceField(
        queryset=Processor.objects.all(),
        widget=forms.Select(attrs={"class": common_input_class}),
        label="Processor"
    )

    supervisorName = forms.ModelChoiceField(
        queryset=Supervisor.objects.all(),
        widget=forms.Select(attrs={"class": common_input_class}),
        label="Supervisor"
    )

    order = forms.ModelChoiceField(
        queryset=Order.objects.all(),
        widget=forms.Select(attrs={"class": common_input_class}),
        label="Order"
    )

    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        widget=forms.Select(attrs={"class": common_input_class})
    )

    consignment = forms.ModelChoiceField(
        queryset=Consignment.objects.all(),
        required=False,
        widget=forms.Select(attrs={"class": common_input_class}),
        label="Consignment"
    )

    class Meta:
        model = Allocation
        fields = [
            "batchCode", "order", "consignment", "processorName", "task", "weightAllocated", "weightReturned",
            "startTime", "endTime", "supervisorName", "status"
        ]
        widgets = {
            "batchCode": forms.TextInput(attrs={"class": common_input_class, 'readonly':'readonly'}),
            "task": forms.Select(attrs={"class": common_input_class}),
            "weightAllocated": forms.NumberInput(attrs={"class": common_input_class}),
            "weightReturned": forms.NumberInput(attrs={"class": common_input_class}),
            "startTime": forms.DateTimeInput(attrs={"type": "datetime-local", "class": common_input_class}),
            "endTime": forms.DateTimeInput(attrs={"type": "datetime-local", "class": common_input_class}),
        }



class EnhancedMetricsForm(forms.ModelForm):
    class Meta:
        model = EnhancedAllocation
        fields = [
            "kernelWeight", "shellWeight", "rawMaterialCost", "shellCost",
            "stage1_input", "stage1_output", "stage1_loss",
            "stage2_output", "stage2_loss",
            "stage3_output", "stage3_loss",
            "stage4_output", "stage4_loss",
            "stage5_output", "stage5_loss",
            "grade_W180_kg", "grade_W240_kg", "grade_W320_kg",
            "grade_LWP1_kg", "grade_LWP2_kg", "grade_BB_kg", "grade_Split_kg",
            "initialWaste", "moistureLoss", "huskWaste", "piecesLoss", "dotsLoss",
            "waste_kg", "sale_price", "expectedRevenue", "netProfit",
        ]
        widgets = {
            field: forms.NumberInput(attrs={"class": common_input_class, "readonly": True})
            for field in fields
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False
        # Populate percentage fields dynamically (read-only for display)
        if self.instance.pk and self.instance.kernelWeight:
            total_kg = self.instance.kernelWeight
            for grade in ["W180", "W240", "W320", "WB", "LWP", "LWP2", "LWP3"]:
                kg_field = f"grade_{grade}_kg"
                percent_field = f"grade_{grade}"
                if hasattr(self.instance, kg_field) and getattr(self.instance, kg_field) is not None:
                    percent = (getattr(self.instance, kg_field) / total_kg * 100) if total_kg else 0
                    self.fields[percent_field] = forms.DecimalField(
                        max_digits=5, decimal_places=2, initial=percent,
                        widget=forms.NumberInput(attrs={"class": common_input_class, "readonly": True}),
                        required = False
                    )