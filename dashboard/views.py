
from django.shortcuts import render
from .models import Metric, DashboardEvent
from django.contrib.auth.decorators import login_required
from django.db.models import Sum

from tasks.models import Task, Event
from django.utils import timezone



@login_required
def dashboard_view(request):
    metrics = Metric.objects.all()
    events = Event.objects.order_by("-timestamp")[:10]
    tasks_support = Task.objects.filter(assigned_to_module="Support").order_by("-due_date")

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
        "metrics": metrics,
        "events": events,
        "tasks_support": tasks_support,
        "notifications": notifications,
    }
    return render(request, "index.html", context)

