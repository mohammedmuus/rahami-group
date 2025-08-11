# reports/urls.py
from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("", views.report_dashboard, name="report_dashboard"),
    path("finance/", views.finance_report, name="finance_report"),
    path("finance/export/pdf/", views.export_finance_pdf, name="export_finance_pdf"),
    path("finance/export/excel/", views.export_finance_excel, name="export_finance_excel"),
    path("inventory/", views.inventory_report, name="inventory_report"),
    path("inventory/export/pdf/", views.export_inventory_pdf, name="export_inventory_pdf"),
    path("inventory/export/excel/", views.export_inventory_excel, name="export_inventory_excel"),
    path("sales/", views.sales_report, name="sales_report"),
    path("sales/export/pdf/", views.export_sales_pdf, name="export_sales_pdf"),
    path("sales/export/excel/", views.export_sales_excel, name="export_sales_excel"),
    path("processors/", views.processors_report, name="processors_report"),
    path("processors/export/pdf/", views.export_sales_pdf, name="export_processors_pdf"),
    path("processors/export/excel/", views.export_sales_excel, name="export_processors_excel"),
    path("processor_allocation/", views.allocation_report, name="allocation_report"),
    path("processor_allocation/export/pdf/", views.export_allocation_pdf, name="export_allocation_pdf"),
    path("processor_allocation/export/excel/", views.export_allocation_excel, name="export_allocation_excel"),
    path("farmers/", views.farmers_report, name="farmers_report"),
    path("farmers/export/pdf/", views.export_farmers_pdf, name="export_farmers_pdf"),
    path("farmers/export/excel/", views.export_farmers_excel, name="export_farmers_excel"),
    path("buyers/", views.buyers_report, name="buyers_report"),
    path("buyers/export/pdf/", views.export_buyers_pdf, name="export_buyers_pdf"),
    path("buyers/export/excel/", views.export_buyers_excel, name="export_buyers_excel"),
    path("finance/profit-loss/", views.profit_and_loss_report, name="profit_and_loss_report"),
    path("finance/profit-loss/pdf/", views.export_profit_loss_pdf, name="export_profit_loss_pdf"),
    path("finance/profit-loss/excel/", views.export_profit_loss_excel, name="export_profit_loss_excel"),
    path("finance/balance-sheet/", views.balance_sheet_report, name="balance_sheet_report"),
    path("finance/balance-sheet/pdf/", views.export_balance_sheet_pdf, name="export_balance_sheet_pdf"),
    path("finance/balance-sheet/excel/", views.export_balance_sheet_excel, name="export_balance_sheet_excel"),
    path("finance/financial-position/", views.financial_position_report, name="financial_position_report"),
    path("financial-position/export/excel/", views.export_financial_position_excel, name="export_financial_position_excel"),
    path("financial-position/export/pdf/", views.export_financial_position_pdf, name="export_financial_position_pdf"),
]