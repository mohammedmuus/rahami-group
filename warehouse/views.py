from django.shortcuts import render, redirect, get_object_or_404
from .models import Delivery, WarehouseReceipt, AuctionBid, AuctionPurchase, PaymentDistribution, Traceability, Amco, Warehouse, Consignment, SemiProcessingEntry, DryingEntry, DehuskingEntry, PiecesSortingEntry, DotsGradingEntry, GradeEntry, SalesEntry, PackagingEntry
from .forms import (
    DeliveryForm, WarehouseReceiptForm, AuctionBidForm,
    AuctionPurchaseForm, PaymentDistributionForm, TraceabilityForm, AmcoForm, WarehouseForm,
    ConsignmentForm, SemiProcessingEntryForm, DryingEntryForm, DehuskingEntryForm, PiecesSortingEntryForm, DotsGradingEntryForm, GradeEntryForm,   PackagingEntryForm, SalesEntryForm
)
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from tasks.models import Task, Event
from django.utils import timezone
from finance.utils import calculate_rcn_premium, calculate_cost_totals, calculate_rcn_semi

from django.db.models import Sum, F

@login_required
def ware_house(request):
    recent_deliveries = Delivery.objects.select_related("farmer", "amco").order_by("-date_delivered")[:5]
    recent_receipts = WarehouseReceipt.objects.select_related("warehouse", "amco").order_by("-receipt_date")[:5]
    delivery_count = Delivery.objects.count()
    receipt_count = WarehouseReceipt.objects.count()
    events = Event.objects.order_by("-timestamp")[:10]
    tasks_support = Task.objects.filter(assigned_to_module="warehouse").order_by("-due_date")

    # === Notifications Logic ===
    today = timezone.now().date()
    notifications = []

    for task in tasks_support:
        if task.status != "closed":
            if task.is_due_tomorrow():
                notifications.append({
                    "message": f"⏳ Task \"{task.title}\" is due tomorrow.",
                    "type": "warning",
                    "created_at": task.created_at
                })
            elif task.is_overdue():
                notifications.append({
                    "message": f"⚠️ Task \"{task.title}\" deadline passed. Kindly consult your supervisor.",
                    "type": "danger",
                    "created_at": task.created_at
                })

    return render(request, "warehouse_dashboard.html", {
        "recent_deliveries": recent_deliveries,
        "recent_receipts": recent_receipts,
        "delivery_count": delivery_count,
        "receipt_count": receipt_count,
        "events": events,
        "tasks_support": tasks_support,
        "notifications": notifications,
    })





@login_required
def amco_management(request):
    form = AmcoForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:amco_management")

    amcos = Amco.objects.all()
    return render(request, "amco_management.html", {
        "form": form,
        "amcos": amcos,
    })

@login_required
def amco_delete(request, pk):
    Amco.objects.filter(pk=pk).delete()
    return redirect("warehouse:amco_management")


@login_required
def warehouse_management(request):
    form = WarehouseForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:warehouse_management")

    warehouses = Warehouse.objects.all()
    return render(request, "warehouse_management.html", {
        "form": form,
        "warehouses": warehouses,
    })

@login_required
def warehouse_delete(request, pk):
    Warehouse.objects.filter(pk=pk).delete()
    return redirect("warehouse:warehouse_management")


# Delivery Views


