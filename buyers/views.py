from django.shortcuts import render, get_object_or_404, redirect
from .models import Buyer
from .forms import BuyerForm
from django.contrib.auth.decorators import login_required

@login_required
def buyer_list(request):
    buyers = Buyer.objects.all().order_by("companyName")
    return render(request, "buyer_list.html", {"buyers": buyers})
@login_required
def buyer_create(request):
    form = BuyerForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("buyers:buyer_list")
    return render(request, "buyer_form.html", {"form": form})
@login_required
def buyer_edit(request, pk):
    buyer = get_object_or_404(Buyer, pk=pk)
    form = BuyerForm(request.POST or None, instance=buyer)
    if form.is_valid():
        form.save()
        return redirect("buyers:buyer_list")
    return render(request, "buyer_form.html", {"form": form})
@login_required
def buyer_delete(request, pk):
    buyer = get_object_or_404(Buyer, pk=pk)
    if request.method == "POST":
        buyer.delete()
        return redirect("buyers:buyer_list")
    return render(request, "buyer_confirm_delete.html", {"buyer": buyer})