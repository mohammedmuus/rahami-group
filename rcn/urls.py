from django.urls import path
from . import views

app_name = 'rcn'

urlpatterns = [
    path('calculator/', views.rcn_calculator_view, name='calculator'),
    path('ajax_calculate/', views.rcn_calculator_ajax, name='rcn_calculator_ajax'),
    path('full-report/<int:order_id>/', views.rcn_full_report_v, name='rcn_full_report_v'),

]
