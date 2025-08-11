
from django.urls import path
from . import views


urlpatterns = [
    path('', views.home_redirect, name="landing"),
    path('auth/login/', views.login_view, name='login'),
    path('auth/forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('auth/reset-password/<str:token>/', views.reset_password_view, name='reset_password'),
    path("api/contact/", views.contact_email, name="contact_email"),

]
