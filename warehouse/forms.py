from django import forms
from .models import Delivery, WarehouseReceipt, AuctionBid, AuctionPurchase, PaymentDistribution, Traceability, Amco, Warehouse, Consignment, SemiProcessingEntry, DryingEntry, DehuskingEntry, PiecesSortingEntry, DotsGradingEntry, GradeEntry, PackagingEntry, SalesEntry
from farmers_traceability.models import  Farmer
from sales_logistics.models import Order
from buyers.models import Buyer

common_input_class = "w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-600 focus:border-green-600"

class DeliveryForm(forms.ModelForm):
    class Meta:
        model = Delivery
        fields = '__all__'
        widgets = {
            'farmer': forms.Select(attrs={'class': common_input_class}),
            'amco': forms.Select(attrs={'class': common_input_class}),
            'warehouse': forms.Select(attrs={'class': common_input_class}),
            'date_delivered': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': common_input_class}),
            'weight_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'grade': forms.Select(attrs={'class': common_input_class}),
            'moisture_content': forms.NumberInput(attrs={'class': common_input_class}),
            'batch': forms.Select(attrs={'class': common_input_class}),
            'delivery_type': forms.Select(attrs={'class': common_input_class}),

        }

class WarehouseReceiptForm(forms.ModelForm):
    class Meta:
        model = WarehouseReceipt
        fields = '__all__'
        widgets = {
            'warehouse': forms.Select(attrs={'class': common_input_class}),
            'amco': forms.Select(attrs={'class': common_input_class}),
            'total_volume_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'receipt_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': common_input_class}),
            'receipt_qr_code': forms.TextInput(attrs={'class': common_input_class}),
        }

class AuctionBidForm(forms.ModelForm):
    class Meta:
        model = AuctionBid
        fields = '__all__'
        widgets = {
            'auction': forms.Select(attrs={'class': common_input_class}),
            'buyer': forms.Select(attrs={'class': common_input_class}),
            'price_per_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'quantity_bid_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'is_winning_bid': forms.CheckboxInput(attrs={'class': "form-checkbox h-5 w-5 text-green-600"}),
            'bid_timestamp': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': common_input_class}),
        }

class AuctionPurchaseForm(forms.ModelForm):
    class Meta:
        model = AuctionPurchase
        fields = '__all__'
        widgets = {
            'buyer': forms.Select(attrs={'class': common_input_class}),
            'warehouse_receipt': forms.Select(attrs={'class': common_input_class}),
            'auction': forms.Select(attrs={'class': common_input_class}),
            'quantity_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'price_per_kg': forms.NumberInput(attrs={'class': common_input_class}),
            'total_paid': forms.NumberInput(attrs={'class': common_input_class}),
            'payment_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': common_input_class}),
            'payment_status': forms.Select(attrs={'class': common_input_class}),
        }

class PaymentDistributionForm(forms.ModelForm):
    class Meta:
        model = PaymentDistribution
        fields = '__all__'
        widgets = {
            'farmer': forms.Select(attrs={'class': common_input_class}),
            'auction': forms.Select(attrs={'class': common_input_class}),
            'gross_amount': forms.NumberInput(attrs={'class': common_input_class}),
            'deductions': forms.Textarea(attrs={'class': common_input_class}),
            'net_paid': forms.NumberInput(attrs={'class': common_input_class}),
            'payment_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': common_input_class}),
            'method': forms.Select(attrs={'class': common_input_class}),
        }


class TraceabilityForm(forms.ModelForm):
    class Meta:
        model = Traceability
        fields = ['farmer']
        widgets = {
            'farmer': forms.Select(attrs={'class': common_input_class}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from warehouse.models import Delivery
        farmer_ids_with_deliveries = Delivery.objects.values_list('farmer__farmerId', flat=True).distinct()
        self.fields['farmer'].queryset = Farmer.objects.filter(farmerId__in=farmer_ids_with_deliveries)
class AmcoForm(forms.ModelForm):
    class Meta:
        model = Amco
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': common_input_class}),
            'contact_person': forms.TextInput(attrs={'class': common_input_class}),
            'phone': forms.TextInput(attrs={'class': common_input_class}),
        }

class WarehouseForm(forms.ModelForm):
    class Meta:
        model = Warehouse
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': common_input_class}),
            'location': forms.TextInput(attrs={'class': common_input_class}),
            'capacity_kg': forms.NumberInput(attrs={'class': common_input_class}),
        }



class ConsignmentForm(forms.ModelForm):
    class Meta:
        model = Consignment
        fields = ['warehouse', 'amco', 'initial_kg', 'batch', 'delivery_type', 'weight_kg', 'deliveries']
        widgets = {
            'warehouse': forms.Select(attrs={'class': common_input_class}),
            'amco': forms.Select(attrs={'class': common_input_class}),
            'initial_kg': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Enter initial kilograms', 'class': common_input_class}),
            'deliveries': forms.SelectMultiple(attrs={'class': common_input_class}),
            'batch': forms.Select(attrs={'class': common_input_class}),
            'delivery_type': forms.Select(attrs={'class': common_input_class}),
            'weight_kg': forms.NumberInput(attrs={'step': '0.01', 'class': common_input_class}),

        }



class DryingEntryForm(forms.ModelForm):
    class Meta:
        model = DryingEntry
        fields = ['date', 'input_semi', 'output_dried']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'input_semi': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Input Semi (kg)', 'class': common_input_class}),
            'output_dried': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Output Dried (kg)', 'class': common_input_class}),
        }

