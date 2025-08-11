from django.urls import path
from . import views


app_name = "warehouse"

urlpatterns = [
    path("", views.ware_house, name="ware_house"),
    path("deliveries/", views.delivery_list, name="delivery_list"),
    path("deliveries/create/", views.delivery_create, name="delivery_create"),

    path("receipts/", views.warehouse_receipt_list, name="warehouse_receipt_list"),
    path("receipts/create/", views.warehouse_receipt_create, name="warehouse_receipt_create"),

    path("bids/", views.auction_bid_list, name="auction_bid_list"),
    path("bids/create/", views.auction_bid_create, name="auction_bid_create"),

    path("purchases/", views.auction_purchase_list, name="auction_purchase_list"),
    path("purchases/create/", views.auction_purchase_create, name="auction_purchase_create"),

    path("payments/", views.payment_distribution_list, name="payment_distribution_list"),
    path("payments/create/", views.payment_distribution_create, name="payment_distribution_create"),

    path("traceability/", views.traceability_list, name="traceability_list"),
    path("traceability/create/", views.traceability_create, name="traceability_create"),

    path("amcos/", views.amco_management, name="amco_management"),
    path("amcos/delete/<int:pk>/", views.amco_delete, name="amco_delete"),

    path("warehouses/", views.warehouse_management, name="warehouse_management"),
    path("warehouses/delete/<int:pk>/", views.warehouse_delete, name="warehouse_delete"),
    path('traceability/<uuid:trace_id>/', views.traceability_detail, name='traceability_detail'),
    path('traceability/<uuid:trace_id>/print/', views.print_qr_code, name='print_qr_code'),
    path('traceability/<uuid:trace_id>/edit/', views.traceability_update, name='traceability_update'),
    path('traceability/<uuid:trace_id>/delete/', views.traceability_delete, name='traceability_delete'),

    path('consignments/', views.consignment_list, name='consignment_list'),
    path('consignments/create/', views.consignment_create, name='consignment_create'),
    path('consignments/<int:pk>/', views.consignment_detail, name='consignment_detail'),
    path('consignments/<int:pk>/close/', views.consignment_close, name='consignment_close'),
    path('consignments/<int:consignment_id>/semi/create/', views.semi_entry_create, name='semi_entry_create'),
    path('consignments/<int:consignment_id>/drying/create/', views.drying_entry_create, name='drying_entry_create'),
    path('consignments/<int:consignment_id>/dehusking/create/', views.dehusking_entry_create, name='dehusking_entry_create'),
    path('consignments/<int:consignment_id>/pieces/create/', views.pieces_entry_create, name='pieces_entry_create'),
    path('consignments/<int:consignment_id>/dots/create/', views.dots_entry_create, name='dots_entry_create'),
    path('consignments/<int:consignment_id>/grade/create/', views.grade_entry_create, name='grade_entry_create'),
    path('consignments/<int:consignment_id>/packaging/create/', views.packaging_entry_create, name='packaging_entry_create'),
    path('consignments/<int:consignment_id>/sales/create/', views.sales_entry_create, name='sales_entry_create'),
    path('consignments/<int:pk>/delete/', views.consignment_delete, name='consignment_delete'),

]


