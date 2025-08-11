from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib import messages

from .models import Task, Event, TaskResponse, MODULE_CHOICES
from .forms import TaskForm, EventForm, TaskResponseForm

from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.conf import settings
from django.http import HttpResponse
from django.db.models import Count, Avg, F, ExpressionWrapper, DurationField
from datetime import timedelta, datetime, time
import csv


@login_required
def task_list(request):
    status_filter = request.GET.get("status")
    tasks = Task.objects.all()
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    tasks = tasks.order_by("-created_at")
    return render(request, "task_list.html", {"tasks": tasks})


MODULE_EMAILS = {
    "sales": ["clients@rahamiagri.co.tz", "sales@rahamiagri.co.tz"],
    "finance": ["moses.mshana@rahamiagri.co.tz", "accounts@rahamiagri.co.tz", "nafisa.ally@rahamiagri.co.tz"],
    "warehouse": ["nafisa.ally@rahamiagri.co.tz", "moses.mshana@rahamiagri.co.tz"],
    "Support": ["support@rahamiagri.co.tz", "ingrid.aringaniza@rahamiagri.co.tz", "ceo@rahamiagri.co.tz"],
}

@login_required
def create_task(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.assigned_by = request.user
            task.save()

            # Send email notification
            recipients = MODULE_EMAILS.get(task.assigned_to_module, [])
            if recipients:
                subject = f"📌 New Task Assigned: {task.title}"
                html_body = render_to_string("email/task_notification.html", {"task": task})
                email = EmailMessage(
                    subject=subject,
                    body=html_body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=recipients,
                )
                email.content_subtype = "html"
                email.send(fail_silently=False)

            return redirect("tasks:task_list")
    else:
        form = TaskForm()
    return render(request, "create_task.html", {"form": form})



@login_required
def update_status(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Task._meta.get_field("status").choices):
            task.status = new_status
            if task.status in ["done", "closed"] and not task.completed_at:
                task.completed_at = timezone.now()
            task.save()
    return redirect(request.META.get("HTTP_REFERER", "/"))

@login_required
def create_event(request):
    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = EventForm()
    return render(request, "create_event.html", {"form": form})

@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    responses = task.responses.select_related('sender').order_by("timestamp")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "approve" and task.requires_approval:
            task.status = "approved"
            task.save()
            messages.success(request, "✅ Task approved.")
            return redirect("tasks:task_list")

        elif action == "reject" and task.requires_approval:
            task.status = "rejected"
            task.save()
            messages.warning(request, "⚠ Task rejected.")
            return redirect("tasks:task_list")

        response_form = TaskResponseForm(request.POST, request.FILES)
        if response_form.is_valid():
            response = response_form.save(commit=False)
            response.task = task
            response.sender = request.user
            response.save()
            messages.success(request, "Response submitted successfully.")
            return redirect("tasks:task_detail", task_id=task.id)
    else:
        response_form = TaskResponseForm()

    return render(request, "task_detail.html", {
        "task": task,
        "responses": responses,
        "response_form": response_form
    })


# === views.py update approve/reject logic ===
@login_required
def approve_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if task.requires_approval and (request.user == task.assigned_by or request.user.is_superuser):
        task.status = "approved"
        task.save()
        messages.success(request, "✅ Task approved.")
    else:
        messages.error(request, "⛔ You are not authorized.")
    return redirect("tasks:task_list", task_id=task.id)

@login_required
def reject_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if task.requires_approval and (request.user == task.assigned_by or request.user.is_superuser):
        task.status = "rejected"
        task.save()
        messages.warning(request, "⚠ Task rejected.")
    else:
        messages.error(request, "⛔ You are not authorized.")
    return redirect("tasks:task_list", task_id=task.id)






@login_required
def kpi_dashboard(request):
    module = request.GET.get("module")
    start = request.GET.get("start")
    end = request.GET.get("end")
    export = request.GET.get("export")

    tasks = Task.objects.all()

    if module:
        tasks = tasks.filter(assigned_to_module=module)


    if start:
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d")
            start_datetime = datetime.combine(start_date, time.min)
            tasks = tasks.filter(created_at__gte=start_datetime)
        except ValueError:
            pass

    if end:
        try:
            end_date = datetime.strptime(end, "%Y-%m-%d")
            end_datetime = datetime.combine(end_date, time.max)
            tasks = tasks.filter(created_at__lte=end_datetime)
        except ValueError:
            pass

    if export == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="kpi_tasks.csv"'
        writer = csv.writer(response)
        writer.writerow(["Title", "Status", "Module", "Assigned To", "Due", "Completed"])
        for task in tasks:
            writer.writerow([
                task.title,
                task.status,
                task.get_assigned_to_module_display(),
                task.assigned_to_user.username if task.assigned_to_user else "",
                task.due_date,
                task.completed_at,
            ])
        return response

    # KPI Stats
    completed_tasks = tasks.filter(status="done").count()
    approved_tasks = tasks.filter(status="approved").count()
    rejected_tasks = tasks.filter(status="rejected").count()
    open_tasks = tasks.exclude(status__in=["done", "closed", "approved", "rejected"]).count()
    overdue_tasks = tasks.filter(due_date__lt=timezone.now().date()).exclude(status__in=["done", "closed"]).count()
    avg_turnaround = tasks.filter(completed_at__isnull=False).aggregate(
        avg_days=Avg(F("completed_at") - F("created_at"))
    )["avg_days"]
    avg_turnaround = round(avg_turnaround.days, 2) if avg_turnaround else 0

    # Chart data for last 7 days
    today = timezone.now().date()
    labels = []
    completed_data = []
    overdue_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        labels.append(day.strftime("%b %d"))
        completed_data.append(tasks.filter(status="done", completed_at__date=day).count())
        overdue_data.append(tasks.filter(due_date__lt=day, status__in=["assigned", "open"]).count())

    # Groupings
    by_module = tasks.values("assigned_to_module").annotate(total=Count("id"))
    by_user = tasks.values("assigned_to_user__username").annotate(total=Count("id"))

    context = {
        "data": {
            "total_tasks": tasks.count(),
            "completed_tasks": completed_tasks,
            "approved_tasks": approved_tasks,
            "rejected_tasks": rejected_tasks,
            "open_tasks": open_tasks,
            "overdue_tasks": overdue_tasks,
            "average_turnaround": avg_turnaround,
            "by_module": by_module,
            "by_user": by_user,
        },
        "chart": {
            "labels": labels,
            "data": completed_data,
            "overdue": overdue_data
        },
        "module_choices": MODULE_CHOICES,
        "filtered_tasks": tasks,  # if you want to render them in table
    }

    return render(request, "kpi_dashboard.html", context)

@login_required
def export_csv(request):
    tasks = Task.objects.all().order_by("-created_at")
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="tasks_export.csv"'

    writer = csv.writer(response)
    writer.writerow(["Title", "Assigned To", "Due Date", "Status", "Created At"])

    for task in tasks:
        writer.writerow([task.title, task.assigned_to_module, task.due_date, task.status, task.created_at])

    return response