@login_required
def delivery_list(request):
    deliveries = Delivery.objects.select_related('farmer', 'amco', 'warehouse')

    # Batches summary per batch, type
    batches = []
    for batch_code, batch_label in Delivery.BATCH_CHOICES:
        for dtype, dtype_label in Delivery.DELIVERY_TYPE_CHOICES:
            batch_total = Delivery.objects.filter(batch=batch_code, delivery_type=dtype).aggregate(total=Sum('weight_kg'))['total'] or 0
            consigned = Consignment.objects.filter(batch=batch_code, delivery_type=dtype).aggregate(total=Sum('weight_kg'))['total'] or 0
            batches.append({
                'batch': batch_label,
                'delivery_type': dtype_label,
                'total_delivered': batch_total,
                'consigned': consigned,
                'remaining': batch_total - consigned,
            })

    # Farmer batch weights per batch, per type
    farmer_weights = {}
    for d in deliveries:
        key = f"{d.farmer.farmerId}-{d.batch}-{d.delivery_type}"
        if key not in farmer_weights:
            total_delivered = \
            Delivery.objects.filter(farmer=d.farmer.farmerId, batch=d.batch, delivery_type=d.delivery_type).aggregate(
                total=Sum('weight_kg'))['total'] or 0
            consigned = Consignment.objects.filter(batch=d.batch, delivery_type=d.delivery_type,
                                                   deliveries__farmer=d.farmer.farmerId).aggregate(total=Sum('weight_kg'))[
                            'total'] or 0
            farmer_weights[key] = {
                'delivered': total_delivered,
                'consigned': consigned or 0,
                'remaining': total_delivered - (consigned or 0)
            }

    paginator = Paginator(deliveries, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "delivery_list.html", {
        "page_obj": page_obj,
        "batches": batches,
        "farmer_weights": farmer_weights,
    })

@login_required
def delivery_create(request):
    form = DeliveryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:delivery_list")
    return render(request, "delivery_form.html", {"form": form})

# Warehouse Receipt Views
@login_required
def warehouse_receipt_list(request):
    receipts = WarehouseReceipt.objects.select_related('warehouse', 'amco')
    return render(request, "warehouse_receipt_list.html", {"receipts": receipts})

@login_required
def warehouse_receipt_create(request):
    form = WarehouseReceiptForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:warehouse_receipt_list")
    return render(request, "warehouse_receipt_form.html", {"form": form})

# Auction Bid Views
@login_required
def auction_bid_list(request):
    bids = AuctionBid.objects.select_related('buyer').all()
    return render(request, "auction_bid_list.html", {"bids": bids})

@login_required
def auction_bid_create(request):
    form = AuctionBidForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:auction_bid_list")
    return render(request, "auction_bid_form.html", {"form": form})

# Auction Purchase Views
@login_required
def auction_purchase_list(request):
    purchases = AuctionPurchase.objects.select_related('buyer', 'warehouse_receipt').all()
    return render(request, "auction_purchase_list.html", {"purchases": purchases})

@login_required
def auction_purchase_create(request):
    form = AuctionPurchaseForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:auction_purchase_list")
    return render(request, "auction_purchase_form.html", {"form": form})

# Payment Distribution Views
@login_required
def payment_distribution_list(request):
    payments = PaymentDistribution.objects.select_related('farmer').all()
    return render(request, "payment_distribution_list.html", {"payments": payments})

@login_required
def payment_distribution_create(request):
    form = PaymentDistributionForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:payment_distribution_list")
    return render(request, "payment_distribution_form.html", {"form": form})

# Traceability Views
@login_required
def traceability_list(request):
    traceabilities = Traceability.objects.all()
    return render(request, 'traceability_list.html', {
        'traceabilities': traceabilities})


@login_required
def traceability_create(request):
    form = TraceabilityForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("warehouse:traceability_list")
    return render(request, "traceability_form.html", {"form": form})



def traceability_detail(request, trace_id):
    trace = get_object_or_404(Traceability, trace_id=trace_id)
    return render(request, 'traceability_detail.html', {'trace': trace})


@login_required
def print_qr_code(request, trace_id):
    trace = get_object_or_404(Traceability, trace_id=trace_id)

    deliveries = Delivery.objects.filter(farmer=trace.farmer.farmerId).order_by('-date_delivered')

    batches = (
        deliveries.values('batch', 'delivery_type')
        .annotate(total_weight=Sum('weight_kg'))
        .order_by('batch')
    )

    return render(request, 'print_qr_code.html', {
        'trace': trace,
        'deliveries': deliveries,
        'batches': batches,
    })

