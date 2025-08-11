from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

MODULE_CHOICES = [
    ("sales", "Sales"),
    ("finance", "Finance"),
    ("warehouse", "Warehouse"),
    ("Support", "Support"),
]

STATUS_CHOICES = [
    ("assigned", "Assigned"),
    ("done", "Done"),
    ("closed", "Closed"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
]

TASK_TYPE_CHOICES = [
    ("task", "Task"),
    ("request", "Request"),
]

class Task(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    assigned_by = models.ForeignKey(User, related_name="tasks_created", on_delete=models.CASCADE)
    assigned_to_user = models.ForeignKey(User, related_name="tasks_assigned", on_delete=models.SET_NULL, null=True, blank=True)
    assigned_to_module = models.CharField(max_length=50, choices=MODULE_CHOICES)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="assigned")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    task_type = models.CharField(max_length=20, choices=TASK_TYPE_CHOICES, default="task")
    requires_approval = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    def is_due_tomorrow(self):
        return self.due_date == (timezone.now() + timezone.timedelta(days=1)).date()

    def is_overdue(self):
        return self.due_date < timezone.now().date() and self.status != "closed"

    def __str__(self):
        return self.title

class TaskReply(models.Model):
    task = models.ForeignKey(Task, related_name="replies", on_delete=models.CASCADE)
    message = models.TextField()
    attachment = models.FileField(upload_to="task_replies/", blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reply by {self.user} on {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class TaskResponse(models.Model):
    task = models.ForeignKey(Task, related_name="responses", on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    attachment = models.FileField(upload_to='task_responses/', null=True, blank=True)

    def __str__(self):
        return f"Response by {self.sender} on {self.timestamp.strftime('%d %b %Y, %H:%M')}"

class Event(models.Model):
    label = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    module = models.CharField(max_length=50, choices=MODULE_CHOICES)

    def __str__(self):
        return self.label