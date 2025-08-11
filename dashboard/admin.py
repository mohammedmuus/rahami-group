from django.contrib import admin
from .models import Metric, DashboardEvent, Notification, Task
@admin.register(Metric)
class MetricAdmin(admin.ModelAdmin):
    list_display = ('title', 'value', 'module')
    search_fields = ('title', 'module')

@admin.register(DashboardEvent)
class DashboardEventAdmin(admin.ModelAdmin):
    list_display = ('category', 'label', 'value', 'timestamp')
    list_filter = ('category',)
    search_fields = ('label',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('message', 'user_group', 'read', 'created_at')
    list_filter = ('read', 'user_group')
    search_fields = ('message',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assigned_to', 'due_date', 'completed')
    list_filter = ('completed', 'assigned_to')
    search_fields = ('title',)