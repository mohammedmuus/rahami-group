from django.urls import path
from . import views

app_name = "finance"

urlpatterns = [
    path('', views.finance_dashboard, name='finance_dashboard'),

    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/add/', views.expense_create, name='expense_create'),
    path('expenses/categories/', views.expense_categories, name='expense_categories'),
    path("expenses/categories/delete/<int:pk>/", views.expense_category_delete, name="expense_category_delete"),

    path('expenses/delete/<int:pk>/', views.expense_delete, name='expense_delete'),

    path('expense/<int:pk>/edit/', views.expense_update, name='expense_update'),

    # INCOME
    path('income/', views.income_list, name='income_list'),
    path('income/add/', views.income_create, name='income_create'),
    path('income/<int:pk>/edit/', views.income_update, name='income_update'),
    path('income/<int:pk>/delete/', views.income_delete, name='income_delete'),
    path('income/categories/', views.income_categories, name='income_categories'),
    path('income/categories/delete/<int:pk>/', views.income_category_delete, name='income_category_delete'),

    # ASSET
    path('assets/', views.asset_list, name='asset_list'),
    path('assets/add/', views.asset_create, name='asset_create'),
    path('assets/<int:pk>/edit/', views.asset_update, name='asset_update'),
    path('assets/<int:pk>/delete/', views.asset_delete, name='asset_delete'),
    path('assets/categories/', views.asset_categories, name='asset_categories'),
    path('assets/categories/delete/<int:pk>/', views.asset_category_delete, name='asset_category_delete'),

    # LIABILITY
    path('liabilities/', views.liability_list, name='liability_list'),
    path('liabilities/add/', views.liability_create, name='liability_create'),
    path('liabilities/<int:pk>/edit/', views.liability_update, name='liability_update'),
    path('liabilities/<int:pk>/delete/', views.liability_delete, name='liability_delete'),
    path('liabilities/categories/', views.liability_categories, name='liability_categories'),
    path('liabilities/categories/delete/<int:pk>/', views.liability_category_delete, name='liability_category_delete'),

    # Invoice Generator Routes
    path('invoice-generator/', views.invoice_generator_view, name='invoice_generator'),
    path('invoice-generator-ajax/', views.invoice_generator_ajax, name='invoice_generator_ajax'),

    # Other Invoice Generator Routes
    path('other-invoice-generator/', views.other_invoice_generator_view, name='other_invoice_generator'),

    # Invoice Selection Route
    path('invoice-selection/', views.invoice_selection_view, name='invoice_selection'),

    # Invoice Details Route (for popup)
    path('invoice-details/<int:invoice_id>/', views.invoice_details_view, name='invoice_details'),

    # Full Report Route (placeholder for future expansion)
    path('invoice-full-report/<int:order_id>/', views.invoice_generator_view, name='invoice_full_report'),

    path("get_allocation/<int:pk>/", views.get_allocation, name="get_allocation"),
    path('invoice-save-ajax/', views.invoice_save_ajax, name='invoice_save_ajax'),
    path('invoice-delete-ajax/', views.invoice_delete_ajax, name='invoice_delete_ajax'),
    path('full-report/<int:invoice_id>/', views.finance_full_report_view, name='finance_full_report'),
    path('other-invoice-generator-ajax/', views.other_invoice_generator_ajax, name='other_invoice_generator_ajax'),
    path('get_order/<int:order_id>/', views.get_order, name='get_order'),
    path('other-invoice-save-ajax/', views.other_invoice_save_ajax, name='other_invoice_save_ajax'),
    path('other-report/<int:invoice_id>/', views.fin_full_report_view, name='fin_full_report'),
    path('other-invoice-delete-ajax/', views.other_invoice_delete_ajax, name='other_invoice_delete_ajax'),
]

