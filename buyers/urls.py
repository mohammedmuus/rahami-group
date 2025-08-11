from django.urls import path
from . import views

app_name = "buyers"

urlpatterns = [
    path("", views.buyer_list, name="buyer_list"),
    path("create/", views.buyer_create, name="buyer_create"),
    path("edit/<int:pk>/", views.buyer_edit, name="buyer_edit"),
    path("delete/<int:pk>/", views.buyer_delete, name="buyer_delete"),
]