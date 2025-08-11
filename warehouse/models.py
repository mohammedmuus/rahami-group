# warehouse/models.py
import uuid
from django.db import models
from farmers_traceability.models import Farmer
from buyers.models import Buyer
import uuid
from io import BytesIO
from django.core.files import File
import qrcode
from django.urls import reverse
from django.utils import timezone
from django.conf import settings
from django.core.files.base import ContentFile





from django.db.models import Sum


# Existing models (Delivery, WarehouseReceipt, etc.) remain unchanged

class Amco(models.Model):
    name = models.CharField(max_length=100, unique=True)
    contact_person = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.name


class Warehouse(models.Model):
    name = models.CharField(max_length=100, unique=True)
    location = models.CharField(max_length=255)
    capacity_kg = models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return self.name


class Delivery(models.Model):
    delivery_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    amco = models.ForeignKey(Amco, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    date_delivered = models.DateTimeField()
    weight_kg = models.FloatField()
    grade = models.CharField(max_length=1, choices=[("A", "A"), ("B", "B"), ("C", "C")])
    moisture_content = models.FloatField()
    BATCH_CHOICES = [("A", "Batch A"), ("B", "Batch B"), ("C", "Batch C"), ("D", "Batch D")]
    DELIVERY_TYPE_CHOICES = [("rcn", "Raw RCN"), ("semi", "Semi Processed")]
    batch = models.CharField(max_length=1, choices=BATCH_CHOICES, default="A")
    delivery_type = models.CharField(max_length=10, choices=DELIVERY_TYPE_CHOICES, default="rcn")

    def __str__(self):
        return f"Delivery {self.delivery_id} - {self.farmer}"

class WarehouseReceipt(models.Model):
    receipt_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    amco = models.ForeignKey(Amco, on_delete=models.CASCADE)
    total_volume_kg = models.FloatField()
    receipt_date = models.DateTimeField()
    receipt_qr_code = models.TextField()

    def __str__(self):
        return f"Receipt {self.receipt_id}"



class AuctionBid(models.Model):
    bid_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    auction_id = models.CharField(max_length=100)
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE)
    price_per_kg = models.FloatField()
    quantity_bid_kg = models.FloatField()
    is_winning_bid = models.BooleanField(default=False)
    bid_timestamp = models.DateTimeField()

    def __str__(self):
        return f"Bid {self.bid_id} - {self.buyer}"

class AuctionPurchase(models.Model):
    purchase_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE)
    warehouse_receipt = models.ForeignKey(WarehouseReceipt, on_delete=models.CASCADE)
    auction_id = models.CharField(max_length=100)
    quantity_kg = models.FloatField()
    price_per_kg = models.FloatField()
    total_paid = models.FloatField()
    payment_date = models.DateTimeField()
    payment_status = models.CharField(max_length=20, choices=[("paid", "Paid"), ("pending", "Pending"), ("verified", "Verified")])

    def __str__(self):
        return f"Purchase {self.purchase_id}"

class PaymentDistribution(models.Model):
    payment_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    auction_id = models.CharField(max_length=100)
    gross_amount = models.FloatField()
    deductions = models.JSONField()
    net_paid = models.FloatField()
    payment_date = models.DateTimeField()
    method = models.CharField(max_length=20, choices=[("bank", "Bank"), ("mobile", "Mobile Money")])

    def __str__(self):
        return f"Payment {self.payment_id} - {self.farmer}"






def _qr_domain() -> str:
    """
    Single canonical domain for QR links (failover handled by DNS/LB).
    Ensures no trailing slash to avoid double slashes in URLs.
    """
    return getattr(settings, "QR_DOMAIN", "https://ragsys.co.tz").strip().rstrip("/")


