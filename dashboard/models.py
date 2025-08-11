
from django.db import models
from django.contrib.auth.models import Group
class Metric(models.Model):
    title = models.CharField(max_length=100)
    value = models.DecimalField(max_digits=10, decimal_places=2)
    icon = models.CharField(max_length=50, blank=True, null=True)
    module = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.module} - {self.title}"
class DashboardEvent(models.Model):
    category = models.CharField(max_length=100)
    label = models.CharField(max_length=200)
    value = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} | {self.label}"


class Notification(models.Model):
    message = models.CharField(max_length=255)
    user_group = models.ForeignKey(Group, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    def __str__(self):
        return self.message

class Task(models.Model):
    title = models.CharField(max_length=100)
    assigned_to = models.ForeignKey(Group, on_delete=models.CASCADE)
    due_date = models.DateField()
    completed = models.BooleanField(default=False)

    def __str__(self):
        return self.title