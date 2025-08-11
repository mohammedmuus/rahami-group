from django.urls import path
from . import views

app_name = "tasks"

urlpatterns = [
    path("", views.task_list, name="task_list"),
    path("create/", views.create_task, name="create_task"),
    path("create-event/", views.create_event, name="create_event"),
    path("<int:task_id>/", views.task_detail, name="task_detail"),
    path("<int:task_id>/update-status/", views.update_status, name="update_status"),
    path("<int:task_id>/approve/", views.approve_task, name="approve_task"),
    path("<int:task_id>/reject/", views.reject_task, name="reject_task"),
    path("kpi/", views.kpi_dashboard, name="kpi_dashboard"),
    path("kpi/export/", views.export_csv, name="kpi_export_csv"),
]