class Traceability(models.Model):
    trace_id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)

    purchase = models.ForeignKey('AuctionPurchase', on_delete=models.SET_NULL, null=True, blank=True)
    warehouse_receipt = models.ForeignKey('WarehouseReceipt', on_delete=models.SET_NULL, null=True, blank=True)
    farmer = models.ForeignKey('Farmer', on_delete=models.SET_NULL, null=True, blank=True)

    qr_code_link = models.TextField(blank=True)
    qr_code_image = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    def __str__(self):
        return f"Traceability {self.trace_id}"

    def get_absolute_url(self):
        return reverse('warehouse:traceability_detail', args=[str(self.trace_id)])

    def _full_url(self) -> str:
        return f"{_qr_domain()}{self.get_absolute_url()}"

    def _make_qr_png(self, url: str) -> ContentFile:
        img = qrcode.make(url)
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return ContentFile(buf.read())

    def save(self, *args, **kwargs):
        # Always keep link in sync with the canonical domain
        url = self._full_url()
        if not self.qr_code_link or self.qr_code_link != url:
            self.qr_code_link = url

        # (Re)generate QR image for the canonical URL
        img_content = self._make_qr_png(url)
        file_name = f"trace_{self.trace_id}.png"
        self.qr_code_image.save(file_name, img_content, save=False)

        super().save(*args, **kwargs)



# warehouse/models.py (updated with expanded fields and new models for Packaging, Sales)



from django.db import models
from django.db.models import Sum
from django.utils import timezone

