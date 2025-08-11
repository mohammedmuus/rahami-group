# sales_logistics/views.py
from django.shortcuts import render, get_object_or_404, redirect
from .models import Order, Shipment
from .forms import OrderForm, ShipmentForm
from django.contrib.auth.decorators import login_required
from tasks.models import Task, Event
from django.utils import timezone

@login_required
def sales(request):
    recent_orders = Order.objects.select_related("buyer").order_by("-orderDate")[:5]
    recent_shipments = Shipment.objects.select_related("order", "order__buyer").order_by("-departureDate")[:5]

    events = Event.objects.order_by("-timestamp")[:10]
    tasks_support = Task.objects.filter(assigned_to_module="sales").order_by("-due_date")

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
    context = {
        "recent_orders": recent_orders,
        "recent_shipments": recent_shipments,
        "order_count": Order.objects.count(),
        "shipment_count": Shipment.objects.count(),
        "events": events,
        "tasks_support": tasks_support,
        "notifications": notifications,
    }
    return render(request, "sales_dashboard.html", context)

# ----- Order Views -----
@login_required
def order_list(request):
    orders = Order.objects.all().order_by('-orderDate')
    return render(request, "order_list.html", {"orders": orders})


@login_required
def order_create(request):
    form = OrderForm(request.POST or None)
    if form.is_valid():
        order = form.save()
        product_category = order.product.category.lower()

        if product_category == "rcn":
            return redirect("process_allocation:allocation_create")
        elif product_category in ["charcoal", "beans"]:
            return redirect("finance:invoice_create")
        else:
            return render(
                request,
                "order_form.html",
                {"form": form, "unsupported_product": True}
            )

    return render(request, "order_form.html", {"form": form})


@login_required
def order_edit(request, pk):
    order = get_object_or_404(Order, pk=pk)
    form = OrderForm(request.POST or None, instance=order)
    if form.is_valid():
        form.save()
        return redirect("sales_logistics:order_list")
    return render(request, "order_form.html", {"form": form})
@login_required
def order_delete(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        order.delete()
        return redirect("sales_logistics:order_list")
    return render(request, "order_confirm_delete.html", {"object": order})

# ----- Shipment Views -----
@login_required
def shipment_list(request):
    shipments = Shipment.objects.select_related('order__buyer').order_by('-departureDate')
    return render(request, "shipment_list.html", {"shipments": shipments})
@login_required
def shipment_create(request):
    form = ShipmentForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("sales_logistics:shipment_list")
    return render(request, "shipment_form.html", {"form": form})
@login_required
def shipment_edit(request, pk):
    shipment = get_object_or_404(Shipment, pk=pk)
    form = ShipmentForm(request.POST or None, instance=shipment)
    if form.is_valid():
        form.save()
        return redirect("sales_logistics:shipment_list")
    return render(request, "shipment_form.html", {"form": form})
@login_required
def shipment_delete(request, pk):
    shipment = get_object_or_404(Shipment, pk=pk)
    if request.method == "POST":
        shipment.delete()
        return redirect("sales_logistics:shipment_list")
    return render(request, "shipment_confirm_delete.html", {"object": shipment})
