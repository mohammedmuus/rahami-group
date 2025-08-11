from django.urls import path
from . import views
app_name = "farmers"
urlpatterns = [
    path('', views.farmer_list, name='farmer_list'),
    path('create/', views.farmer_create, name='farmer_create'),
    path('<int:pk>/edit/', views.farmer_edit, name='farmer_edit'),
    path('<int:pk>/delete/', views.farmer_delete, name='farmer_delete'),
]
