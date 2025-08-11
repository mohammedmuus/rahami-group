
# processors/urls.py
from django.urls import path
from . import views

app_name = "processors"

urlpatterns = [
    path("", views.processor_list, name="processor_list"),
    path("add/", views.processor_create, name="processor_create"),
    path("<int:pk>/edit/", views.processor_update, name="processor_update"),
    path("<int:pk>/delete/", views.processor_delete, name="processor_delete"),
    path("skills/", views.skill_management, name="skill_management"),
    path("skills/<int:pk>/delete/", views.skill_delete, name="skill_delete"),
]