@login_required
def traceability_update(request, trace_id):
    trace = get_object_or_404(Traceability, trace_id=trace_id)
    form = TraceabilityForm(request.POST or None, instance=trace)

    if form.is_valid():
        form.save()
        return redirect("warehouse:traceability_list")

    return render(request, "traceability_form.html", {"form": form, "edit_mode": True})


@login_required
def traceability_delete(request, trace_id):
    trace = get_object_or_404(Traceability, trace_id=trace_id)

    if request.method == "POST":
        trace.delete()
        return redirect("warehouse:traceability_list")

    return render(request, "confirm_delete.html", {"trace": trace})




@login_required
def consignment_list(request):
    consignments = Consignment.objects.all()
    paginator = Paginator(consignments, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'consignment_list.html', {'page_obj': page_obj})

# views.py

@login_required
def consignment_create(request):
    form = ConsignmentForm(request.POST or None)
    if form.is_valid():
        consignment = form.save(commit=False)
        # Calculate available weight for this batch, type, and deliveries
        batch_deliveries = Delivery.objects.filter(batch=consignment.batch, delivery_type=consignment.delivery_type)
        total_batch_weight = batch_deliveries.aggregate(total=Sum('weight_kg'))['total'] or 0
        used_in_consignments = Consignment.objects.filter(batch=consignment.batch, delivery_type=consignment.delivery_type).aggregate(total=Sum('weight_kg'))['total'] or 0
        remaining = total_batch_weight - used_in_consignments

        if consignment.weight_kg > remaining:
            form.add_error('weight_kg', f"Not enough weight remaining in Batch {consignment.batch} ({remaining}kg left)")
            return render(request, 'consignment_form.html', {'form': form})

        consignment.save()
        form.save_m2m()
        return redirect('warehouse:consignment_list')
    return render(request, 'consignment_form.html', {'form': form})


# warehouse/views.py (updated to calculate percentages dynamically in consignment_detail)

