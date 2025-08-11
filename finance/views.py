# finance/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import (
    Income, IncomeCategory, Asset, AssetCategory,
    Liability, LiabilityCategory, Expense, ExpenseCategory,
)
from .forms import (
    IncomeForm, IncomeCategoryForm, AssetForm, AssetCategoryForm,
    LiabilityForm, LiabilityCategoryForm, ExpenseCategoryForm, ExpenseForm
)
from finance.utils import calculate_rcn_premium, calculate_cost_totals, calculate_rcn_semi
from tasks.models import Task, Event
from django.utils import timezone
from django.views.decorators.http import require_POST

from django.http import JsonResponse
from processor_allocation.models import Allocation

def get_allocation(request, pk):
    """Return allocation details in JSON for auto-fill."""
    try:
        allocation = Allocation.objects.get(pk=pk)
        return JsonResponse({
            "success": True,
            "id": allocation.id,
            "customer_name": allocation.order.buyer.companyName if allocation.order and allocation.order.buyer else "",
            "weightReturned": float(allocation.weightReturned or 0),
        })
    except Allocation.DoesNotExist:
        return JsonResponse({"success": False, "error": "Allocation not found"}, status=404)


@login_required
def finance_dashboard(request):
    # Fetch recent records for the dashboard

    expenses = Expense.objects.all().order_by("-date")[:10]
    incomes = Income.objects.all().order_by("-date")[:10]
    assets = Asset.objects.all().order_by("-purchase_date")[:10]
    liabilities = Liability.objects.all().order_by("-due_date")[:10]

    events = Event.objects.order_by("-timestamp")[:10]
    tasks_support = Task.objects.filter(assigned_to_module="finance").order_by("-due_date")

    # === Notifications Logic ===
    today = timezone.now().date()
    notifications = []

    for task in tasks_support:
        if task.status != "closed":
            if hasattr(task, "is_due_tomorrow") and task.is_due_tomorrow():
                notifications.append({
                    "message": f"⏳ Task \"{task.title}\" is due tomorrow.",
                    "type": "warning",
                    "created_at": task.created_at
                })
            elif hasattr(task, "is_overdue") and task.is_overdue():
                notifications.append({
                    "message": f"⚠ Task \"{task.title}\" deadline passed. Kindly consult your supervisor.",
                    "type": "danger",
                    "created_at": task.created_at
                })

    return render(request, "finance.html", {

        "expenses": expenses,
        "incomes": incomes,
        "assets": assets,
        "liabilities": liabilities,
        "events": events,
        "tasks_support": tasks_support,
        "notifications": notifications,
    })



# ──────────────── INCOME CRUD ────────────────
@login_required
def income_list(request):
    incomes = Income.objects.all().order_by("-date")
    return render(request, "income_list.html", {"incomes": incomes})

@login_required
def income_create(request):
    form = IncomeForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:income_list")
    return render(request, "income_form.html", {"form": form})

@login_required
def income_update(request, pk):
    income = get_object_or_404(Income, pk=pk)
    form = IncomeForm(request.POST or None, instance=income)
    if form.is_valid():
        form.save()
        return redirect("finance:income_list")
    return render(request, "income_form.html", {"form": form})

@login_required
def income_delete(request, pk):
    income = get_object_or_404(Income, pk=pk)
    if request.method == "POST":
        income.delete()
        return redirect("finance:income_list")
    return redirect("finance:income_list")

@login_required
def income_categories(request):
    categories = IncomeCategory.objects.all()
    form = IncomeCategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:income_categories")
    return render(request, "income_categories.html", {"form": form, "categories": categories})

