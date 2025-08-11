from django.urls import path
from . import views

app_name = 'frm'

urlpatterns = [
    path('calculator/', views.frm_calculator_view, name='frm_calculator'),
    path('calculator/export-pdf/', views.frm_export_pdf_view, name='frm_export_pdf'),
]