# Consignment (unchanged core fields)
class Consignment(models.Model):
    warehouse = models.ForeignKey('Warehouse', on_delete=models.CASCADE)
    amco = models.ForeignKey('Amco', on_delete=models.CASCADE, null=True, blank=True)
    initial_kg = models.FloatField(help_text="Initial kilograms received for this consignment")
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=[('open', 'Open'), ('closed', 'Closed')], default='open')
    deliveries = models.ManyToManyField('Delivery', blank=True, help_text="Associated deliveries from farmers")
    batch = models.CharField(max_length=1, choices=Delivery.BATCH_CHOICES, default="A")
    delivery_type = models.CharField(max_length=10, choices=Delivery.DELIVERY_TYPE_CHOICES, default="rcn")
    weight_kg = models.FloatField(default=0)  # Add if not present for deduction logic

    def __str__(self):
        return f"Consignment {self.id} - {self.warehouse} ({self.status})"

    def close(self):
        self.status = 'closed'
        self.end_date = timezone.now().date()
        self.save()

    def get_rates(self):
        # Compute average rates from daily entries
        # Semi-Processing Entry
        semi = SemiProcessingEntry.objects.filter(consignment=self).aggregate(
            total_input=Sum('input_rcn'), total_output=Sum('output_semi')
        )
        semi_rate = (semi['total_output'] or 0) / (semi['total_input'] or 1) or 0.27

        # Drying Entry
        dry = DryingEntry.objects.filter(consignment=self).aggregate(
            total_input=Sum('input_semi'), total_loss=Sum('moisture_loss')
        )
        dry_loss = (dry['total_loss'] or 0) / (dry['total_input'] or 1) or 0.07

        # Dehusking Entry (using kg_inn as input)
        dehusking = DehuskingEntry.objects.filter(consignment=self).aggregate(
            total_input=Sum('kg_inn'), total_husk=Sum('husk')
        )
        husk_loss = (dehusking['total_husk'] or 0) / (dehusking['total_input'] or 1) or 0.12

        # Pieces Sorting Entry (using pieces_loss field)
        pieces = PiecesSortingEntry.objects.filter(consignment=self).aggregate(
            total_input=Sum('input_husked'), total_pieces_loss=Sum('pieces_loss')
        )
        pieces_loss = (pieces['total_pieces_loss'] or 0) / (pieces['total_input'] or 1) or 0.10

        # Dots Grading Entry (assuming dots_loss field)
        dots = DotsGradingEntry.objects.filter(consignment=self).aggregate(
            total_input=Sum('input_whole'), total_dots_loss=Sum('dots_loss')
        )
        dots_loss = (dots['total_dots_loss'] or 0) / (dots['total_input'] or 1) or 0.06

        return {
            'semi_rate': semi_rate,
            'dry_loss': dry_loss,
            'husk_loss': husk_loss,
            'pieces_loss': pieces_loss,
            'dots_loss': dots_loss,
        }

    def get_grade_dist(self):
        grades = GradeEntry.objects.filter(consignment=self).aggregate(
            total_w180=Sum('w180'),
            total_w240=Sum('w240'),
            total_w320=Sum('w320'),
            total_wb=Sum('wb'),
            total_lwp=Sum('lwp'),
            total_lwp2=Sum('lwp2'),
            total_lwp3=Sum('lwp3'),
            total_ws=Sum('ws'),
            total_sk1=Sum('sk1'),
            total_sk2=Sum('sk2'),
            total_swp=Sum('swp'),
            total_dwt=Sum('dwt'),
            total_scotch=Sum('scotch'),
            total_west=Sum('west'),
            total_hp=Sum('hp'),
            total_browm=Sum('browm'),
            total_mould=Sum('mould'),
            total_husk_magnda=Sum('husk_magnda'),
        )
        total_premium = sum(v or 0 for v in grades.values())
        if total_premium == 0:
            return {
                'w180': 0, 'w240': 0, 'w320': 0, 'wb': 0, 'lwp': 0, 'lwp2': 0, 'lwp3': 0,
                'ws': 0, 'sk1': 0, 'sk2': 0, 'swp': 0, 'dwt': 0, 'scotch': 0, 'west': 0, 'hp': 0,
                'browm': 0, 'mould': 0, 'husk_magnda': 0,
            }
        return {
            'w180': ((grades['total_w180'] or 0) / total_premium) * 100,
            'w240': ((grades['total_w240'] or 0) / total_premium) * 100,
            'w320': ((grades['total_w320'] or 0) / total_premium) * 100,
            'wb': ((grades['total_wb'] or 0) / total_premium) * 100,
            'lwp': ((grades['total_lwp'] or 0) / total_premium) * 100,
            'lwp2': ((grades['total_lwp2'] or 0) / total_premium) * 100,
            'lwp3': ((grades['total_lwp3'] or 0) / total_premium) * 100,
            'ws': ((grades['total_ws'] or 0) / total_premium) * 100,
            'sk1': ((grades['total_sk1'] or 0) / total_premium) * 100,
            'sk2': ((grades['total_sk2'] or 0) / total_premium) * 100,
            'swp': ((grades['total_swp'] or 0) / total_premium) * 100,
            'dwt': ((grades['total_dwt'] or 0) / total_premium) * 100,
            'scotch': ((grades['total_scotch'] or 0) / total_premium) * 100,
            'west': ((grades['total_west'] or 0) / total_premium) * 100,
            'hp': ((grades['total_hp'] or 0) / total_premium) * 100,
            'browm': ((grades['total_browm'] or 0) / total_premium) * 100,
            'mould': ((grades['total_mould'] or 0) / total_premium) * 100,
            'husk_magnda': ((grades['total_husk_magnda'] or 0) / total_premium) * 100,
        }
# Updated SemiProcessingEntry (for Cutting sheet: added shells, mould, waste_build = shells + mould, total = input_rcn)
class SemiProcessingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='semi_entries')
    date = models.DateField(default=timezone.now)
    input_rcn = models.FloatField()
    output_semi = models.FloatField()
    shells = models.FloatField(default=0)
    mould = models.FloatField(default=0)
    waste_build = models.FloatField(editable=False, null=True)  # shells + mould
    total = models.FloatField(editable=False, null=True)  # input_rcn (or adjust as needed)

    def save(self, *args, **kwargs):
        self.waste_build = self.shells + self.mould
        self.total = self.input_rcn  # Or self.output_semi + self.waste_build if that's the intent
        super().save(*args, **kwargs)