@login_required
def income_category_delete(request, pk):
    category = get_object_or_404(IncomeCategory, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("finance:income_categories")

# ──────────────── ASSET CRUD ────────────────
@login_required
def asset_list(request):
    assets = Asset.objects.all().order_by("-purchase_date")
    return render(request, "asset_list.html", {"assets": assets})

@login_required
def asset_create(request):
    form = AssetForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:asset_list")
    return render(request, "asset_form.html", {"form": form})

@login_required
def asset_update(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    form = AssetForm(request.POST or None, instance=asset)
    if form.is_valid():
        form.save()
        return redirect("finance:asset_list")
    return render(request, "asset_form.html", {"form": form})

@login_required
def asset_delete(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    if request.method == "POST":
        asset.delete()
        return redirect("finance:asset_list")
    return redirect("finance:asset_list")

@login_required
def asset_categories(request):
    categories = AssetCategory.objects.all()
    form = AssetCategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:asset_categories")
    return render(request, "asset_categories.html", {"form": form, "categories": categories})

@login_required
def asset_category_delete(request, pk):
    category = get_object_or_404(AssetCategory, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("finance:asset_categories")

# ──────────────── LIABILITY CRUD ────────────────
@login_required
def liability_list(request):
    liabilities = Liability.objects.all().order_by("-due_date")
    return render(request, "liability_list.html", {"liabilities": liabilities})

@login_required
def liability_create(request):
    form = LiabilityForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:liability_list")
    return render(request, "liability_form.html", {"form": form})

@login_required
def liability_update(request, pk):
    liability = get_object_or_404(Liability, pk=pk)
    form = LiabilityForm(request.POST or None, instance=liability)
    if form.is_valid():
        form.save()
        return redirect("finance:liability_list")
    return render(request, "liability_form.html", {"form": form})

@login_required
def liability_delete(request, pk):
    liability = get_object_or_404(Liability, pk=pk)
    if request.method == "POST":
        liability.delete()
        return redirect("finance:liability_list")
    return redirect("finance:liability_list")

@login_required
def liability_categories(request):
    categories = LiabilityCategory.objects.all()
    form = LiabilityCategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:liability_categories")
    return render(request, "liability_categories.html", {"form": form, "categories": categories})

@login_required
def liability_category_delete(request, pk):
    category = get_object_or_404(LiabilityCategory, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("finance:liability_categories")


# ──────────────── EXPENSE CRUD ────────────────

@login_required
def expense_list(request):
    expenses = Expense.objects.all().order_by("-date")
    return render(request, "expense_list.html", {"expenses": expenses})

@login_required
def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:expense_list")
    return render(request, "expense_form.html", {"form": form})

@login_required
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(request.POST or None, instance=expense)
    if form.is_valid():
        form.save()
        return redirect("finance:expense_list")
    return render(request, "expense_form.html", {"form": form})

@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == "POST":
        expense.delete()
        return redirect("finance:expense_list")
    return redirect("finance:expense_list")

# ──────────────── EXPENSE CATEGORY CRUD ────────────────

@login_required
def expense_categories(request):
    categories = ExpenseCategory.objects.all()
    form = ExpenseCategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("finance:expense_categories")
    return render(request, "expense_categories.html", {"form": form, "categories": categories})

@login_required
def expense_category_delete(request, pk):
    category = get_object_or_404(ExpenseCategory, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("finance:expense_categories")









## INVOICES

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.template.loader import get_template, render_to_string
from xhtml2pdf import pisa
from .forms import InvoiceOrderForm
from .models import Invoice, InvoiceDetail, Order, Allocation, Buyer
import io
from datetime import datetime
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import json

from django.template import engines
from django.urls import reverse
from django.db import transaction

import logging

logger = logging.getLogger(__name__)

def invoice_generator_view(request):
    form = InvoiceOrderForm()
    report = None

    if request.method == 'POST':
        form = InvoiceOrderForm(request.POST)
        if form.is_valid():
            allocation = form.cleaned_data['allocation']
            order = allocation.order
            buyer = order.buyer
            quantity_kg = allocation.weightReturned or 0
            product_type = order.product_type

            # Check if an Invoice already exists for this allocation
            invoice, created = Invoice.objects.get_or_create(
                allocation=allocation,
                defaults={
                    'invoice_type': 'cashew',
                    'buyer': buyer,
                    'customer_name': buyer.companyName,
                    'quantity_kg': quantity_kg,
                    'product_type': product_type
                }
            )
            if not created:
                # Update existing invoice if it exists
                invoice.buyer = buyer
                invoice.customer_name = buyer.companyName
                invoice.quantity_kg = quantity_kg
                invoice.product_type = product_type
                invoice.save()

            # Retrieve dynamic cost rates, prices, and grades
            cost_other_type = request.POST.get('cost_other_type', 'CIF')
            cost_other_value = float(request.POST.get('cost_other_value', 0) or 0)
            cost_rates = {
                'purchasing': float(request.POST.get('cost_purchasing', 2800)),
                'semi': float(request.POST.get('cost_semi', 700)),
                'dry': float(request.POST.get('cost_dry', 400)),
                'pill': float(request.POST.get('cost_pill', 800)),
                'grade': float(request.POST.get('cost_grade', 160)),
                'furmig': float(request.POST.get('cost_fumigation', 250)),
                'boxNylon': float(request.POST.get('cost_boxNylon', 260)),
                'contingency': float(request.POST.get('cost_contingency', 200)),
                'admin': float(request.POST.get('cost_admin', 400)),
                'other_type': cost_other_type,
                'other_value': cost_other_value
            }
            prices = {
                'initialWaste': float(request.POST.get('price_initialWaste', 100)),
                'moisture': float(request.POST.get('price_moisture', 50)),
                'husks': float(request.POST.get('price_husks', 50)),
                'pieces': float(request.POST.get('price_pieces', 4)),
                'dots': float(request.POST.get('price_dots', 2.5)),
                'w180': float(request.POST.get('price_w180', 7.5)),
                'w240': float(request.POST.get('price_w240', 7.5)),
                'w320': float(request.POST.get('price_w320', 7.5)),
                'wb': float(request.POST.get('price_wb', 0)),
                'lwp': float(request.POST.get('price_lwp', 0)),
                'lwp2': float(request.POST.get('price_lwp2', 0)),
                'lwp3': float(request.POST.get('price_lwp3', 0))
            }
            grade_dist = {
                'w180': float(request.POST.get('grade_w180', 24.41)),
                'w240': float(request.POST.get('grade_w240', 37.01)),
                'w320': float(request.POST.get('grade_w320', 35.81)),
                'wb': float(request.POST.get('grade_wb', 0.58)),
                'lwp': float(request.POST.get('grade_lwp', 1.21)),
                'lwp2': float(request.POST.get('grade_lwp2', 0.78)),
                'lwp3': float(request.POST.get('grade_lwp3', 0.20))
            }
            exchange_rate = float(request.POST.get('exchange_rate', 2300))

            # Validate grade distribution
            total_percentage = sum(grade_dist.values())
            if abs(total_percentage - 100) > 0.01:
                form.add_error(None, f"Grade percentages must sum to 100%. Current total: {total_percentage:.2f}%")
                return render(request, 'invoice_generator.html', {
                    'form': form,
                    'report': report,
                    'past_invoices': InvoiceDetail.objects.all().order_by('-created_at')[:5],
                })

            # Calculate financial metrics
            result = calculate_rcn_premium(quantity_kg, product_type, cost_rates, prices, exchange_rate, grade_dist)

            report = {
                'rcn_required': result['rcnRequired'],
                'processed_kg': result['stages']['premium'],
                'cost': result.get('cost', 0),
                'revenue': result.get('totalRevenue', 0),
                'margin': result.get('profitMargin', 0),
                'net_profit': result.get('profit', 0),
                'breakdown': result.get('breakdown', {}),
                'waste_breakdown': result.get('byProducts', {}),
                'grading': grade_dist,
                'order': order,
                'other_cost_type': cost_other_type,
                'other_cost_value': cost_other_value,
                'generated_at': datetime.now().strftime("%d %B %Y, %I:%M %p"),
                'processing_summary': result.get('processing_summary', []),
                'order_date': timezone.now().strftime('%Y-%m-d'),
                'yield_percentage': (result['stages']['premium'] / quantity_kg * 100) if quantity_kg > 0 else 0,
            }

            # Update invoice with detailed financials
            invoice.total_cost = report['cost']
            invoice.total_revenue = report['revenue']
            invoice.net_profit = report['net_profit']
            invoice.margin = report['margin']
            invoice.processing_summary = report['processing_summary']
            invoice.save()

            if 'download' in request.POST:
                template = get_template('finance/pdf_report.html')
                html = template.render({'report': report, 'invoice': invoice})
                response = HttpResponse(content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="Invoice_{invoice.invoice_number}.pdf"'
                pisa.CreatePDF(io.StringIO(html), dest=response)
                return response
            elif 'save' in request.POST:
                # Update prices, grades, and costs with form data
                updated_prices = prices.copy()
                for grade in ['w180', 'w240', 'w320', 'wb', 'lwp', 'lwp2', 'lwp3', 'initialWaste', 'moisture', 'husks',
                              'pieces', 'dots']:
                    form_price = request.POST.get(f'price_{grade}')
                    updated_prices[grade] = float(form_price) if form_price else float(prices.get(grade, 0))
                updated_grades = {grade: float(request.POST.get(f'grade_{grade}')) for grade in grade_dist.keys() if
                                  request.POST.get(f'grade_{grade}')}
                updated_costs = {key.replace('cost_', ''): float(request.POST.get(f'cost_{key}')) for key in
                                 ['purchasing', 'semi', 'dry', 'pill', 'grade', 'fumigation', 'boxNylon', 'contingency',
                                  'admin', 'other_value'] if request.POST.get(f'cost_{key}')}
                invoice_detail = InvoiceDetail.objects.create(
                    invoice_type='cashew',
                    allocation=allocation,
                    order=order,
                    buyer=buyer,
                    customer_name=buyer.companyName,
                    quantity_kg=quantity_kg,
                    product_type=product_type,
                    total_cost=sum(cost * (
                        quantity_kg if key in ['fumigation', 'boxNylon', 'contingency', 'admin', 'other_value'] else
                        result['stages'].get(key, quantity_kg)) for key, cost in
                                   updated_costs.items()) if updated_costs else invoice.total_cost,
                    total_revenue=report['revenue'],
                    net_profit=report['net_profit'],
                    margin=report['margin'],
                    processing_summary=report['processing_summary'],
                    grade_percentages={**grade_dist, **updated_grades},
                    grade_quantities=result.get('grade_quantities', {}),
                    other_cost_type=cost_other_type,
                    other_cost_value=cost_other_value,
                    generated_at=timezone.now(),
                    form_data=request.POST.dict(),
                    waste_breakdown=result.get('waste_breakdown', {}),
                    prices=updated_prices
                )



                return JsonResponse({'message': 'Invoice saved successfully', 'redirect_url': reverse('finance:invoice_generator')})
            elif 'invoice' in request.POST:
                return redirect(reverse('finance:invoice_selection'))

    past_invoices = InvoiceDetail.objects.all().order_by('-created_at')[:5]
    return render(request, 'invoice_generator.html', {
        'form': form,
        'report': report,
        'past_invoices': past_invoices,
    })


import logging

logger = logging.getLogger(__name__)


@csrf_exempt
def invoice_generator_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            data = request.POST
            allocation_id = data.get("allocation_id")
            allocation = Allocation.objects.filter(id=allocation_id).first()
            if not allocation or not allocation.weightReturned:
                return JsonResponse({"success": False, "error": "Invalid or no allocation selected"})

            quantity_kg = allocation.weightReturned
            order = allocation.order
            product_type = order.product_type if order else "cashew"
            buyer = order.buyer if order and order.buyer else None

            # Extract prices and grades
            prices = {
                'initialWaste': float(data.get('price_initialWaste', 100)),
                'moisture': float(data.get('price_moisture', 50)),
                'husks': float(data.get('price_husks', 50)),
                'pieces': float(data.get('price_pieces', 4)),
                'dots': float(data.get('price_dots', 2.5)),
                'w180': float(data.get('price_w180', 7.5)),
                'w240': float(data.get('price_w240', 7.5)),
                'w320': float(data.get('price_w320', 7.5)),
                'wb': float(data.get('price_wb', 0)),
                'lwp': float(data.get('price_lwp', 0)),
                'lwp2': float(data.get('price_lwp2', 0)),
                'lwp3': float(data.get('price_lwp3', 0))
            }

            grade_dist = {
                'w180': float(data.get("grade_w180", 24.41)),
                'w240': float(data.get("grade_w240", 37.01)),
                'w320': float(data.get("grade_w320", 35.81)),
                'wb': float(data.get("grade_wb", 0.58)),
                'lwp': float(data.get("grade_lwp", 1.21)),
                'lwp2': float(data.get("grade_lwp2", 0.78)),
                'lwp3': float(data.get("grade_lwp3", 0.20))
            }

            total_percentage = sum(grade_dist.values())
            if abs(total_percentage - 100) > 0.01:
                return JsonResponse({
                    "success": False,
                    "error": f"Grade percentages must sum to 100%. Current total: {total_percentage:.2f}%"
                })

            cost_other_type = data.get("cost_other_type", "CIF")
            cost_other_value = float(data.get("cost_other_value", 0) or 0)
            cost_rates = {
                'purchasing': float(data.get("cost_purchasing", 2800)),
                'semi': float(data.get("cost_semi", 700)),
                'dry': float(data.get("cost_dry", 400)),
                'pill': float(data.get("cost_pill", 800)),
                'grade': float(data.get("cost_grade", 160)),
                'furmig': float(data.get("cost_fumigation", 250)),
                'boxNylon': float(data.get("cost_boxNylon", 260)),
                'contingency': float(data.get("cost_contingency", 200)),
                'admin': float(data.get("cost_admin", 400)),
                'other_type': cost_other_type,
                'other_value': cost_other_value,
            }
            exchange_rate = float(data.get("exchange_rate", 2300))

            # Calculate report
            report = calculate_rcn_premium(quantity_kg, product_type, cost_rates, prices, exchange_rate, grade_dist)
            logger.debug(f"byProducts from calculate_rcn_premium: {report.get('byProducts', {})}")

            # Calculate grade quantities
            kernel_weight = report.get('stages', {}).get('premium', quantity_kg)
            grade_quantities = {
                grade: (kernel_weight * (percent / 100)) for grade, percent in grade_dist.items()
            }

            # Calculate revenue
            total_revenue = 0
            for grade, qty in grade_quantities.items():
                usd_price = prices.get(grade, 0)
                if grade in ['wb', 'lwp']:
                    usd_price = prices.get('pieces', 4.0)
                elif grade in ['lwp2', 'lwp3']:
                    usd_price = prices.get('dots', 2.5)
                total_revenue += qty * usd_price * exchange_rate

            total_cost = report.get('cost', 0) + (report.get('weight_final', 0) * cost_other_value)
            net_profit = total_revenue - total_cost
            margin = (net_profit / total_cost * 100) if total_cost > 0 else 0

            # Prepare applied_kg
            applied_kg = {
                'purchasing': report.get('weight_raw', quantity_kg),
                'semi': report.get('weight_raw', quantity_kg),
                'dry': report.get('weight_semi', 0),
                'pill': report.get('weight_dry', 0),
                'grade': report.get('weight_pill', 0),
                'furmig': report.get('weight_final', 0),
                'boxNylon': report.get('weight_final', 0),
                'contingency': report.get('weight_final', 0),
                'admin': report.get('weight_final', 0),
                'other_cost': report.get('weight_final', 0),
            }

            # Calculate cost totals
            cost_totals = {
                key: applied_kg[key] * cost_rates[key]
                for key in ['purchasing', 'semi', 'dry', 'pill', 'grade', 'furmig', 'boxNylon', 'contingency', 'admin']
            }
            cost_totals['other_cost'] = applied_kg['other_cost'] * cost_other_value
            cost_total_sum = sum(cost_totals.values())

            # Prepare waste_breakdown with fallback values
            by_products = report.get('byProducts', {})
            waste_breakdown = {
                'initialWaste': {
                    'weight_kg': by_products.get('initialWaste', quantity_kg * 0.1),  # Fallback: 10% of input
                    'value_tzs': by_products.get('initialWaste', quantity_kg * 0.1) * prices[
                        'initialWaste'] * exchange_rate
                },
                'moisture': {
                    'weight_kg': by_products.get('moisture', quantity_kg * 0.05),  # Fallback: 5% of input
                    'value_tzs': by_products.get('moisture', quantity_kg * 0.05) * prices['moisture'] * exchange_rate
                },
                'husks': {
                    'weight_kg': by_products.get('husks', quantity_kg * 0.2),  # Fallback: 20% of input
                    'value_tzs': by_products.get('husks', quantity_kg * 0.2) * prices['husks'] * exchange_rate
                },
                'pieces': {
                    'weight_kg': by_products.get('pieces', quantity_kg * 0.03),  # Fallback: 3% of input
                    'value_tzs': by_products.get('pieces', quantity_kg * 0.03) * prices['pieces'] * exchange_rate
                },
                'dots': {
                    'weight_kg': by_products.get('dots', quantity_kg * 0.02),  # Fallback: 2% of input
                    'value_tzs': by_products.get('dots', quantity_kg * 0.02) * prices['dots'] * exchange_rate
                },
            }
            logger.debug(f"Prepared waste_breakdown: {waste_breakdown}")

            # Prepare report for template rendering
            report_template = {
                'revenue': total_revenue,
                'net_profit': net_profit,
                'margin': margin,
                'grade_percentages': grade_dist,
                'grade_quantities': grade_quantities,
                'grade_percentage_total': total_percentage,
                'generated_at': datetime.now().strftime("%d %B %Y, %I:%M %p"),
                'rcn_required': report.get('rcnRequired', 0),
                'processing_summary': report.get('processing_summary', []),
                'order': {
                    'buyer': {'companyName': buyer.companyName if buyer else ''},
                },
                'allocation': {
                    'weightReturned': allocation.weightReturned,
                    'order': {'buyer': {'companyName': buyer.companyName if buyer else ''}}
                },
                'order_costs': {
                    'purchasing': cost_rates['purchasing'],
                    'semi': cost_rates['semi'],
                    'dry': cost_rates['dry'],
                    'pill': cost_rates['pill'],
                    'grade': cost_rates['grade'],
                    'furmig': cost_rates['furmig'],
                    'boxNylon': cost_rates['boxNylon'],
                    'contingency': cost_rates['contingency'],
                    'admin': cost_rates['admin'],
                    'other_cost': cost_other_value,
                },
                'other_cost_type': cost_other_type,
                'exchange_rate': exchange_rate,
                'prices': prices,
                'applied_kg': applied_kg,
                'cost_rows': [
                    (key, label, applied_kg.get(key, 0), cost_totals.get(key, 0))
                    for key, label in [
                        ('purchasing', 'Purchasing'),
                        ('semi', 'Semi Processing'),
                        ('dry', 'Drying'),
                        ('pill', 'Pilling'),
                        ('grade', 'Grading'),
                        ('furmig', 'Fumigation'),
                        ('boxNylon', 'Box & Nylon'),
                        ('contingency', 'Contingency'),
                        ('admin', 'Administration'),
                        ('other_cost', f'Other Cost: {cost_other_type}')
                    ]
                ],
                'cost_totals': cost_totals,
                'cost_total_sum': cost_total_sum,
                'processed_kg': kernel_weight,
                'waste_breakdown': waste_breakdown,
            }

            # Prepare report for JSON response
            report_json = {
                'revenue': total_revenue,
                'net_profit': net_profit,
                'margin': margin,
                'grade_percentages': grade_dist,
                'grade_quantities': grade_quantities,
                'grade_percentage_total': total_percentage,
                'generated_at': datetime.now().strftime("%d %B %Y, %I:%M %p"),
                'rcn_required': report.get('rcnRequired', 0),
                'processing_summary': report.get('processing_summary', []),
                'exchange_rate': exchange_rate,
                'prices': prices,
                'applied_kg': applied_kg,
                'cost_totals': cost_totals,
                'cost_total_sum': cost_total_sum,
                'processed_kg': kernel_weight,
                'order_costs': report_template['order_costs'],
                'waste_breakdown': waste_breakdown,
            }

            # Render template
            grade_keys = ['w180', 'w240', 'w320', 'wb', 'lwp', 'lwp2', 'lwp3']
            template_string = """
            {% load fin_filters %}
            {% load humanize %}
            {% load static %}
            <div class="space-y-10 mt-8 text-gray-800 text-sm max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
                <!-- Summary Section -->
                <div class="bg-white border border-gray-300 shadow rounded-lg p-6">
                    <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">Summary</h2>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-gray-700">
                        <div><strong>Customer:</strong> {{ report.order.buyer.companyName|default:report.allocation.order.buyer.companyName }}</div>
                        <div><strong>Input Quantity (kg):</strong> {{ report.allocation.weightReturned|floatformat:2 }}</div>
                        <div><strong>Processed Output (kg):</strong> {{ report.processed_kg|floatformat:2 }}</div>
                        <div><strong>RCN Required (kg):</strong> {{ report.rcn_required|floatformat:2 }}</div>
                        <div data-total-cost="{{ report.cost_total_sum|floatformat:0 }}"><strong>Total Cost (TZS):</strong> {{ report.cost_total_sum|floatformat:0|intcomma }}</div>
                        <div data-total-revenue="{{ report.revenue|floatformat:0 }}"><strong>Estimated Revenue (TZS):</strong> {{ report.revenue|floatformat:0|intcomma }}</div>
                        <div data-total-profit="{{ report.net_profit|floatformat:0 }}"><strong>Net Profit (TZS):</strong> {{ report.net_profit|floatformat:0|intcomma }}</div>
                        <div><strong>Margin (%):</strong> {{ report.margin|floatformat:2 }}</div>
                    </div>
                    <button id="generate-report" class="mt-6 bg-indigo-600 hover:bg-indigo-700 text-white font-medium px-4 py-2 rounded shadow transition duration-150">Generate Report</button>
                </div>
                <!-- Processing Flow Table -->
                <div class="space-y-5">
                    <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">Processing Flow</h2>
                    {% for row in report.processing_summary %}
                        {% if row.stage != "Overall Yield" %}
                            <div class="p-4 border rounded-lg shadow-sm {% cycle 'border-indigo-200 bg-indigo-50' 'border-blue-200 bg-blue-50' 'border-teal-200 bg-teal-50' 'border-green-200 bg-green-50' %}">
                                <p class="font-semibold {% cycle 'text-indigo-900' 'text-blue-900' 'text-teal-900' 'text-green-900' %}">{{ row.stage }}</p>
                                <p><strong>Input:</strong> {{ row.input|floatformat:2 }} kg</p>
                                <p><strong>Output:</strong> {{ row.output|floatformat:2 }} kg</p>
                                <p><strong>Loss:</strong> {{ row.waste|floatformat:2 }} kg ({{ row.loss_pct|floatformat:0 }}%)</p>
                            </div>
                        {% endif %}
                    {% endfor %}
                </div>
                <!-- Processing Summary -->
                <div class="bg-white border border-gray-300 shadow rounded-lg p-6">
                    <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">Processing Summary</h2>
                    <div class="overflow-x-auto">
                        <table class="w-full border text-sm text-gray-700">
                            <thead class="bg-indigo-50">
                                <tr>
                                    <th class="border px-3 py-2 text-left">Stage</th>
                                    <th class="border px-3 py-2 text-left">Input (kg)</th>
                                    <th class="border px-3 py-2 text-left">Output (kg)</th>
                                    <th class="border px-3 py-2 text-left">Loss (%)</th>
                                    <th class="border px-3 py-2 text-left">Waste (kg)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for row in report.processing_summary %}
                                <tr class="hover:bg-indigo-100">
                                    <td class="border px-3 py-2">{{ row.stage }}</td>
                                    <td class="border px-3 py-2">{{ row.input|floatformat:2 }}</td>
                                    <td class="border px-3 py-2">{{ row.output|floatformat:2 }}</td>
                                    <td class="border px-3 py-2">{{ row.loss_pct|floatformat:2 }}%</td>
                                    <td class="border px-3 py-2">{{ row.waste|floatformat:2 }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
                <!-- Grade Distribution -->
                <div class="mb-6 bg-white border border-gray-300 shadow rounded-lg p-6" id="grade-distribution-section">
                    <div class="flex justify-between items-center mb-4">
                        <h2 class="text-lg font-semibold text-indigo-700">Grade Distribution</h2>
                        <button id="toggle-grades" class="text-indigo-600 text-sm font-medium underline hover:text-indigo-800">Edit Distribution</button>
                    </div>
                    <div id="grades-summary">
                        <ul class="text-sm text-gray-700 mb-3 grid grid-cols-2 sm:grid-cols-4 gap-4">
                            {% for grade in grade_keys %}
                                <li id="grade-{{ grade }}">{{ grade|upper }}: {{ report.grade_percentages|get_item:grade|floatformat:2 }}%</li>
                            {% endfor %}
                            <li class="font-semibold" id="grade-total">Total: {{ report.grade_percentage_total|floatformat:2 }}%</li>
                        </ul>
                    </div>
                    <div class="overflow-x-auto mb-6">
                        <table class="w-full border text-sm text-center text-gray-700">
                            <thead class="bg-indigo-50">
                                <tr>
                                    {% for grade in grade_keys %}
                                        <th class="border px-3 py-2">{{ grade|upper }}</th>
                                    {% endfor %}
                                </tr>
                            </thead>
                            <tbody>
                                <tr class="hover:bg-indigo-100">
                                    {% for grade in grade_keys %}
                                        <td class="border px-3 py-2" id="qty-{{ grade }}">{{ report.grade_quantities|get_item:grade|floatformat:2 }} kg</td>
                                    {% endfor %}
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    <div id="grades-form" class="hidden mt-4 grid grid-cols-1 sm:grid-cols-3 gap-4">
                        {% for grade in grade_keys %}
                            <div>
                                <label class="block text-sm text-gray-600">{{ grade|upper }} (%)</label>
                                <input type="number" step="0.01" min="0" max="100" name="grade_{{ grade }}"
                                    class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500"
                                    value="{{ report.grade_percentages|get_item:grade|default_if_none:0|floatformat:2 }}">
                            </div>
                        {% endfor %}
                    </div>
                    <p id="grade-error" class="hidden text-red-600 mt-2 text-sm"></p>
                </div>
                <!-- By-Product Revenue -->
                <div class="bg-white border border-gray-300 shadow rounded-lg p-6">
                    <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">By-Product Values</h2>
                    <div class="overflow-x-auto">
                        <table class="w-full border text-sm text-gray-700">
                            <thead class="bg-indigo-50">
                                <tr>
                                    <th class="border px-3 py-2 text-left">By-Product</th>
                                    <th class="border px-3 py-2 text-left">Weight (kg)</th>
                                    <th class="border px-3 py-2 text-left">Value (TZS)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for key, value in report.waste_breakdown.items %}
                                <tr class="hover:bg-indigo-100" data-waste="{{ key }}">
                                    <td class="border px-3 py-2 uppercase">{{ key }}</td>
                                    <td class="border px-3 py-2">{{ value.weight_kg|floatformat:2 }} kg</td>
                                    <td class="border px-3 py-2">{{ value.value_tzs|floatformat:0|intcomma }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
                <!-- Exchange Rate & Cost Configuration -->
                <div class="mb-6 bg-white border border-gray-300 shadow rounded-lg p-6" id="cost-configuration-section">
                    <div class="flex justify-between items-center mb-4">
                        <h2 class="text-lg font-semibold text-indigo-700">Exchange Rate & Cost Configuration</h2>
                        <button id="toggle-costs" class="text-indigo-600 text-sm font-medium underline hover:text-indigo-800">Edit Rates</button>
                    </div>
                    <div id="prices-summary" class="text-sm text-gray-700 space-y-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-600 mb-1">Exchange Rate (USD to TZS)</label>
                            <input type="number" name="exchange_rate" value="{{ report.exchange_rate|floatformat:0 }}"
                                step="1" class="cost-input w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-600 mb-1">Selling Prices (USD/kg)</label>
                            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                                <div>
                                    <label class="text-sm">Initial Waste</label>
                                    <input type="number" name="price_initialWaste" value="{{ report.prices.initialWaste|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">Moisture</label>
                                    <input type="number" name="price_moisture" value="{{ report.prices.moisture|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">Husks</label>
                                    <input type="number" name="price_husks" value="{{ report.prices.husks|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">Broken Pieces</label>
                                    <input type="number" name="price_pieces" value="{{ report.prices.pieces|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">Dots / Defective</label>
                                    <input type="number" name="price_dots" value="{{ report.prices.dots|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">W180 Premium</label>
                                    <input type="number" name="price_w180" value="{{ report.prices.w180|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">W240 Premium</label>
                                    <input type="number" name="price_w240" value="{{ report.prices.w240|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                                <div>
                                    <label class="text-sm">W320 Premium</label>
                                    <input type="number" name="price_w320" value="{{ report.prices.w320|floatformat:1 }}"
                                        step="0.1" class="cost-input w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                            </div>
                        </div>
                    </div>
                    <div id="costs-form" class="hidden grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
                        {% for key, rate in report.order_costs.items %}
                            {% if key != 'other_cost' %}
                                <div>
                                    <label class="block text-sm font-medium text-gray-600 mb-1">{{ key|title }}</label>
                                    <input type="number" name="cost_{{ key }}" value="{{ rate|floatformat:0 }}"
                                        step="1" class="cost-input w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500" />
                                </div>
                            {% endif %}
                        {% endfor %}
                        <div>
                            <label class="block text-sm font-medium text-gray-600 mb-1">Other Cost Type</label>
                            <select name="cost_other_type" class="w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500 cost-other-type">
                                <option value="FOB" {% if report.other_cost_type == "FOB" %}selected{% endif %}>FOB</option>
                                <option value="CIF" {% if report.other_cost_type == "CIF" %}selected{% endif %}>CIF</option>
                                <option value="FOB & CIF" {% if report.other_cost_type == "FOB & CIF" %}selected{% endif %}>FOB & CIF</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-600 mb-1">Other Cost Value (TZS)</label>
                            <input type="number" name="cost_other_value" value="{{ report.order_costs.other_cost|floatformat:0 }}"
                                step="1" class="cost-input w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500 cost-other-value" />
                        </div>
                    </div>
                    <div class="overflow-x-auto mb-4">
                        <table class="min-w-full text-sm text-left border border-gray-300 text-gray-700">
                            <thead class="bg-indigo-50">
                                <tr>
                                    <th class="px-3 py-2 border">Cost Category</th>
                                    <th class="px-3 py-2 border">Rate (TZS)</th>
                                    <th class="px-3 py-2 border">Applied to (kg)</th>
                                    <th class="px-3 py-2 border">Total Cost (TZS)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for key, label, applied_kg, total in report.cost_rows %}
                                    <tr data-cost="{{ key }}" class="hover:bg-indigo-100">
                                        <td class="px-3 py-2 border">{{ label }}</td>
                                        <td class="px-3 py-2 border rate">{{ report.order_costs|get_item:key|floatformat:0|intcomma }}</td>
                                        <td class="border px-3 py-2 applied">{{ applied_kg|floatformat:2 }}</td>
                                        <td class="border px-3 py-2 total" data-cost-total>{{ total|floatformat:0|intcomma }}</td>
                                    </tr>
                                {% endfor %}
                                <tr class="font-semibold bg-indigo-50">
                                    <td colspan="3" class="px-3 py-2 border text-right">TOTAL COSTS</td>
                                    <td id="grand-total-cell" class="px-3 py-2 border" data-total-cost>{{ report.cost_total_sum|floatformat:0|intcomma }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
            """
            template = engines['django'].from_string(template_string)
            report_html = template.render({'report': report_template, 'grade_keys': grade_keys})

            logger.debug(f"report_template: {report_template}")
            return JsonResponse({
                'success': True,
                'report': report_json,
                'report_html': report_html,
            })

        except Exception as e:
            logger.error(f"Error in invoice_generator_ajax: {str(e)}", exc_info=True)
            return JsonResponse({'success': False, 'error': str(e)})

    elif request.method == "GET" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            invoice_id = request.GET.get("invoice_id")
            if not invoice_id:
                return JsonResponse({"success": False, "error": "No invoice ID provided"})

            invoice = InvoiceDetail.objects.get(id=invoice_id)
            popup_html = render_to_string('invoice_detail_popup.html', {
                'invoice': invoice,
                'grade_keys': ['w180', 'w240', 'w320', 'wb', 'lwp', 'lwp2', 'lwp3']
            })
            return JsonResponse({"success": True, "popup_html": popup_html})
        except InvoiceDetail.DoesNotExist:
            return JsonResponse({"success": False, "error": "Invoice not found"})
        except Exception as e:
            logger.error(f"Error loading invoice: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error loading invoice: {str(e)}"})

    return JsonResponse({'success': False, 'error': 'Invalid request'})





def invoice_selection_view(request):
    form = InvoiceOrderForm()
    if request.method == 'POST':
        form = InvoiceOrderForm(request.POST)
        if form.is_valid():
            product_type = form.cleaned_data['product_type']
            if product_type == 'cashew':
                allocation = form.cleaned_data['allocation']
                quantity_kg = allocation.weightReturned
                return redirect(reverse('finance:invoice_generator') + f'?allocation_id={allocation.id}')
            else:
                order = form.cleaned_data['order']
                quantity_kg = order.quantity_kg
                return redirect(reverse('finance:other_invoice_generator') + f'?order_id={order.id}')
    return render(request, 'invoice_selection.html', {'form': form})



@csrf_exempt
def get_order(request, order_id):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            order = get_object_or_404(Order, id=order_id)
            return JsonResponse({
                'success': True,
                'quantity_kg': order.quantity_kg or 0,
                'customer_name': order.buyer.companyName if order.buyer else ''
            })
        except Order.DoesNotExist:
            logger.error(f"Order with id {order_id} not found")
            return JsonResponse({"success": False, "error": "Order not found"}, status=404)
        except Exception as e:
            logger.error(f"Error fetching order {order_id}: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error fetching order: {str(e)}"}, status=500)
    return JsonResponse({"success": False, "error": "Invalid request"}, status=400)


from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.template import Template, Context
from django.utils import timezone
from .models import InvoiceDetail
from .utils import calculate_other_invoice
from sales_logistics.models import Order
from .forms import InvoiceOrderForm
import logging
import json

logger = logging.getLogger(__name__)

def other_invoice_generator_view(request):
    form = InvoiceOrderForm()
    report = None
    order_id = request.GET.get('order_id')
    quantity_kg = request.GET.get('quantity_kg', 0)

    if order_id:
        order = get_object_or_404(Order, id=order_id)
        initial_data = {
            'quantity_kg': float(quantity_kg) if quantity_kg else order.quantity_kg or 0,
            'customer_name': order.buyer.companyName if order.buyer else '',
            'order': order.id,
            'product_type': 'other'
        }
        form = InvoiceOrderForm(initial=initial_data)
        report = calculate_other_invoice(float(quantity_kg) or order.quantity_kg or 0, 0, 0)

    if request.method == 'POST':
        form = InvoiceOrderForm(request.POST)
        if form.is_valid():
            order = form.cleaned_data['order']
            quantity_kg = order.quantity_kg or 0
            total_sales_price = form.cleaned_data['total_sales_price']
            total_cost = form.cleaned_data['total_cost']
            calculations = calculate_other_invoice(quantity_kg, total_sales_price, total_cost)
            invoice = InvoiceDetail.objects.create(
                invoice_type='other',
                order=order,
                buyer=order.buyer if order.buyer else None,
                customer_name=form.cleaned_data['customer_name'] or order.buyer.companyName,
                quantity_kg=quantity_kg,
                product_type='other',
                total_cost=calculations['total_cost'],
                total_revenue=calculations['total_revenue'],
                net_profit=calculations['total_profit'],
                margin=calculations['margin'],
                generated_at=timezone.now()
            )
            return JsonResponse({'success': True, 'message': 'Invoice saved', 'invoice_id': invoice.id})

    past_invoices = InvoiceDetail.objects.filter(invoice_type='other').order_by('-created_at')[:5]
    orders = Order.objects.exclude(product_type__iexact='cashew').order_by('-id')
    return render(request, 'other_invoice_generator.html', {
        'form': form,
        'report': report,
        'past_invoices': past_invoices,
        'orders': orders,
    })

@csrf_exempt
def other_invoice_generator_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            data = request.POST
            order_id = data.get("order_id")
            order = get_object_or_404(Order, id=order_id) if order_id else None
            if not order:
                return JsonResponse({"success": False, "error": "Invalid order selected"})

            quantity_kg = order.quantity_kg or 0
            total_sales_price = float(data.get("total_sales_price", 0))
            total_cost = float(data.get("total_cost", 0))

            # Only proceed if both sales price and cost are provided
            if total_sales_price <= 0 or total_cost <= 0:
                return JsonResponse({"success": False, "error": "Please enter both Total Sales Price and Total Cost."})

            # Calculate using util
            calculations = calculate_other_invoice(quantity_kg, total_sales_price, total_cost)

            # Define template string for report (similar to Image 2 layout)
            report_template = Template('''
            {% load humanize %}
            {% load static %}
            {% load fin_filters %}
                <div class="space-y-6 mt-4 text-gray-800 text-sm max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div class="bg-white border border-gray-300 shadow rounded-lg p-6">
                        <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">Invoice Summary</h2>
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-gray-700">
                            <div><strong>Quantity (kg):</strong> {{ report.quantity_kg|floatformat:2 }}</div>
                            <div><strong>Sales Price per kg (TZS):</strong> {{ report.sales_price_per_kg|floatformat:0|intcomma }}</div>
                            <div><strong>Total Sales Price (TZS):</strong> {{ report.total_sales_price|floatformat:0|intcomma }}</div>
                            <div><strong>Total Cost (TZS):</strong> {{ report.total_cost|floatformat:0|intcomma }}</div>
                            <div><strong>Total Revenue (TZS):</strong> {{ report.total_revenue|floatformat:0|intcomma }}</div>
                            <div><strong>Total Profit (TZS):</strong> {{ report.total_profit|floatformat:0|intcomma }}</div>
                            <div><strong>Margin (%):</strong> {{ report.margin|floatformat:2 }}</div>
                            <div><strong>Generated At:</strong> {{ report.generated_at }}</div>
                        </div>
                    </div>
                </div>
            ''')
            context = Context({'report': {
                'quantity_kg': quantity_kg,
                'sales_price_per_kg': calculations['sales_price_per_kg'],
                'total_sales_price': total_sales_price,
                'total_cost': total_cost,
                'total_revenue': calculations['total_revenue'],
                'total_profit': calculations['total_profit'],
                'margin': calculations['margin'],
                'generated_at': calculations['generated_at'],
            }})

            # Render the template string
            report_html = report_template.render(context)

            return JsonResponse({
                'success': True,
                'report_html': report_html,
            })
        except Exception as e:
            logger.error(f"Error in other_invoice_generator_ajax: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error generating report: {str(e)}"})
    return JsonResponse({"success": False, "error": "Invalid request"})




# finance/views.py (Add or update these views. Existing ones remain unchanged)

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import render_to_string
from django.utils import timezone
from .models import InvoiceDetail
from .utils import calculate_other_invoice
from sales_logistics.models import Order
from .forms import InvoiceOrderForm
import logging
import json
from io import StringIO
from xhtml2pdf import pisa
from django.urls import reverse

logger = logging.getLogger(__name__)

@csrf_exempt
def other_invoice_save_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            data = request.POST
            order_id = data.get("order_id")
            order = get_object_or_404(Order, id=order_id) if order_id else None
            if not order:
                return JsonResponse({"success": False, "error": "Invalid order selected"})

            quantity_kg = order.quantity_kg or 0
            total_sales_price = float(data.get("total_sales_price", 0))
            total_cost = float(data.get("total_cost", 0))
            customer_name = data.get("customer_name", '')

            # Calculate using util
            calculations = calculate_other_invoice(quantity_kg, total_sales_price, total_cost)

            # Create InvoiceDetail
            invoice = InvoiceDetail.objects.create(
                invoice_type='other',
                order=order,
                buyer=order.buyer if order.buyer else None,
                customer_name=customer_name,
                quantity_kg=quantity_kg,
                product_type='other',
                total_cost=total_cost,
                total_revenue=calculations['total_revenue'],
                net_profit=calculations['total_profit'],
                margin=calculations['margin'],
                form_data=data.dict(),
                generated_at=timezone.now()
            )

            # Generate updated saved invoices list HTML
            invoices = InvoiceDetail.objects.filter(invoice_type='other').order_by('-created_at')[:20]
            invoices_html = "".join([
                f'<div class="flex items-center justify-between bg-green-50 p-3 rounded-md hover:bg-green-100 transition">'
                f'<span class="text-green-700 font-medium" data-invoice-id="{inv.id}">'
                f'{inv.customer_name} - {inv.invoice_type} ({inv.created_at.strftime("%d %b %Y, %I:%M %p")})'
                f'</span>'
                f'<div class="flex space-x-2">'
                f'<a href="{reverse("finance:finance_full_report", args=[inv.id])}?print=1" class="text-green-600 hover:text-green-800">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4H7v4a2 2 0 002 2z"></path>'
                f'</svg>'
                f'</a>'
                f'<button class="text-red-600 hover:text-red-800 delete-invoice" data-invoice-id="{inv.id}">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>'
                f'</svg>'
                f'</button>'
                f'</div>'
                f'</div>'
                for inv in invoices
            ]) or '<div class="text-gray-500 p-3">No invoices saved yet.</div>'

            return JsonResponse({
                "success": True,
                "invoice_id": invoice.id,
                "list_html": invoices_html
            })
        except Exception as e:
            logger.error(f"Error saving other invoice: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error saving invoice: {str(e)}"})
    return JsonResponse({"success": False, "error": "Invalid request"})



from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO

import os
from django.conf import settings

# ✅ Helper function for xhtml2pdf to resolve static/media paths
def pdf_link_callback(uri, rel=None):
    """
    Convert URIs to absolute system paths for xhtml2pdf
    """
    if uri.startswith("/static/"):
        return os.path.join(settings.STATIC_ROOT, uri.replace("/static/", ""))
    if uri.startswith("/media/"):
        return os.path.join(settings.MEDIA_ROOT, uri.replace("/media/", ""))
    return uri


def fin_full_report_view(request, invoice_id):
    invoice = get_object_or_404(InvoiceDetail, id=invoice_id)

    context = {
        'invoice': invoice,
        'report': {
            'total_cost': invoice.total_cost,
            'total_revenue': invoice.total_revenue,
            'net_profit': invoice.net_profit,
            'margin': invoice.margin,
            'generated_at': invoice.generated_at,
            'quantity_kg': invoice.quantity_kg,
            'customer_name': invoice.customer_name,
            'product_type': invoice.product_type,
        }
    }

    # ✅ If user requested PDF print
    if 'print' in request.GET:
        # Choose the correct template
        template_name = 'other_pdf_invoice.html' if invoice.invoice_type == 'other' else 'pdf_invoice.html'
        template = get_template(template_name)
        html = template.render(context)

        # Generate PDF with working images
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="Invoice_{invoice.id}.pdf"'

        pisa_status = pisa.CreatePDF(
            src=BytesIO(html.encode('utf-8')),  # HTML must be bytes
            dest=response,
            link_callback=pdf_link_callback    # ✅ Fixes static image paths
        )

        if pisa_status.err:
            return HttpResponse("Error generating PDF", status=500)

        return response

    # ✅ Normal browser view (non-PDF)
    return render(request, 'other_pdf_invoice.html', context)



def invoice_details_view(request, invoice_id):
    invoice = get_object_or_404(InvoiceDetail, id=invoice_id)
    html = render_to_string('invoice_detail_popup.html', {'invoice': invoice})
    return JsonResponse({'html': html})





from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.template.loader import render_to_string
from django.utils import timezone
from .models import InvoiceDetail, Allocation

import json
import logging

logger = logging.getLogger(__name__)



@csrf_exempt
def invoice_save_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            data = request.POST
            form_data = json.loads(data.get("report_json", '{}'))  # Using report_json as form_data
            allocation_id = data.get("allocation_id")
            allocation = Allocation.objects.filter(id=allocation_id).first()
            if not allocation:
                return JsonResponse({"success": False, "error": "Invalid allocation"})

            order = allocation.order
            buyer = order.buyer if order and order.buyer else None
            quantity_kg = allocation.weightReturned
            product_type = order.product_type if order else "cashew"

            # Extract grades from form_data
            grades = form_data.get('grade_percentages', {})

            # Extract and map prices, ensuring correct key transformation
            default_prices = {
                'initialWaste': 100, 'moisture': 50, 'husks': 50, 'pieces': 4.0, 'dots': 2.5,
                'w180': 7.5, 'w240': 7.5, 'w320': 7.5, 'wb': 0, 'lwp': 0, 'lwp2': 0, 'lwp3': 0
            }
            prices = {k.replace('price_', ''): float(v) for k, v in data.items() if k.startswith('price_')}
            prices = {k: float(v) for k, v in default_prices.items()} if not prices else {**default_prices, **{k.replace('price_', ''): float(v) for k, v in data.items() if k.startswith('price_')}}
            logger.debug(f"Prices extracted from POST: {prices}")

            # Extract cost rates
            cost_rates = {
                k.replace('cost_', ''): float(v) for k, v in data.items()
                if k.startswith('cost_') and k != 'cost_other_type' and k != 'cost_other_value'
            }
            cost_rates['other_type'] = data.get('cost_other_type', '')
            cost_rates['other_value'] = float(data.get('cost_other_value', 0))
            exchange_rate = float(data.get('exchange_rate', 2300))

            # Calculate financials using rcn.utils
            report = calculate_rcn_premium(quantity_kg, product_type, cost_rates, prices, exchange_rate, grades)
            kernel_weight = report.get('stages', {}).get('premium', quantity_kg)
            grade_quantities = {k: (kernel_weight * (v / 100)) for k, v in grades.items()}
            waste_breakdown = report.get('byProducts', {})
            processing_summary = report.get('processing_summary', {})

            # Fix for multiplication error: Ensure cost_rates values are numeric and sum correctly
            cost_total_sum = sum(quantity_kg * float(v) for k, v in cost_rates.items() if k != 'other_type' and v and float(v) > 0) or 0

            # Detailed revenue calculation with adjusted key mapping
            revenue_components = []
            revenue = 0
            for k, qty in grade_quantities.items():
                # Remove 'grade_' prefix from grade_quantities keys to match prices
                grade_key = k.replace('grade_', '')
                price = prices.get(grade_key, 0)
                component = qty * price * exchange_rate
                revenue_components.append(f"{k}: {qty} kg * {price} * {exchange_rate} = {component}")
                revenue += component
            logger.debug(f"Grade quantities: {grade_quantities}")
            logger.debug(f"Revenue components: {revenue_components}, Total Revenue: {revenue}")

            net_profit = revenue - cost_total_sum
            margin = (net_profit / cost_total_sum * 100) if cost_total_sum > 0 else 0

            # Create InvoiceDetail with calculated values
            invoice = InvoiceDetail.objects.create(
                invoice_type=product_type,
                allocation=allocation,
                order=order,
                buyer=buyer,
                customer_name=buyer.companyName if buyer else data.get("customer_name", ""),
                quantity_kg=quantity_kg,
                product_type=product_type,
                total_cost=cost_total_sum,
                total_revenue=revenue,
                net_profit=net_profit,
                margin=margin,
                processing_summary=processing_summary,
                grade_percentages=grades,
                grade_quantities=grade_quantities,
                other_cost_type=cost_rates.get('other_type', ''),
                other_cost_value=cost_rates.get('other_value', 0),
                form_data=data.dict(),
                waste_breakdown=waste_breakdown,
                generated_at=timezone.now()
            )

            # Render pop-up HTML
            popup_html = render_to_string('invoice_detail_popup.html', {
                'invoice': invoice,
                'grade_keys': ['w180', 'w240', 'w320', 'wb', 'lwp', 'lwp2', 'lwp3']
            })

            # Render only the saved invoices section for list_html
            list_html = "".join([
                f'<div class="flex items-center justify-between bg-green-50 p-3 rounded-md hover:bg-green-100 transition">'
                f'<span class="text-green-700 font-medium" data-invoice-id="{inv.id}">'
                f'{inv.customer_name} - {inv.invoice_type} ({inv.created_at.strftime("%d %b %Y, %I:%M %p")})'
                f'</span>'
                f'<div class="flex space-x-2">'
                f'<a href="{reverse("finance:finance_full_report", args=[inv.id])}" class="text-green-600 hover:text-green-800">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4H7v4a2 2 0 002 2z"></path>'
                f'</svg>'
                f'</a>'
                f'<button class="text-red-600 hover:text-red-800 delete-invoice" data-invoice-id="{inv.id}">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>'
                f'</svg>'
                f'</button>'
                f'</div>'
                f'</div>'
                for inv in InvoiceDetail.objects.order_by('-created_at')[:20]
            ]) or '<div class="text-gray-500 p-3">No invoices saved yet.</div>'

            return JsonResponse({
                "success": True,
                "invoice_id": invoice.id,
                "popup_html": popup_html,
                "list_html": list_html
            })
        except Exception as e:
            logger.error(f"Error saving invoice: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error saving invoice: {str(e)}"})
    return JsonResponse({"success": False, "error": "Invalid request"})


from django.shortcuts import render, get_object_or_404, HttpResponse
from django.contrib.auth.decorators import login_required
from .models import InvoiceDetail
from xhtml2pdf import pisa
import io
from django.template.loader import get_template
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


@login_required
def finance_full_report_view(request, invoice_id):
    invoice = get_object_or_404(InvoiceDetail, id=invoice_id)

    # Retrieve saved data
    quantity_kg = invoice.quantity_kg
    product_type = invoice.product_type
    grade_dist = invoice.grade_percentages
    prices = invoice.prices or {  # Use saved prices or fallback to defaults
        'initialWaste': 100,
        'moisture': 50,
        'husks': 50,
        'pieces': 4.0,
        'dots': 2.5,
        'w180': 7.5,
        'w240': 7.5,
        'w320': 7.5,
        'wb': 4.0,
        'lwp': 4.0,
        'lwp2': 2.5,
        'lwp3': 2.5
    }
    cost_rates = {
        'purchasing': float(invoice.form_data.get('cost_purchasing', 2800)),
        'semi': float(invoice.form_data.get('cost_semi', 700)),
        'dry': float(invoice.form_data.get('cost_dry', 400)),
        'pill': float(invoice.form_data.get('cost_pill', 800)),
        'grade': float(invoice.form_data.get('cost_grade', 160)),
        'furmig': float(invoice.form_data.get('cost_fumigation', 250)),
        'boxNylon': float(invoice.form_data.get('cost_boxNylon', 260)),
        'contingency': float(invoice.form_data.get('cost_contingency', 200)),
        'admin': float(invoice.form_data.get('cost_admin', 400)),
        'other_type': invoice.other_cost_type or 'CIF',
        'other_value': invoice.other_cost_value or 0
    }
    exchange_rate = float(invoice.form_data.get('exchange_rate', 2300))

    # Log the retrieved data for debugging
    logger.debug(f"Invoice prices: {prices}")
    logger.debug(f"Invoice form_data: {invoice.form_data}")
    logger.debug(f"Invoice grade_percentages: {grade_dist}")

    # Recalculate financials
    result = calculate_rcn_premium(quantity_kg, product_type, cost_rates, prices, exchange_rate, grade_dist)
    logger.debug(f"byProducts from calculate_rcn_premium: {result.get('byProducts', 'Not found')}")
    logger.debug(f"byProducts from calculate_rcn_premium: {result.get('byProducts', 'Not found')}")

    report = {
        'rcn_required': result['rcnRequired'],
        'processed_kg': result['stages']['premium'],
        'cost': invoice.total_cost,
        'grading': invoice.grade_percentages,
        'waste_breakdown': {k: {'weight_kg': v['weight_kg'], 'value_tzs': v.get('value_tzs', v.get('valutzs', round(
            v['weight_kg'] * invoice.prices.get(k.lower().replace('initial', 'initialWaste'),
                                                0.001) * exchange_rate / 1000, 0)))} for k, v in (
                                invoice.waste_breakdown.items() if invoice.waste_breakdown else result.get(
                                    'waste_breakdown', {}).items())},
        'order': {
            'customer_name': invoice.customer_name,
            'quantity_kg': invoice.quantity_kg,
            'product_type': invoice.product_type
        },
        'order_date': invoice.generated_at.strftime('%Y-%m-%d'),
        'generated_at': invoice.generated_at.strftime('%d %B %Y, %I:%M %p'),
        'processing_summary': invoice.processing_summary,
        'yield_percentage': (result['stages']['premium'] / invoice.quantity_kg * 100) if invoice.quantity_kg > 0 else 0,
    }

    # Calculate breakdown and revenue

    report['breakdown'] = [{'grade': grade, 'pct': invoice.grade_percentages[grade],
                            'qty': invoice.quantity_kg * (invoice.grade_percentages[grade] / 100),
                            'usd': invoice.prices.get('pieces', 4.0) if grade in ['wb', 'lwp'] else (
                                invoice.prices.get('dots', 2.5) if grade in ['lwp2', 'lwp3'] else invoice.prices.get(
                                    grade, 0)),
                            'value': invoice.quantity_kg * (invoice.grade_percentages[grade] / 100) * (
                                invoice.prices.get('pieces', 4.0) if grade in ['wb', 'lwp'] else (
                                    invoice.prices.get('dots', 2.5) if grade in ['lwp2',
                                                                                 'lwp3'] else invoice.prices.get(grade,
                                                                                                                 0))) * exchange_rate}
                           for grade in invoice.grade_percentages] if invoice.grade_percentages else []

    report['revenue'] = sum(item['value'] for item in report['breakdown']) if report['breakdown'] else 0

    # Calculate dependent fields
    report['net_profit'] = report['revenue'] - invoice.total_cost
    report['margin'] = (report['net_profit'] / invoice.total_cost * 100) if invoice.total_cost else 0

    # Add waste breakdown


    logger.debug(f"Report breakdown: {report['breakdown']}")

    logger.debug(f"Report breakdown: {report['breakdown']}")
    logger.debug(f"Invoice prices in report: {invoice.prices}")

    # Handle PDF download
    if 'download' in request.GET:
        template = get_template('pdf_report.html')  # Standalone PDF template
        html = template.render({'report': report, 'invoice': invoice})
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice_{invoice.invoice_number}.pdf"'
        pisa.CreatePDF(io.StringIO(html), dest=response)
        return response

    return render(request, 'pdf_report.html', {'report': report, 'invoice': invoice})








from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.urls import reverse
from .models import InvoiceDetail
import logging

logger = logging.getLogger(__name__)

@require_POST
def invoice_delete_ajax(request):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            invoice_id = request.POST.get("invoice_id")
            invoice = get_object_or_404(InvoiceDetail, id=invoice_id)
            logger.debug(f"Deleting invoice with ID: {invoice_id}")
            invoice.delete()

            # Generate updated invoices list
            invoices = InvoiceDetail.objects.order_by('-created_at')[:20]
            invoices_html = "".join([
                f'<div class="flex items-center justify-between bg-green-50 p-3 rounded-md hover:bg-green-100 transition">'
                f'<span class="text-green-700 font-medium" data-invoice-id="{inv.id}">'
                f'{inv.customer_name} - {inv.invoice_type} ({inv.created_at.strftime("%d %b %Y, %I:%M %p")})'
                f'</span>'
                f'<div class="flex space-x-2">'
                f'<a href="{reverse("finance:finance_full_report", args=[inv.id])}" class="text-green-600 hover:text-green-800">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4H7v4a2 2 0 002 2z"></path>'
                f'</svg>'
                f'</a>'
                f'<button class="text-red-600 hover:text-red-800 delete-invoice" data-invoice-id="{inv.id}">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>'
                f'</svg>'
                f'</button>'
                f'</div>'
                f'</div>'
                for inv in invoices
            ]) or '<div class="text-gray-500 p-3">No invoices saved yet.</div>'

            logger.debug(f"Generated invoices_html: {invoices_html}")
            return JsonResponse({
                "success": True,
                "list_html": invoices_html
            })
        except Exception as e:
            logger.error(f"Error deleting invoice: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error deleting invoice: {str(e)}"})
    return JsonResponse({"success": False, "error": "Invalid request"})




from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.urls import reverse
from .models import InvoiceDetail
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
def other_invoice_delete_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            invoice_id = request.POST.get("invoice_id")
            invoice = get_object_or_404(InvoiceDetail, id=invoice_id, invoice_type='other')
            invoice.delete()

            # Generate updated invoices list for 'other' type
            invoices = InvoiceDetail.objects.filter(invoice_type='other').order_by('-created_at')[:20]
            invoices_html = "".join([
                f'<div class="flex items-center justify-between bg-green-50 p-3 rounded-md hover:bg-green-100 transition">'
                f'<span class="text-green-700 font-medium" data-invoice-id="{inv.id}">'
                f'{inv.customer_name} - {inv.invoice_type} ({inv.created_at.strftime("%d %b %Y, %I:%M %p")})'
                f'</span>'
                f'<div class="flex space-x-2">'
                f'<a href="{reverse("finance:finance_full_report", args=[inv.id])}" class="text-green-600 hover:text-green-800">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4H7v4a2 2 0 002 2z"></path>'
                f'</svg>'
                f'</a>'
                f'<button class="text-red-600 hover:text-red-800 delete-invoice" data-invoice-id="{inv.id}">'
                f'<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>'
                f'</svg>'
                f'</button>'
                f'</div>'
                f'</div>'
                for inv in invoices
            ]) or '<div class="text-gray-500 p-3">No invoices saved yet.</div>'

            return JsonResponse({
                "success": True,
                "list_html": invoices_html
            })
        except Exception as e:
            logger.error(f"Error deleting other invoice: {str(e)}", exc_info=True)
            return JsonResponse({"success": False, "error": f"Error deleting invoice: {str(e)}"})
    return JsonResponse({"success": False, "error": "Invalid request"})