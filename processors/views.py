# processors/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Processor, Skill, Facility
from .forms import ProcessorForm, SkillForm

from django.template import TemplateDoesNotExist


@login_required
def processor_list(request):
    processors = Processor.objects.all().order_by("-join_date")
    return render(request, "processor_list.html", {"processors": processors})



@login_required
def processor_create(request):
    form = ProcessorForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("processors:processor_list")
    return render(request, "processor_form.html", {"form": form})

@login_required
def processor_update(request, pk):
    processor = get_object_or_404(Processor, pk=pk)
    form = ProcessorForm(request.POST or None, instance=processor)
    if form.is_valid():
        form.save()
        return redirect("processors:processor_list")
    return render(request, "processor_form.html", {"form": form})

@login_required
def processor_delete(request, pk):
    processor = get_object_or_404(Processor, pk=pk)
    if request.method == "POST":
        processor.delete()
        return redirect("processors:processor_list")
    return render(request, "confirm_delete.html", {"object": processor})


@login_required
def skill_management(request):
    skills = Skill.objects.all().order_by("name")
    form = SkillForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("processors:skill_management")
    return render(request, "skills_management.html", {"form": form, "skills": skills})

@login_required
def skill_delete(request, pk):
    skill = get_object_or_404(Skill, pk=pk)
    if request.method == "POST":
        skill.delete()
    return redirect("processors:skills_management")