# DryingEntry (unchanged, but now visible in detail with computations)
class DryingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='drying_entries')
    date = models.DateField(default=timezone.now)
    input_semi = models.FloatField()
    output_dried = models.FloatField()
    moisture_loss = models.FloatField(editable=False)

    def save(self, *args, **kwargs):
        self.moisture_loss = self.input_semi - self.output_dried
        super().save(*args, **kwargs)

# warehouse/models.py (updated DehuskingEntry to match Peeling sheet)

class DehuskingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='dehusking_entries')
    date = models.DateField(default=timezone.now)
    kg_inn = models.FloatField(help_text="KG INN (Input Dried)", null=True)
    whole = models.FloatField(default=0)
    ws = models.FloatField(default=0)
    lwp = models.FloatField(default=0)
    swp = models.FloatField(default=0)
    wb = models.FloatField(default=0)
    sk1 = models.FloatField(default=0)
    sk2 = models.FloatField(default=0)
    dwt = models.FloatField(default=0)
    sw = models.FloatField(default=0)
    husk = models.FloatField(default=0)
    mould = models.FloatField(default=0)
    total = models.FloatField(editable=False, null=True)

    def save(self, *args, **kwargs):
        self.total = (self.whole + self.ws + self.lwp + self.swp + self.wb + self.sk1 + self.sk2 + self.dwt + self.sw + self.husk + self.mould)
        super().save(*args, **kwargs)

# PiecesSortingEntry (unchanged)
class PiecesSortingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='pieces_entries')
    date = models.DateField(default=timezone.now)
    input_husked = models.FloatField()
    output_whole = models.FloatField()
    pieces_loss = models.FloatField(editable=False)

    def save(self, *args, **kwargs):
        self.pieces_loss = self.input_husked - self.output_whole
        super().save(*args, **kwargs)

# DotsGradingEntry (unchanged)
class DotsGradingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='dots_entries')
    date = models.DateField(default=timezone.now)
    input_whole = models.FloatField()
    output_premium = models.FloatField()
    dots_loss = models.FloatField(editable=False)

    def save(self, *args, **kwargs):
        self.dots_loss = self.input_whole - self.output_premium
        super().save(*args, **kwargs)

# Updated GradeEntry (expanded with all grades from Excel)
class GradeEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='grade_entries')
    date = models.DateField()
    kg_inn = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # New field
    w180 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    w240 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    w320 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    wb = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lwp = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lwp2 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lwp3 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    ws = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sk1 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sk2 = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    swp = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    dwt = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    scotch = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    west = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hp = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    browm = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    mould = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    husk_magnda = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    @property
    def total(self):
        return (self.w180 + self.w240 + self.w320 + self.wb + self.lwp + self.lwp2 +
                self.lwp3 + self.ws + self.sk1 + self.sk2 + self.swp + self.dwt +
                self.scotch + self.west + self.hp + self.browm + self.mould + self.husk_magnda)

    def _str_(self):
        return f"Grade Entry - {self.date}"

# New PackagingEntry (for Packaging sheet: kg, boxes, percentages)
class PackagingEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='packaging_entries')
    date = models.DateField(default=timezone.now)
    grade = models.CharField(max_length=50)  # e.g., 'W180', 'W240'
    kg = models.FloatField()
    boxes = models.FloatField()
    percentage = models.FloatField(default=0)  # e.g., 19%

# New SalesEntry (for Sales sheet: link to AuctionPurchase or new)
class SalesEntry(models.Model):
    consignment = models.ForeignKey(Consignment, on_delete=models.CASCADE, related_name='sales_entries')
    date = models.DateField(default=timezone.now)
    buyer = models.ForeignKey(Buyer, on_delete=models.SET_NULL, null=True)  # Link to existing
    quantity_kg = models.FloatField()
    price_per_kg = models.FloatField()
    total_paid = models.FloatField(editable=False)

    def save(self, *args, **kwargs):
        self.total_paid = self.quantity_kg * self.price_per_kg
        super().save(*args, **kwargs)