@login_required
def consignment_detail(request, pk):
    consignment = get_object_or_404(Consignment, pk=pk)
    semi_entries = consignment.semi_entries.all()
    drying_entries = consignment.drying_entries.all()
    dehusking_entries = consignment.dehusking_entries.all()
    pieces_entries = consignment.pieces_entries.all()
    dots_entries = consignment.dots_entries.all()
    grade_entries = consignment.grade_entries.all()
    packaging_entries = consignment.packaging_entries.all()
    sales_entries = consignment.sales_entries.all()

    report = None
    if consignment.status == 'closed':
        quantity_kg = consignment.initial_kg
        order_type = 'premium'  # Adjust
        cost_rates = { # Example
            'purchasing': 1000, 'semi': 500, 'dry': 300, 'pill': 200, 'grade': 150,
            'furmig': 100, 'boxNylon': 50, 'contingency': 50, 'admin': 50, 'other_value': 0
        }
        prices = {
            'w180': 5000, 'w240': 4500, 'w320': 4000, 'wb': 3000, 'lwp': 2500, 'lwp2': 2000, 'lwp3': 1500,
            'ws': 1000, 'sk1': 800, 'sk2': 700, 'swp': 600, 'dwt': 500, 'scotch': 400, 'west': 300, 'hp': 200,
            'browm': 100, 'mould': 50, 'husk_magnda': 20, 'pieces': 2000, 'dots': 1000, 'waste': 200
        }
        exchange_rate = 1.0
        grade_dist = consignment.get_grade_dist()
        report = calculate_rcn_premium(
            quantity_kg=quantity_kg,
            order_type=order_type,
            cost_rates=cost_rates,
            prices=prices,
            exchange_rate=exchange_rate,
            grade_dist=grade_dist,
            consignment_id=consignment.pk
        )
        cost_totals = calculate_cost_totals(report)

        # Additional summaries from VBA
        grade_sums = GradeEntry.objects.filter(consignment=consignment).aggregate(
            as_whole=Sum('wb') + Sum('ws') + Sum('sk1') + Sum('swp'),
            as_pieces=Sum('lwp') + Sum('lwp2') + Sum('lwp3') + Sum('swp') + Sum('dwt'),
            as_dots=Sum('sk2') + Sum('dwt') + Sum('mould'),
            as_husk=Sum('husk_magnda'),
        )
        total_grade_sum = (
            (grade_sums['as_whole'] or 0) +
            (grade_sums['as_pieces'] or 0) +
            (grade_sums['as_dots'] or 0) +
            (grade_sums['as_husk'] or 0)
        )
        as_whole_pct = ((grade_sums['as_whole'] or 0) / total_grade_sum * 100) if total_grade_sum > 0 else 0
        as_pieces_pct = ((grade_sums['as_pieces'] or 0) / total_grade_sum * 100) if total_grade_sum > 0 else 0
        as_dots_pct = ((grade_sums['as_dots'] or 0) / total_grade_sum * 100) if total_grade_sum > 0 else 0
        as_husk_pct = ((grade_sums['as_husk'] or 0) / total_grade_sum * 100) if total_grade_sum > 0 else 0

    return render(request, 'consignment_detail.html', {
        'consignment': consignment,
        'semi_entries': semi_entries,
        'drying_entries': drying_entries,
        'dehusking_entries': dehusking_entries,
        'pieces_entries': pieces_entries,
        'dots_entries': dots_entries,
        'grade_entries': grade_entries,
        'packaging_entries': packaging_entries,
        'sales_entries': sales_entries,
        'report': report,
        'cost_totals': cost_totals if report else None,
        'grade_sums': grade_sums if report else None,
        'as_whole_pct': round(as_whole_pct, 2) if report else None,
        'as_pieces_pct': round(as_pieces_pct, 2) if report else None,
        'as_dots_pct': round(as_dots_pct, 2) if report else None,
        'as_husk_pct': round(as_husk_pct, 2) if report else None,
    })

# New packaging_entry_create (repeat pattern for sales_entry_create)
@login_required
def packaging_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = PackagingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Packaging'})

@login_required
def sales_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = SalesEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Sales'})

@login_required
def consignment_close(request, pk):
    consignment = get_object_or_404(Consignment, pk=pk)
    if consignment.status == 'closed':
        return redirect('warehouse:consignment_detail', pk=pk)
    if request.method == 'POST':
        consignment.close()
        return redirect('warehouse:consignment_detail', pk=pk)
    return render(request, 'confirm_close.html', {'consignment': consignment})

@login_required
def semi_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = SemiProcessingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Semi Processing'})

@login_required
def drying_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = DryingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Drying'})

@login_required
def dehusking_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = DehuskingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Dehusking'})

@login_required
def pieces_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = PiecesSortingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Pieces Sorting'})

@login_required
def dots_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = DotsGradingEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Dots Grading'})

@login_required
def grade_entry_create(request, consignment_id):
    consignment = get_object_or_404(Consignment, pk=consignment_id)
    if consignment.status != 'open':
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    form = GradeEntryForm(request.POST or None)
    if form.is_valid():
        entry = form.save(commit=False)
        entry.consignment = consignment
        entry.save()
        return redirect('warehouse:consignment_detail', pk=consignment_id)
    return render(request, 'entry_form.html', {'form': form, 'consignment': consignment, 'stage': 'Grade Entry'})




@login_required
def consignment_delete(request, pk):
    consignment = get_object_or_404(Consignment, pk=pk)
    if request.method == "POST":
        consignment.delete()
        return redirect("warehouse:consignment_list")
    return render(request, "confirm_delete.html", {"object": consignment, "type": "Consignment"})