# farmers_traceability/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Farmer
from .forms import FarmerForm
from django.conf import settings

@login_required
def farmer_list(request):
    farmers = Farmer.objects.all().order_by('-registrationDate')
    return render(request, 'farmer_list.html', {'farmers': farmers})



@login_required
def farmer_create(request):
    form = FarmerForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('farmers:farmer_list')
    return render(request, 'farmer_form.html', {'form': form, 'here_api_key': settings.HERE_API_KEY})

@login_required
def farmer_edit(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)
    form = FarmerForm(request.POST or None, instance=farmer)
    if form.is_valid():
        form.save()
        return redirect('farmers:farmer_list')
    return render(request, 'farmer_form.html', {'form': form, 'here_api_key': settings.HERE_API_KEY})

@login_required
def farmer_delete(request, pk):
    farmer = get_object_or_404(Farmer, pk=pk)
    if request.method == 'POST':
        farmer.delete()
        return redirect('farmers:farmer_list')
    return render(request, 'farmer_confirm_delete.html', {'object': farmer})