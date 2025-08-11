# === user_profile/urls.py ===
from django.urls import path
from . import views

app_name = "user_profile"

urlpatterns = [
    path("user/", views.user_list, name="user_list"),
    path("user/create/", views.create_user, name="create_user"),
    path("user/<int:user_id>/edit/", views.edit_user, name="edit_user"),
    path("user/<int:user_id>/delete/", views.delete_user, name="delete_user"),
    path("change_password/", views.change_password, name="change_password"),
]
# path("password/", views.change_password_view, name="change_password"),