# warehouse/forms.py (updated DehuskingEntryForm)

class DehuskingEntryForm(forms.ModelForm):
    class Meta:
        model = DehuskingEntry
        fields = ['date', 'kg_inn', 'whole', 'ws', 'lwp', 'swp', 'wb', 'sk1', 'sk2', 'dwt', 'sw', 'husk', 'mould']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'kg_inn': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'KG INN (kg)', 'class': common_input_class}),
            'whole': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'WHOLE (kg)', 'class': common_input_class}),
            'ws': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'WS (kg)', 'class': common_input_class}),
            'lwp': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'LWP (kg)', 'class': common_input_class}),
            'swp': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SWP (kg)', 'class': common_input_class}),
            'wb': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'WB (kg)', 'class': common_input_class}),
            'sk1': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SK1 (kg)', 'class': common_input_class}),
            'sk2': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SK2 (kg)', 'class': common_input_class}),
            'dwt': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'DWT (kg)', 'class': common_input_class}),
            'sw': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SW (kg)', 'class': common_input_class}),
            'husk': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'HUSK (kg)', 'class': common_input_class}),
            'mould': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'MOULD (kg)', 'class': common_input_class}),
        }

class PiecesSortingEntryForm(forms.ModelForm):
    class Meta:
        model = PiecesSortingEntry
        fields = ['date', 'input_husked', 'output_whole']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'input_husked': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Input Husked (kg)', 'class': common_input_class}),
            'output_whole': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Output Whole (kg)', 'class': common_input_class}),
        }

class DotsGradingEntryForm(forms.ModelForm):
    class Meta:
        model = DotsGradingEntry
        fields = ['date', 'input_whole', 'output_premium']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'input_whole': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Input Whole (kg)', 'class': common_input_class}),
            'output_premium': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Output Premium (kg)', 'class': common_input_class}),
        }


        
# warehouse/forms.py (updated with new fields and new forms)


# Existing forms unchanged except GradeEntryForm and SemiProcessingEntryForm

class SemiProcessingEntryForm(forms.ModelForm):
    class Meta:
        model = SemiProcessingEntry
        fields = ['date', 'input_rcn', 'output_semi', 'shells', 'mould']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'input_rcn': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Input RCN (kg)', 'class': common_input_class}),
            'output_semi': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Output Semi (kg)', 'class': common_input_class}),
            'shells': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Shells (kg)', 'class': common_input_class}),
            'mould': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Mould (kg)', 'class': common_input_class}),
        }

class GradeEntryForm(forms.ModelForm):
    class Meta:
        model = GradeEntry
        fields = [
            'date', 'w180', 'w240', 'w320', 'wb', 'lwp', 'lwp2', 'lwp3', 'ws', 'sk1', 'sk2', 'swp', 'dwt', 'scotch', 'west', 'hp', 'browm', 'mould', 'husk_magnda'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'w180': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'W180 (kg)', 'class': common_input_class}),
            'w240': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'W240 (kg)', 'class': common_input_class}),
            'w320': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'W320 (kg)', 'class': common_input_class}),
            'wb': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'WB (kg)', 'class': common_input_class}),
            'lwp': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'LWP (kg)', 'class': common_input_class}),
            'lwp2': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'LWP2 (kg)', 'class': common_input_class}),
            'lwp3': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'LWP3 (kg)', 'class': common_input_class}),
            'ws': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'WS (kg)', 'class': common_input_class}),
            'sk1': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SK1 (kg)', 'class': common_input_class}),
            'sk2': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SK2 (kg)', 'class': common_input_class}),
            'swp': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'SWP (kg)', 'class': common_input_class}),
            'dwt': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'DWT (kg)', 'class': common_input_class}),
            'scotch': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Scotch (kg)', 'class': common_input_class}),
            'west': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'West (kg)', 'class': common_input_class}),
            'hp': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'HP (kg)', 'class': common_input_class}),
            'browm': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Browm (kg)', 'class': common_input_class}),
            'mould': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Mould (kg)', 'class': common_input_class}),
            'husk_magnda': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Husk (Magnda) (kg)', 'class': common_input_class}),
        }

# New PackagingEntryForm
class PackagingEntryForm(forms.ModelForm):
    class Meta:
        model = PackagingEntry
        fields = ['date', 'grade', 'kg', 'boxes', 'percentage']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'grade': forms.TextInput(attrs={'placeholder': 'Grade (e.g., W180)', 'class': common_input_class}),
            'kg': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'KG', 'class': common_input_class}),
            'boxes': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Boxes', 'class': common_input_class}),
            'percentage': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Percentage', 'class': common_input_class}),
        }

# New SalesEntryForm



class SalesEntryForm(forms.ModelForm):
    buyer = forms.ModelChoiceField(
        queryset=Buyer.objects.filter(orders__isnull=False).distinct(),
        widget=forms.Select(attrs={'class': common_input_class}),
        label="Buyer (From Order)"
    )

    class Meta:
        model = SalesEntry
        fields = ['date', 'buyer', 'quantity_kg', 'price_per_kg']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': common_input_class}),
            'quantity_kg': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Quantity KG', 'class': common_input_class}),
            'price_per_kg': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Price per KG', 'class': common_input_class}),
        }