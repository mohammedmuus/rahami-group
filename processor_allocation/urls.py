from django.urls import path
from . import views
from .views import calculate_rcn_ajax
from .views import recalculate_metrics_ajax
app_name = "process_allocation"

urlpatterns = [
    path("", views.allocation_list, name="allocation_list"),
    path("allocation/create/", views.allocation_create, name="allocation_create"),
    path("allocation/<int:pk>/edit/", views.allocation_edit, name="allocation_edit"),
    path("allocation/<int:pk>/delete/", views.allocation_delete, name="allocation_delete"),

    path("allocation/<int:pk>/", views.allocation_detail, name="allocation_detail"),
    path('ajax/calculate-rcn/', calculate_rcn_ajax, name='calculate_rcn_ajax'),
    path("ajax/recalculate-metrics/", views.recalculate_metrics_ajax, name="recalculate_metrics_ajax"),

    path("supervisor/", views.supervisor_create, name="supervisor_create"),
    path("supervisor/<int:pk>/delete/", views.supervisor_delete, name="supervisor_delete"),
    path('ajax/recalculate-metrics/', views.recalculate_metrics, name='recalculate_metrics'),
    path("ajax/get-sales-quantity/", views.get_sales_quantity, name="get_sales_quantity"),
]