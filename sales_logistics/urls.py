from django.urls import path
from . import views

app_name = "sales_logistics"

urlpatterns = [
    path("", views.sales, name="sales"),
    # Order URLs
    path("orders/", views.order_list, name="order_list"),
    path("orders/create/", views.order_create, name="order_create"),
    path("orders/<int:pk>/edit/", views.order_edit, name="order_edit"),
    path("orders/<int:pk>/delete/", views.order_delete, name="order_delete"),



    # Shipment URLs
    path("shipments/", views.shipment_list, name="shipment_list"),
    path("shipments/create/", views.shipment_create, name="shipment_create"),
    path("shipments/<int:pk>/edit/", views.shipment_edit, name="shipment_edit"),
    path("shipments/<int:pk>/delete/", views.shipment_delete, name="shipment_delete"),
]