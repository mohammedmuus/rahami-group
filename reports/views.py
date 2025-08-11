# reports/views.py
from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from .models import ReportLog
from datetime import datetime
from django.db.models import Sum
import io
import pandas as pd
from reportlab.pdfgen import canvas
from finance.models import Expense, Liability, Asset, Income
from django.core.paginator import Paginator
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Image, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from django.templatetags.static import static
from django.conf import settings
from reportlab.lib.utils import ImageReader
import os
import csv
from sales_logistics.models import Order, Shipment
from warehouse.models import Delivery, WarehouseReceipt
from django.utils.dateparse import parse_date
from processors.models import Processor
from processor_allocation.models import Allocation
from farmers_traceability.models import Farmer
from buyers.models import Buyer
from products.models import Product
import xlsxwriter


@login_required
def report_dashboard(request):
    report_cards = [
        {"name": "Finance Reports", "url": "reports:finance_report"},
        {"name": "Sales Reports", "url": "reports:sales_report"},
        {"name": "Inventory Reports", "url": "reports:inventory_report"},
        {"name": "Processors Reports", "url": "reports:processors_report"},
        {"name": "Allocation Reports", "url": "reports:allocation_report"},
        {"name": "Farmers Reports", "url": "reports:farmers_report"},
        {"name": "Buyers Reports", "url": "reports:buyers_report"},
    ]
    return render(request, "report_dashboard.html", {"report_cards": report_cards})


@login_required
def processors_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status")

    # base queryset always ready; build filters conditionally
    processors = Processor.objects.select_related("facility").prefetch_related("skills").all()

    if start_date and end_date:
        processors = processors.filter(join_date__range=[start_date, end_date])

    if status_filter and status_filter != "all":
        processors = processors.filter(status=status_filter)

    # only show entries if at least one filter is applied (dates or specific status)
    entries = [
        {
            "name": f"{p.first_name} {p.last_name}",
            "facility": p.facility.name if p.facility else "-",
            "status": p.get_status_display(),
            "join_date": p.join_date,
            "phone": p.phone,
        }
        for p in processors
    ] if ((start_date and end_date) or (status_filter and status_filter != "all")) else []

    paginator = Paginator(entries, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj if ((start_date and end_date) or (status_filter and status_filter != "all")) else None,
        "start_date": start_date,
        "end_date": end_date,
        "status": status_filter or "all"
    }
    return render(request, "processors_report.html", context)



@login_required
def export_processors_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status")

    processors = Processor.objects.select_related("facility").all()
    if start_date and end_date:
        processors = processors.filter(join_date__range=[start_date, end_date])
    if status_filter and status_filter != "all":
        processors = processors.filter(status=status_filter)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    elements.append(Paragraph("Processors Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Logo


    data = [["Name", "Facility", "Phone", "Status", "Join Date"]]
    for p in processors:
        data.append([
            f"{p.first_name} {p.last_name}",
            p.facility.name if p.facility else "-",
            p.phone,
            p.get_status_display(),
            str(p.join_date)
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return HttpResponse(buffer, content_type="application/pdf")


@login_required
def export_processors_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status")

    processors = Processor.objects.select_related("facility").all()
    if start_date and end_date:
        processors = processors.filter(join_date__range=[start_date, end_date])
    if status_filter and status_filter != "all":
        processors = processors.filter(status=status_filter)

    response = HttpResponse(content_type="text/csv")
    response['Content-Disposition'] = 'attachment; filename="processors_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Name", "Facility", "Phone", "Status", "Join Date"])
    for p in processors:
        writer.writerow([
            f"{p.first_name} {p.last_name}",
            p.facility.name if p.facility else "-",
            p.phone,
            p.get_status_display(),
            str(p.join_date)
        ])

    return response


@login_required
def allocation_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status", "all")

    allocations = Allocation.objects.all()
    show_results = False

    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            allocations = allocations.filter(startTime__range=(start, end))
            show_results = True
        except ValueError:
            start = end = None

    if status_filter != "all":
        allocations = allocations.filter(status=status_filter)
        show_results = True

    entries = []
    if show_results:
        entries = [
            {
                "batch": a.batchCode,
                "processor": a.processorName,
                "task": a.task,
                "allocated": a.weightAllocated,
                "returned": a.weightReturned or 0,
                "supervisor": a.supervisorName,
                "start": a.startTime,
                "end": a.endTime,
                "status": a.status,
            }
            for a in allocations
        ]

    paginator = Paginator(entries, 20)
    page = request.GET.get("page")
    page_obj = paginator.get_page(page) if show_results else None

    return render(request, "allocation_report.html", {
        "page_obj": page_obj,
        "start_date": start_date,
        "end_date": end_date,
        "status": status_filter,
    })


@login_required
def export_allocation_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status", "all")

    allocations = Allocation.objects.all()
    if start_date and end_date:
        allocations = allocations.filter(startTime__range=[start_date, end_date])
    if status_filter != "all":
        allocations = allocations.filter(status=status_filter)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="allocation_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Batch", "Processor", "Task", "Allocated", "Returned", "Supervisor", "Start", "End", "Status"])
    for a in allocations:
        writer.writerow([
            a.batchCode, a.processorName, a.task,
            a.weightAllocated, a.weightReturned or 0,
            a.supervisorName, a.startTime, a.endTime, a.status
        ])

    return response

@login_required
def export_allocation_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    status_filter = request.GET.get("status", "all")

    allocations = Allocation.objects.all()
    if start_date and end_date:
        allocations = allocations.filter(startTime__range=[start_date, end_date])
    if status_filter != "all":
        allocations = allocations.filter(status=status_filter)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = [Paragraph("Allocation Report", styles["Title"]), Spacer(1, 12)]

    # Logo
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    data = [["Batch", "Processor", "Task", "Allocated", "Returned", "Supervisor", "Start", "End", "Status"]]
    for a in allocations:
        data.append([
            a.batchCode, a.processorName, a.task,
            f"{a.weightAllocated} kg", f"{a.weightReturned or 0} kg",
            a.supervisorName, str(a.startTime), str(a.endTime), a.status
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type='application/pdf')


@login_required
def farmers_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    gender = request.GET.get("gender", "all")

    # start from all, then apply filters only if provided
    farmers_qs = Farmer.objects.all()

    if start_date and end_date:
        farmers_qs = farmers_qs.filter(
            registrationDate__range=[
                datetime.strptime(start_date, "%Y-%m-%d"),
                datetime.strptime(end_date, "%Y-%m-%d"),
            ]
        )

    if gender != "all":
        farmers_qs = farmers_qs.filter(gender=gender)

    # only return results if any filter applied (dates or gender != all)
    farmers = farmers_qs.order_by("-registrationDate") if ((start_date and end_date) or (gender != "all")) else []

    paginator = Paginator(farmers, 25)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number) if farmers else None

    context = {
        "page_obj": page_obj,
        "start_date": start_date,
        "end_date": end_date,
        "gender": gender
    }
    return render(request, "farmers_report.html", context)

@login_required
def export_farmers_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    gender = request.GET.get("gender", "all")

    farmers = Farmer.objects.all()
    if start_date and end_date:
        farmers = farmers.filter(registrationDate__range=[start_date, end_date])
    if gender != "all":
        farmers = farmers.filter(gender=gender)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    elements.append(Paragraph("Farmers Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    data = [["Name", "Gender", "National ID", "Phone", "Group", "Land Size", "Crop Type", "Registered"]]
    for f in farmers:
        data.append([
            f"{f.firstName} {f.lastName}", f.gender, f.nationalId, f.phoneNumber,
            f.farmerGroup or "-", f"{f.landSize}", f.cropType, f.registrationDate.strftime("%Y-%m-%d")
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)
    return HttpResponse(buffer, content_type="application/pdf")

@login_required
def export_farmers_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    gender = request.GET.get("gender", "all")

    farmers = Farmer.objects.all()
    if start_date and end_date:
        farmers = farmers.filter(registrationDate__range=[start_date, end_date])
    if gender != "all":
        farmers = farmers.filter(gender=gender)

    data = [{
        "Name": f"{f.firstName} {f.lastName}",
        "Gender": f.gender,
        "National ID": f.nationalId,
        "Phone": f.phoneNumber,
        "Group": f.farmerGroup,
        "Land Size": float(f.landSize),
        "Crop Type": f.cropType,
        "Registered": f.registrationDate.strftime("%Y-%m-%d")
    } for f in farmers]

    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name="Farmers Report")
        workbook = writer.book
        worksheet = writer.sheets["Farmers Report"]

        header_format = workbook.add_format({
            "bold": True,
            "text_wrap": True,
            "valign": "top",
            "fg_color": "#1F703A",
            "font_color": "white",
            "border": 1
        })

        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.set_column(col_num, col_num, 20)

        worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)

    output.seek(0)
    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = "attachment; filename=farmers_report.xlsx"
    return response


@login_required
def buyers_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    tier = request.GET.get("tier", "all").strip()
    status = request.GET.get("status", "all").strip()

    buyers = Buyer.objects.all()
    show_results = False

    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            buyers = buyers.filter(registered_on__range=[start, end])
            show_results = True
        except ValueError:
            start = end = None

    if tier != "all":
        buyers = buyers.filter(tier=tier)
        show_results = True

    if status != "all":
        buyers = buyers.filter(status=status)
        show_results = True

    paginator = Paginator(buyers, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number) if show_results else None

    return render(request, "buyers_report.html", {
        "page_obj": page_obj,
        "start_date": start_date,
        "end_date": end_date,
        "tier": tier,
        "status": status,
    })



@login_required
def export_buyers_pdf(request):
    tier = request.GET.get("tier", "all")
    status = request.GET.get("status", "all")

    buyers = Buyer.objects.all()
    if tier != "all":
        buyers = buyers.filter(tier=tier)
    if status != "all":
        buyers = buyers.filter(status=status)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    elements.append(Paragraph("Buyers Report", styles['Title']))
    elements.append(Spacer(1, 12))

    data = [["Company", "Code", "Contact", "Phone", "Country", "Status", "Tier"]]
    for b in buyers:
        data.append([
            b.companyName or "", b.buyerCode or "", b.contactPerson or "", b.phone or "",
            b.country or "", b.get_status_display(), b.get_tier_display()
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type="application/pdf")

@login_required
def export_buyers_excel(request):
    tier = request.GET.get("tier", "all")
    status = request.GET.get("status", "all")

    buyers = Buyer.objects.all()
    if tier != "all":
        buyers = buyers.filter(tier=tier)
    if status != "all":
        buyers = buyers.filter(status=status)

    data = [{
        "Company": b.companyName or "",
        "Code": b.buyerCode or "",
        "Contact": b.contactPerson or "",
        "Phone": b.phone or "",
        "Country": b.country or "",
        "Status": b.get_status_display(),
        "Tier": b.get_tier_display()
    } for b in buyers]

    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name="Buyers Report")
        workbook = writer.book
        worksheet = writer.sheets["Buyers Report"]

        header_format = workbook.add_format({
            "bold": True,
            "text_wrap": True,
            "valign": "top",
            "fg_color": "#1F703A",
            "font_color": "white",
            "border": 1
        })

        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.set_column(col_num, col_num, 20)

        worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)

    output.seek(0)
    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = "attachment; filename=buyers_report.xlsx"
    return response



@login_required
def finance_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")
    selected_product = request.GET.get("product", "all")
    sort_by = request.GET.get("sort", "-date")

    valid_sort_fields = [
        "entry_type", "payee_or_client", "amount", "date",
        "-entry_type", "-payee_or_client", "-amount", "-date"
    ]
    if sort_by not in valid_sort_fields:
        sort_by = "-date"

    merged_entries = []

    # base querysets (so product/type filters can work without dates)
    incomes = Income.objects.all()
    expenses = Expense.objects.all()
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    # optional date filters
    if start_date and end_date:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
        incomes = incomes.filter(date__range=(start, end))
        expenses = expenses.filter(date__range=(start, end))
        assets = assets.filter(purchase_date__range=(start, end))
        liabilities = liabilities.filter(due_date__range=(start, end))

    # optional product filter
    if selected_product != "all":
        incomes = incomes.filter(project_id=selected_product)
        expenses = expenses.filter(project_id=selected_product)
        assets = assets.filter(project_id=selected_product)
        liabilities = liabilities.filter(project_id=selected_product)

    # build only if any filter is applied (date, product, or type != all)
    if (start_date and end_date) or (report_type != "all") or (selected_product != "all"):
        if report_type in ["all", "income"]:
            for i in incomes:
                merged_entries.append({
                    "entry_type": "income",
                    "payee_or_client": i.client or "N/A",
                    "amount": i.amount,
                    "date": i.date,
                    "status": "Recorded"
                })

        if report_type in ["all", "expense"]:
            for e in expenses:
                merged_entries.append({
                    "entry_type": "expense",
                    "payee_or_client": e.category.name if e.category else "N/A",
                    "amount": e.amount,
                    "date": e.date,
                    "status": "Paid"
                })

        if report_type in ["all", "asset"]:
            for a in assets:
                merged_entries.append({
                    "entry_type": "asset",
                    "payee_or_client": a.name,
                    "amount": a.current_value,
                    "date": a.purchase_date,
                    "status": "Active"
                })

        if report_type in ["all", "liability"]:
            for l in liabilities:
                merged_entries.append({
                    "entry_type": "liability",
                    "payee_or_client": l.name,
                    "amount": l.amount,
                    "date": l.due_date,
                    "status": "Pending"
                })

        merged_entries.sort(key=lambda x: x[sort_by.lstrip('-')], reverse=sort_by.startswith('-'))

    paginator = Paginator(merged_entries, 25)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    products = Product.objects.all()

    context = {
        "page_obj": page_obj if ((start_date and end_date) or (report_type != "all") or (selected_product != "all")) else None,
        "start_date": start_date,
        "end_date": end_date,
        "report_type": report_type,
        "products": products,
        "selected_product": selected_product,
    }

    return render(request, "finance_report.html", context)


def get_finance_data(start_date, end_date, report_type):
    data = []

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None

    # Payments
    if report_type in ["all", "payment"]:
        q = Payment.objects.all()
        if start and end:
            q = q.filter(payment_date__range=(start, end))
        for p in q:
            data.append({
                "Type": "Payment",
                "Name": p.payee_name,
                "Date": p.payment_date,
                "Status": p.status,
                "Amount": float(p.amount)
            })

    # Expenses
    if report_type in ["all", "expense"]:
        q = Expense.objects.all()
        if start and end:
            q = q.filter(date__range=(start, end))
        for e in q:
            data.append({
                "Type": "Expense",
                "Name": e.project or "N/A",
                "Date": e.date,
                "Status": "Completed",
                "Amount": float(e.amount)
            })

    # Revenues
    if report_type in ["all", "revenue"]:
        q = Revenue.objects.all()
        if start and end:
            q = q.filter(date__range=(start, end))
        for r in q:
            data.append({
                "Type": "Revenue",
                "Name": r.client or "N/A",
                "Date": r.date,
                "Status": "Added",
                "Amount": float(r.amount)
            })

    return data




@login_required
def export_finance_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    data = get_finance_data(start_date, end_date, report_type)
    df = pd.DataFrame(data)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name="Finance Report")
        workbook = writer.book
        worksheet = writer.sheets["Finance Report"]

        header_format = workbook.add_format({
            "bold": True,
            "text_wrap": True,
            "valign": "top",
            "fg_color": "#1F703A",  # green
            "font_color": "white",
            "border": 1
        })

        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.set_column(col_num, col_num, 20)

        worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)

    output.seek(0)
    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = "attachment; filename=finance_report.xlsx"
    return response



@login_required
def export_finance_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    data = [["Type", "Payee/Client", "Date", "Status", "Amount"]]

    if report_type in ["payment", "all"]:
        payments = Payment.objects.all()
        if start_date and end_date:
            payments = payments.filter(payment_date__range=[start_date, end_date])
        for p in payments:
            data.append([
                "Payment",
                p.payee_name,
                str(p.payment_date),
                p.get_status_display(),
                str(p.amount)
            ])

    if report_type in ["revenue", "all"]:
        revenues = Revenue.objects.all()
        if start_date and end_date:
            revenues = revenues.filter(date__range=[start_date, end_date])
        for r in revenues:
            data.append([
                "Revenue",
                r.client or "N/A",
                str(r.date),
                "Completed",
                str(r.amount)
            ])

    if report_type in ["expense", "all"]:
        expenses = Expense.objects.all()
        if start_date and end_date:
            expenses = expenses.filter(date__range=[start_date, end_date])
        for e in expenses:
            data.append([
                "Expense",
                e.project or "N/A",
                str(e.date),
                "Completed",
                str(e.amount)
            ])

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Title
    elements.append(Paragraph("Finance Report", styles["Title"]))
    elements.append(Spacer(1, 12))
    # Logo
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))




    # Table style
    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response['Content-Disposition'] = 'inline; filename="finance_report.pdf"'  # opens in new tab
    return response

# warehouse/views.py (continued)


@login_required
def inventory_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "")

    entries = []

    # allow selecting type without forcing dates
    if report_type:
        deliveries = Delivery.objects.none()
        receipts = WarehouseReceipt.objects.none()

        if report_type in ["delivery", "all"]:
            deliveries = Delivery.objects.select_related("farmer", "amco", "warehouse")
            if start_date and end_date:
                deliveries = deliveries.filter(date_delivered__range=[start_date, end_date])

        if report_type in ["receipt", "all"]:
            receipts = WarehouseReceipt.objects.select_related("warehouse", "amco")
            if start_date and end_date:
                receipts = receipts.filter(receipt_date__range=[start_date, end_date])

        for d in deliveries:
            entries.append({
                "entry_type": "Delivery",
                "payee_or_client": f"{d.farmer.firstName} {d.farmer.lastName}",
                "date": d.date_delivered,
                "status": d.grade,
                "amount": f"{d.weight_kg} kg",
                "warehouse": d.warehouse.name
            })

        for r in receipts:
            entries.append({
                "entry_type": "Warehouse Receipt",
                "payee_or_client": r.warehouse.name,
                "date": r.receipt_date,
                "status": "QR Issued",
                "amount": f"{r.total_volume_kg} kg",
                "warehouse": r.warehouse.name
            })

        entries = sorted(entries, key=lambda x: x["date"], reverse=True)

    paginator = Paginator(entries, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "start_date": start_date,
        "end_date": end_date,
        "report_type": report_type
    }
    return render(request, "inventory_report.html", context)



@login_required
def export_inventory_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    deliveries = Delivery.objects.none()
    receipts = WarehouseReceipt.objects.none()

    if report_type in ["delivery", "all"]:
        deliveries = Delivery.objects.select_related("farmer", "warehouse")
        if start_date and end_date:
            deliveries = deliveries.filter(date_delivered__range=[start_date, end_date])

    if report_type in ["receipt", "all"]:
        receipts = WarehouseReceipt.objects.select_related("amco", "warehouse")
        if start_date and end_date:
            receipts = receipts.filter(receipt_date__range=[start_date, end_date])

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Inventory Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    data = [["Type", "Party", "Date", "Warehouse", "Amount (kg)"]]

    for d in deliveries:
        data.append([
            "Delivery",
            f"{d.farmer.firstName} {d.farmer.lastName}",
            d.date_delivered.strftime("%Y-%m-%d"),
            d.warehouse.name,
            d.weight_kg
        ])
    for r in receipts:
        data.append([
            "Receipt",
            r.amco.name,
            r.receipt_date.strftime("%Y-%m-%d"),
            r.warehouse.name,
            r.total_volume_kg
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return HttpResponse(buffer, content_type="application/pdf")

@login_required
def export_inventory_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    deliveries = Delivery.objects.none()
    receipts = WarehouseReceipt.objects.none()

    if report_type in ["delivery", "all"]:
        deliveries = Delivery.objects.select_related("farmer", "warehouse")
        if start_date and end_date:
            deliveries = deliveries.filter(date_delivered__range=[start_date, end_date])

    if report_type in ["receipt", "all"]:
        receipts = WarehouseReceipt.objects.select_related("amco", "warehouse")
        if start_date and end_date:
            receipts = receipts.filter(receipt_date__range=[start_date, end_date])

    output = io.BytesIO()
    writer = pd.ExcelWriter(output, engine='xlsxwriter')

    rows = []
    for d in deliveries:
        rows.append({
            "Type": "Delivery",
            "Party": f"{d.farmer.firstName} {d.farmer.lastName}",
            "Date": d.date_delivered.strftime("%Y-%m-%d"),
            "Warehouse": d.warehouse.name,
            "Amount (kg)": d.weight_kg
        })
    for r in receipts:
        rows.append({
            "Type": "Receipt",
            "Party": r.amco.name,
            "Date": r.receipt_date.strftime("%Y-%m-%d"),
            "Warehouse": r.warehouse.name,
            "Amount (kg)": r.total_volume_kg
        })

    df = pd.DataFrame(rows)
    df.to_excel(writer, index=False, sheet_name="Inventory Report")
    writer.close()
    output.seek(0)
    return HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@login_required
def sales_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    entries = []

    # Orders (allow type-only filtering)
    if report_type in ["order", "all"]:
        orders = Order.objects.all()
        if start_date and end_date:
            orders = orders.filter(orderDate__range=[start_date, end_date])
        for o in orders:
            entries.append({
                "entry_type": "Order",
                "payee_or_client": o.buyer.companyName,
                "date": o.orderDate,
                "status": o.status,
                "amount": o.totalAmount
            })

    # Shipments (allow type-only filtering)
    if report_type in ["shipment", "all"]:
        shipments = Shipment.objects.select_related("order", "order__buyer").all()
        if start_date and end_date:
            shipments = shipments.filter(departureDate__range=[start_date, end_date])
        for s in shipments:
            entries.append({
                "entry_type": "Shipment",
                "payee_or_client": s.order.buyer.companyName,
                "date": s.departureDate,
                "status": s.status,
                "amount": "-"
            })

    if (start_date and end_date) or (report_type != "all"):
        entries = sorted(entries, key=lambda x: x["date"], reverse=True)
        paginator = Paginator(entries, 20)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)
    else:
        page_obj = None  # No filters applied yet

    return render(request, "sales_report.html", {
        "page_obj": page_obj,
        "start_date": start_date,
        "end_date": end_date,
        "report_type": report_type
    })


@login_required
def export_sales_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    entries = []
    if report_type in ["order", "all"]:
        orders = Order.objects.all()
        if start_date and end_date:
            orders = orders.filter(orderDate__range=[start_date, end_date])
        for o in orders:
            entries.append({
                "Type": "Order",
                "Client": o.buyer.companyName,
                "Date": o.orderDate,
                "Status": o.status,
                "Amount": o.totalAmount
            })

    if report_type in ["shipment", "all"]:
        shipments = Shipment.objects.select_related("order", "order__buyer").all()
        if start_date and end_date:
            shipments = shipments.filter(departureDate__range=[start_date, end_date])
        for s in shipments:
            entries.append({
                "Type": "Shipment",
                "Client": s.order.buyer.companyName,
                "Date": s.departureDate,
                "Status": s.status,
                "Amount": "-"
            })

    df = pd.DataFrame(entries)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='SalesReport')
        workbook = writer.book
        worksheet = writer.sheets['SalesReport']
        header_format = workbook.add_format({
            'bold': True, 'text_wrap': True, 'valign': 'top',
            'fg_color': '#047857', 'font_color': 'white', 'border': 1
        })
        for col_num, value in enumerate(df.columns):
            worksheet.write(0, col_num, value, header_format)
    buffer.seek(0)

    return HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@login_required
def export_sales_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    report_type = request.GET.get("type", "all")

    entries = []
    if report_type in ["order", "all"]:
        orders = Order.objects.all()
        if start_date and end_date:
            orders = orders.filter(orderDate__range=[start_date, end_date])
        for o in orders:
            entries.append(["Order", o.buyer.companyName, str(o.orderDate), o.status, str(o.totalAmount)])

    if report_type in ["shipment", "all"]:
        shipments = Shipment.objects.select_related("order", "order__buyer").all()
        if start_date and end_date:
            shipments = shipments.filter(departureDate__range=[start_date, end_date])
        for s in shipments:
            entries.append(["Shipment", s.order.buyer.companyName, str(s.departureDate), s.status, "-"])

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)

    elements.append(Paragraph("Sales Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    table_data = [["Type", "Client", "Date", "Status", "Amount"]] + entries
    table = Table(table_data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type="application/pdf")

from django.db.models import Sum
from django.utils.timezone import datetime
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from products.models import Product
from finance.models import Income, Expense
import os, io
from django.conf import settings
from django.http import HttpResponse
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import xlsxwriter
from .models import ProfitLossAdjustment
from .forms import ProfitLossForm
import json
from decimal import Decimal, InvalidOperation

@login_required
def profit_and_loss_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    selected_product = request.GET.get("product", "all")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None

    # Filter data
    incomes = Income.objects.all()
    expenses = Expense.objects.all()

    if start and end:
        incomes = incomes.filter(date__range=(start, end))
        expenses = expenses.filter(date__range=(start, end))
    elif not start and not end and request.GET.get("export_format"):  # Check for export without date range
        context = {
            "error_message": "Please filter by date range to generate a report.",
        }
        return render(request, "profit_and_loss_report.html", context)

    if selected_product != "all":
        incomes = incomes.filter(project_id=selected_product)
        expenses = expenses.filter(project_id=selected_product)

    # Define categories
    income_cats = ["Sales", "Commission Received", "Interest Received", "Service Fee Received", "Rent Received"]
    cogs_cats = ["Purchases", "Carriage Inward"]
    sga_cats = ["Salaries", "Rates", "Advertisement", "Wages", "Insurance", "Depreciation", "Bad Debt", "Rent", "Interest on Loan", "Carriage Outward"]
    tax_cats = ["Tax Expense"]

    # Initial totals from database
    revenue_dict = {cat: incomes.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in income_cats}
    cogs_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in cogs_cats}
    sga_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in sga_cats}
    tax_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in tax_cats}
    excluded_cats = cogs_cats + sga_cats + tax_cats
    other_expenses_qs = expenses.exclude(category__name__in=[cat.lower() for cat in excluded_cats])
    other_cats = list(other_expenses_qs.values('category__name').distinct().values_list('category__name', flat=True))
    other_dict = {cat: other_expenses_qs.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in other_cats}

    # Override with adjusted values if they exist
    adjustments = ProfitLossAdjustment.objects.all()
    for adj in adjustments:
        try:
            amount = float(adj.amount)
            print(f"Applying adjustment: {adj.category}, {amount}, {adj.group}")  # Debug log
            if adj.group.lower() == 'revenue' and any(adj.category.lower() == c.lower() for c in revenue_dict):
                for cat in revenue_dict:
                    if cat.lower() == adj.category.lower():
                        revenue_dict[cat] = amount
                        break
            elif adj.group.lower() == 'cogs' and any(adj.category.lower() == c.lower() for c in cogs_dict):
                for cat in cogs_dict:
                    if cat.lower() == adj.category.lower():
                        cogs_dict[cat] = amount
                        break
            elif adj.group.lower() == 'sga' and any(adj.category.lower() == c.lower() for c in sga_dict):
                for cat in sga_dict:
                    if cat.lower() == adj.category.lower():
                        sga_dict[cat] = amount
                        break
            elif adj.group.lower() == 'other' and any(adj.category.lower() == c.lower() for c in other_dict):
                for cat in other_dict:
                    if cat.lower() == adj.category.lower():
                        other_dict[cat] = amount
                        break
            elif adj.group.lower() == 'taxes' and any(adj.category.lower() == c.lower() for c in tax_dict):
                for cat in tax_dict:
                    if cat.lower() == adj.category.lower():
                        tax_dict[cat] = amount
                        break
        except (InvalidOperation, ValueError) as e:
            print(f"Skipping invalid adjustment for {adj.category}: {e}")  # Log invalid entries

    # Recalculate totals
    total_revenue = sum(revenue_dict.values())
    total_cogs = sum(cogs_dict.values())
    total_sga = sum(sga_dict.values())
    total_other = sum(other_dict.values())
    total_taxes = sum(tax_dict.values())
    total_payments = total_cogs + total_sga + total_other + total_taxes
    net_profit = total_revenue - total_payments

    # Chart data (simple monthly net profit trend)
    chart_data = {
        "labels": [],
        "data": [],
    }
    if start and end:
        monthly_data = (
            incomes.extra(select={'month': "strftime('%%Y-%%m', date)"})
            .values('month')
            .annotate(total_income=Sum('amount'))
            .order_by('month')
        )
        monthly_expenses = (
            expenses.extra(select={'month': "strftime('%%Y-%%m', date)"})
            .values('month')
            .annotate(total_expense=Sum('amount'))
            .order_by('month')
        )

        month_map = {item['month']: item['total_income'] for item in monthly_data}
        for item in monthly_expenses:
            month_map[item['month'] ] = month_map.get(item['month'], 0) - item['total_expense']

        chart_data["labels"] = list(month_map.keys())
        chart_data["data"] = [float(x) for x in list(month_map.values())]  # Ensure numbers are floats

    if request.method == 'POST':
        # Clear existing adjustments
        ProfitLossAdjustment.objects.all().delete()

        # Save new adjustments using form validation (improved parsing)
        for key, value in request.POST.items():
            if key.startswith('amount_'):
                parts = key.split('_')
                if len(parts) >= 3:
                    group = parts[1]
                    cat_slug = '_'.join(parts[2:])
                    cat = cat_slug.replace('-', ' ').title()  # Unslugify: replace - with space and title case
                    try:
                        amount = Decimal(value.strip() or '0.00')
                        ProfitLossAdjustment.objects.create(
                            category=cat,
                            amount=amount,
                            group=group
                        )
                        print(f"Saved adjustment: {cat}, {amount}, {group}")  # Debug log
                    except (ValueError, InvalidOperation) as e:
                        print(f"Failed to save {cat}: {e}")  # Log failed saves

        # Redirect to refresh with updated data
        return redirect(request.path + '?' + request.GET.urlencode())

    context = {
        "start_date": start_date,
        "end_date": end_date,
        "products": Product.objects.all(),
        "selected_product": selected_product,
        "revenue_dict": revenue_dict,
        "cogs_dict": cogs_dict,
        "sga_dict": sga_dict,
        "other_dict": other_dict,
        "tax_dict": tax_dict,
        "totals": {
            "revenue": total_revenue,
            "cogs": total_cogs,
            "sga": total_sga,
            "other_expenses": total_other,
            "taxes": total_taxes,
            "total_payments": total_payments,
            "net_profit": net_profit,
        },
        "chart_data_json": json.dumps(chart_data),  # Pass as JSON string
        "error_message": None,  # Initialize error message
    }
    if not start and not end and request.GET.get("export_format"):  # Fallback for exports without date range
        context["error_message"] = "Please filter by date range to generate a report."
    return render(request, "profit_and_loss_report.html", context)

@login_required
def export_profit_loss_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    selected_product = request.GET.get("product", "all")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None
    if not start or not end:
        return redirect(
            f"{reverse('reports:profit_and_loss_report')}?error_message=Please+filter+by+date+range+to+generate+a+report.")

    # Filter data
    incomes = Income.objects.all()
    expenses = Expense.objects.all()

    if start and end:
        incomes = incomes.filter(date__range=(start, end))
        expenses = expenses.filter(date__range=(start, end))

    if selected_product != "all":
        incomes = incomes.filter(project_id=selected_product)
        expenses = expenses.filter(project_id=selected_product)

    # Define categories
    income_cats = ["Sales", "Commission Received", "Interest Received", "Service Fee Received", "Rent Received"]
    cogs_cats = ["Purchases", "Carriage Inward"]
    sga_cats = ["Salaries", "Rates", "Advertisement", "Wages", "Insurance", "Depreciation", "Bad Debt", "Rent", "Interest on Loan", "Carriage Outward"]
    tax_cats = ["Tax Expense"]

    # Initial totals from database
    revenue_dict = {cat: incomes.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in income_cats}
    cogs_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in cogs_cats}
    sga_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in sga_cats}
    tax_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in tax_cats}
    excluded_cats = cogs_cats + sga_cats + tax_cats
    other_expenses_qs = expenses.exclude(category__name__in=[cat.lower() for cat in excluded_cats])
    other_cats = other_expenses_qs.values('category__name').distinct().values_list('category__name', flat=True)
    other_dict = {cat: other_expenses_qs.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in other_cats}

    # Override with adjusted values
    adjustments = ProfitLossAdjustment.objects.all()
    for adj in adjustments:
        if adj.group == 'revenue' and adj.category in revenue_dict:
            revenue_dict[adj.category] = float(adj.amount)
        elif adj.group == 'cogs' and adj.category in cogs_dict:
            cogs_dict[adj.category] = float(adj.amount)
        elif adj.group == 'sga' and adj.category in sga_dict:
            sga_dict[adj.category] = float(adj.amount)
        elif adj.group == 'other' and adj.category in other_dict:
            other_dict[adj.category] = float(adj.amount)
        elif adj.group == 'taxes' and adj.category in tax_dict:
            tax_dict[adj.category] = float(adj.amount)

    # Recalculate totals
    total_revenue = sum(revenue_dict.values())
    total_cogs = sum(cogs_dict.values())
    total_sga = sum(sga_dict.values())
    total_other = sum(other_dict.values())
    total_taxes = sum(tax_dict.values())
    total_payments = total_cogs + total_sga + total_other + total_taxes
    net_profit = total_revenue - total_payments

    # Prepare structured rows for Excel
    rows = [["Description", "Amount (TZS)"]]

    # Revenues
    rows.append(["Revenues", ""])
    for cat, val in revenue_dict.items():
        rows.append([cat, val])
    rows.append(["Total Revenues", total_revenue])

    # COGS
    rows.append(["Cost of Goods Sold (COGS)", ""])
    for cat, val in cogs_dict.items():
        rows.append([cat, val])
    rows.append(["Total COGS", total_cogs])

    # SG&A
    rows.append(["Selling, General & Admin (SG&A)", ""])
    for cat, val in sga_dict.items():
        rows.append([cat, val])
    rows.append(["Total SG&A", total_sga])

    # Other Expenses
    rows.append(["Other Expenses", ""])
    if other_dict:
        for cat, val in other_dict.items():
            rows.append([cat, val])
    else:
        rows.append(["No other expenses", 0])
    rows.append(["Total Other Expenses", total_other])

    # Taxes
    rows.append(["Taxes", ""])
    for cat, val in tax_dict.items():
        rows.append([cat, val])
    rows.append(["Total Taxes", total_taxes])

    # Total Payments
    rows.append(["Total Payments", total_payments])

    # Net Profit
    rows.append(["Net Profit", net_profit])

    # === Generate Excel ===
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("P&L Report")

    # Define formats
    header_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#047857",
        "align": "center", "valign": "vcenter", "border": 1
    })
    section_format = workbook.add_format({
        "bold": True, "bg_color": "#F3F4F6", "align": "left", "border": 1
    })
    total_format = workbook.add_format({
        "bold": True, "bg_color": "#D1FAE5", "align": "left", "border": 1
    })
    grand_total_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#047857", "align": "left", "border": 1
    })
    currency_format = workbook.add_format({
        "num_format": "#,##0.00", "align": "right", "border": 1
    })
    text_format = workbook.add_format({"align": "left", "border": 1})

    # Write rows
    for row_num, row in enumerate(rows):
        for col_num, value in enumerate(row):
            if row_num == 0:
                worksheet.write(row_num, col_num, value, header_format)
            else:
                if value == "" and isinstance(row[0], str) and row[0].endswith("s)"):
                    worksheet.write(row_num, col_num, value, section_format)
                elif "Total" in str(row[0]) or "Net Profit" in str(row[0]):
                    fmt = grand_total_format if "Net Profit" in str(row[0]) else total_format
                    worksheet.write(row_num, col_num, value, fmt if col_num == 0 else currency_format)
                else:
                    worksheet.write(row_num, col_num, value, text_format if col_num == 0 else currency_format)

    # Adjust column widths
    worksheet.set_column(0, 0, 40)
    worksheet.set_column(1, 1, 20)

    workbook.close()
    output.seek(0)

    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="profit_loss_report.xlsx"'
    return response

@login_required
def export_profit_loss_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    selected_product = request.GET.get("product", "all")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None
    if not start or not end:
        return redirect(
            f"{reverse('reports:profit_and_loss_report')}?error_message=Please+filter+by+date+range+to+generate+a+report.")

    # Filter data
    incomes = Income.objects.all()
    expenses = Expense.objects.all()

    if start and end:
        incomes = incomes.filter(date__range=(start, end))
        expenses = expenses.filter(date__range=(start, end))

    if selected_product != "all":
        incomes = incomes.filter(project_id=selected_product)
        expenses = expenses.filter(project_id=selected_product)

    # Define categories
    income_cats = ["Sales", "Commission Received", "Interest Received", "Service Fee Received", "Rent Received"]
    cogs_cats = ["Purchases", "Carriage Inward"]
    sga_cats = ["Salaries", "Rates", "Advertisement", "Wages", "Insurance", "Depreciation", "Bad Debt", "Rent", "Interest on Loan", "Carriage Outward"]
    tax_cats = ["Tax Expense"]

    # Initial totals from database
    revenue_dict = {cat: incomes.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in income_cats}
    cogs_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in cogs_cats}
    sga_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in sga_cats}
    tax_dict = {cat: expenses.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in tax_cats}
    excluded_cats = cogs_cats + sga_cats + tax_cats
    other_expenses_qs = expenses.exclude(category__name__in=[cat.lower() for cat in excluded_cats])
    other_cats = other_expenses_qs.values('category__name').distinct().values_list('category__name', flat=True)
    other_dict = {cat: other_expenses_qs.filter(category__name__iexact=cat).aggregate(Sum("amount"))['amount__sum'] or 0 for cat in other_cats}

    # Override with adjusted values
    adjustments = ProfitLossAdjustment.objects.all()
    for adj in adjustments:
        if adj.group == 'revenue' and adj.category in revenue_dict:
            revenue_dict[adj.category] = float(adj.amount)
        elif adj.group == 'cogs' and adj.category in cogs_dict:
            cogs_dict[adj.category] = float(adj.amount)
        elif adj.group == 'sga' and adj.category in sga_dict:
            sga_dict[adj.category] = float(adj.amount)
        elif adj.group == 'other' and adj.category in other_dict:
            other_dict[adj.category] = float(adj.amount)
        elif adj.group == 'taxes' and adj.category in tax_dict:
            tax_dict[adj.category] = float(adj.amount)

    # Recalculate totals
    total_revenue = sum(revenue_dict.values())
    total_cogs = sum(cogs_dict.values())
    total_sga = sum(sga_dict.values())
    total_other = sum(other_dict.values())
    total_taxes = sum(tax_dict.values())
    total_payments = total_cogs + total_sga + total_other + total_taxes
    net_profit = total_revenue - total_payments

    # Build data table
    data = [["Description", "Amount (TZS)"]]

    # Revenues
    data.append(["Revenues", ""])
    for cat, val in revenue_dict.items():
        data.append([cat, f"{val:,.2f}"])
    data.append(["Total Revenues", f"{total_revenue:,.2f}"])

    # COGS
    data.append(["Cost of Goods Sold (COGS)", ""])
    for cat, val in cogs_dict.items():
        data.append([cat, f"{val:,.2f}"])
    data.append(["Total COGS", f"{total_cogs:,.2f}"])

    # SG&A
    data.append(["Selling, General & Admin (SG&A)", ""])
    for cat, val in sga_dict.items():
        data.append([cat, f"{val:,.2f}"])
    data.append(["Total SG&A", f"{total_sga:,.2f}"])

    # Other Expenses
    data.append(["Other Expenses", ""])
    if other_dict:
        for cat, val in other_dict.items():
            data.append([cat, f"{val:,.2f}"])
    else:
        data.append(["No other expenses", "0.00"])
    data.append(["Total Other Expenses", f"{total_other:,.2f}"])

    # Taxes
    data.append(["Taxes", ""])
    for cat, val in tax_dict.items():
        data.append([cat, f"{val:,.2f}"])
    data.append(["Total Taxes", f"{total_taxes:,.2f}"])

    # Total Payments
    data.append(["Total Payments", f"{total_payments:,.2f}"])

    # Net Profit
    data.append(["Net Profit", f"{net_profit:,.2f}"])

    # Generate PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Logo
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    # Title
    elements.append(Paragraph("Profit & Loss Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Table
    table = Table(data, colWidths=[350, 120])
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ])

    # Highlight total rows
    for idx, row in enumerate(data):
        if "Total" in row[0] or "Net Profit" in row[0]:
            if "Net Profit" in row[0]:
                style.add("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#047857"))
                style.add("TEXTCOLOR", (0, idx), (-1, idx), colors.white)
            else:
                style.add("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#d1fae5"))

    table.setStyle(style)
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type="application/pdf")







import io, os
from datetime import datetime
from django.db.models import Sum, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.conf import settings
from django.contrib.auth.decorators import login_required
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet


from products.models import Product


@login_required
def balance_sheet_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None

    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if end:
        assets = assets.filter(purchase_date__lte=end)
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__lte=end)

    # Define specific categories
    current_asset_cats = ["Inventory", "Trade Receivables", "Bank", "Cash / Cash in Hand", "Prepaid Expenses", "Accrued Income"]
    non_current_asset_cats = ["Premise", "Furniture", "Equipment", "Motor Vehicle", "Fixture", "Investment"]
    current_liab_cats = ["Bank Overdraft", "Prepaid Income", "Trade Payable", "Accrued Expenses", "Tax Expense"]
    non_current_liab_cats = ["Loan"]

    # Compute sums per category
    current_assets_dict = {cat: assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0 for cat in current_asset_cats}
    non_current_assets_dict = {cat: assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0 for cat in non_current_asset_cats}
    current_liabilities_dict = {cat: liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0 for cat in current_liab_cats}
    non_current_liabilities_dict = {cat: liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0 for cat in non_current_liab_cats}

    # Compute totals
    totals = {
        "current_assets": sum(current_assets_dict.values()),
        "non_current_assets": sum(non_current_assets_dict.values()),
        "current_liabilities": sum(current_liabilities_dict.values()),
        "non_current_liabilities": sum(non_current_liabilities_dict.values()),
    }
    totals["total_assets"] = totals["current_assets"] + totals["non_current_assets"]
    totals["total_liabilities"] = totals["current_liabilities"] + totals["non_current_liabilities"]
    totals["equity"] = totals["total_assets"] - totals["total_liabilities"]

    context = {
        "start_date": start_date,
        "end_date": end_date,
        "current_assets_dict": current_assets_dict,
        "non_current_assets_dict": non_current_assets_dict,
        "current_liabilities_dict": current_liabilities_dict,
        "non_current_liabilities_dict": non_current_liabilities_dict,
        "totals": totals,
    }
    return render(request, "balance_sheet_report.html", context)

@login_required
def export_balance_sheet_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date and start_date != "None" else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date and end_date != "None" else None

    # Query data
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if end:
        assets = assets.filter(purchase_date__lte=end)
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__lte=end)

    # Define specific categories
    current_asset_cats = ["Inventory", "Trade Receivables", "Bank", "Cash / Cash in Hand", "Prepaid Expenses", "Accrued Income"]
    non_current_asset_cats = ["Premise", "Furniture", "Equipment", "Motor Vehicle", "Fixture", "Investment"]
    current_liab_cats = ["Bank Overdraft", "Prepaid Income", "Trade Payable", "Accrued Expenses", "Tax Expense"]
    non_current_liab_cats = ["Loan"]

    # Compute totals
    total_current_assets = 0
    total_non_current_assets = 0
    total_current_liabilities = 0
    total_non_current_liabilities = 0

    # === Build data table matching your UI ===
    data = [["Description", "Amount (TZS)"]]

    # --- Non-Current Assets
    data.append(["Non-Current Assets", ""])
    for cat in non_current_asset_cats:
        cat_sum = assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0
        data.append([cat, f"{cat_sum:,.2f}"])
        total_non_current_assets += cat_sum
    data.append(["Total Non-Current Assets", f"{total_non_current_assets:,.2f}"])

    # --- Current Assets
    data.append(["Current Assets", ""])
    for cat in current_asset_cats:
        cat_sum = assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0
        data.append([cat, f"{cat_sum:,.2f}"])
        total_current_assets += cat_sum
    data.append(["Total Current Assets", f"{total_current_assets:,.2f}"])

    # --- Total Assets
    total_assets = total_current_assets + total_non_current_assets
    data.append(["TOTAL ASSETS", f"{total_assets:,.2f}"])

    # --- Equity
    total_liabilities = total_current_liabilities + total_non_current_liabilities
    total_equity = total_assets - total_liabilities
    data.append(["Equity", f"{total_equity:,.2f}"])

    # --- Non-Current Liabilities
    data.append(["Non-Current Liabilities", ""])
    for cat in non_current_liab_cats:
        cat_sum = liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0
        data.append([cat, f"{cat_sum:,.2f}"])
        total_non_current_liabilities += cat_sum
    data.append(["Total Non-Current Liabilities", f"{total_non_current_liabilities:,.2f}"])

    # --- Current Liabilities
    data.append(["Current Liabilities", ""])
    for cat in current_liab_cats:
        cat_sum = liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0
        data.append([cat, f"{cat_sum:,.2f}"])
        total_current_liabilities += cat_sum
    data.append(["Total Current Liabilities", f"{total_current_liabilities:,.2f}"])

    # --- Total Liabilities
    total_liabilities = total_current_liabilities + total_non_current_liabilities
    data.append(["TOTAL LIABILITIES", f"{total_liabilities:,.2f}"])

    # --- Final Line
    data.append(["TOTAL EQUITY + LIABILITIES", f"{total_assets:,.2f}"])

    # === Generate PDF ===
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Logo
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=120, height=40)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 12))

    # Title
    elements.append(Paragraph("Balance Sheet Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Table
    table = Table(data, colWidths=[350, 120])
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),  # header
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ])

    # Highlight total rows
    for idx, row in enumerate(data):
        if "TOTAL" in row[0].upper():
            if "EQUITY + LIABILITIES" in row[0].upper():
                style.add("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#047857"))
                style.add("TEXTCOLOR", (0, idx), (-1, idx), colors.white)
            else:
                style.add("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#d1fae5"))

    table.setStyle(style)
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type="application/pdf")

@login_required
def export_balance_sheet_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date and start_date != "None" else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date and end_date != "None" else None

    # Query data
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if end:
        assets = assets.filter(purchase_date__lte=end)
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__lte=end)

    # Define specific categories
    current_asset_cats = ["Inventory", "Trade Receivables", "Bank", "Cash / Cash in Hand", "Prepaid Expenses", "Accrued Income"]
    non_current_asset_cats = ["Premise", "Furniture", "Equipment", "Motor Vehicle", "Fixture", "Investment"]
    current_liab_cats = ["Bank Overdraft", "Prepaid Income", "Trade Payable", "Accrued Expenses", "Tax Expense"]
    non_current_liab_cats = ["Loan"]

    # Compute totals
    total_current_assets = 0
    total_non_current_assets = 0
    total_current_liabilities = 0
    total_non_current_liabilities = 0

    # Prepare structured rows for Excel
    rows = []

    # Header
    rows.append(["Description", "Amount (TZS)"])

    # --- Non-Current Assets
    rows.append(["Non-Current Assets", ""])
    for cat in non_current_asset_cats:
        cat_sum = assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0
        rows.append([cat, cat_sum])
        total_non_current_assets += cat_sum
    rows.append(["Total Non-Current Assets", total_non_current_assets])

    # --- Current Assets
    rows.append(["Current Assets", ""])
    for cat in current_asset_cats:
        cat_sum = assets.filter(category__name__iexact=cat).aggregate(Sum("value"))["value__sum"] or 0
        rows.append([cat, cat_sum])
        total_current_assets += cat_sum
    rows.append(["Total Current Assets", total_current_assets])

    # --- Total Assets
    total_assets = total_current_assets + total_non_current_assets
    rows.append(["TOTAL ASSETS", total_assets])

    # --- Equity
    total_liabilities = total_current_liabilities + total_non_current_liabilities
    total_equity = total_assets - total_liabilities
    rows.append(["Equity", total_equity])

    # --- Non-Current Liabilities
    rows.append(["Non-Current Liabilities", ""])
    for cat in non_current_liab_cats:
        cat_sum = liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0
        rows.append([cat, cat_sum])
        total_non_current_liabilities += cat_sum
    rows.append(["Total Non-Current Liabilities", total_non_current_liabilities])

    # --- Current Liabilities
    rows.append(["Current Liabilities", ""])
    for cat in current_liab_cats:
        cat_sum = liabilities.filter(category__name__iexact=cat).aggregate(Sum("amount"))["amount__sum"] or 0
        rows.append([cat, cat_sum])
        total_current_liabilities += cat_sum
    rows.append(["Total Current Liabilities", total_current_liabilities])

    # --- Total Liabilities
    total_liabilities = total_current_liabilities + total_non_current_liabilities
    rows.append(["TOTAL LIABILITIES", total_liabilities])

    # --- Final Line
    rows.append(["TOTAL EQUITY + LIABILITIES", total_assets])

    # === Generate Excel ===
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("Balance Sheet")

    # Define formats
    header_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#047857",
        "align": "center", "valign": "vcenter", "border": 1
    })
    section_format = workbook.add_format({
        "bold": True, "bg_color": "#F3F4F6", "align": "left", "border": 1
    })
    total_format = workbook.add_format({
        "bold": True, "bg_color": "#D1FAE5", "align": "left", "border": 1
    })
    grand_total_format = workbook.add_format({
        "bold": True, "font_color": "white", "bg_color": "#047857", "align": "left", "border": 1
    })
    currency_format = workbook.add_format({
        "num_format": "#,##0.00", "align": "right", "border": 1
    })
    text_format = workbook.add_format({"align": "left", "border": 1})

    # Write rows
    for row_num, row in enumerate(rows):
        for col_num, value in enumerate(row):
            # Header
            if row_num == 0:
                worksheet.write(row_num, col_num, value, header_format)
            else:
                # Section Headers
                if value == "" and ("Assets" in str(row[0]) or "Liabilities" in str(row[0])):
                    worksheet.write(row_num, col_num, value, section_format)
                # Totals
                elif "TOTAL" in str(row[0]).upper():
                    fmt = grand_total_format if "EQUITY + LIABILITIES" in str(row[0]).upper() else total_format
                    worksheet.write(row_num, col_num, value, fmt if col_num == 0 else currency_format)
                # Normal row
                else:
                    worksheet.write(row_num, col_num, value, text_format if col_num == 0 else currency_format)

    # Adjust column widths
    worksheet.set_column(0, 0, 40)  # Description column
    worksheet.set_column(1, 1, 20)  # Amount column

    workbook.close()
    output.seek(0)

    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="balance_sheet_report.xlsx"'
    return response


# finance/views.py

import io, os
from datetime import datetime
from django.db.models import Sum, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet



@login_required
def financial_position_report(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None

    # --- Base QuerySets ---
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if start and end:
        assets = assets.filter(purchase_date__range=(start, end))
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__range=(start, end))

    # --- Group By Category ---
    current_assets = assets.filter(category__name__icontains="current")
    non_current_assets = assets.filter(category__name__icontains="non current")

    current_liabilities = liabilities.filter(category__name__icontains="current")
    non_current_liabilities = liabilities.filter(category__name__icontains="non current")

    # --- Compute Totals (Assets use value, Liabilities use amount) ---
    totals = {
        "current_assets": current_assets.aggregate(Sum("value"))["value__sum"] or 0,
        "non_current_assets": non_current_assets.aggregate(Sum("value"))["value__sum"] or 0,
        "current_liabilities": current_liabilities.aggregate(Sum("amount"))["amount__sum"] or 0,
        "non_current_liabilities": non_current_liabilities.aggregate(Sum("amount"))["amount__sum"] or 0,
    }
    totals["total_assets"] = totals["current_assets"] + totals["non_current_assets"]
    totals["total_liabilities"] = totals["current_liabilities"] + totals["non_current_liabilities"]
    totals["equity"] = totals["total_assets"] - totals["total_liabilities"]

    context = {
        "start_date": start_date,
        "end_date": end_date,
        "current_assets": current_assets,
        "non_current_assets": non_current_assets,
        "current_liabilities": current_liabilities,
        "non_current_liabilities": non_current_liabilities,
        "totals": totals,
    }
    return render(request, "financial_position_report.html", context)

@login_required
def export_financial_position_excel(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date and start_date != "None" else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date and end_date != "None" else None

    # Query models
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if start and end:
        assets = assets.filter(purchase_date__range=(start, end))
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__range=(start, end))

    # Categorization
    current_assets = assets.filter(category__name__icontains="current")
    non_current_assets = assets.filter(category__name__icontains="non current")
    current_liabilities = liabilities.filter(category__name__icontains="current")
    non_current_liabilities = liabilities.filter(category__name__icontains="non current")

    # Totals
    total_current_assets = sum(a.value for a in current_assets)
    total_non_current_assets = sum(a.value for a in non_current_assets)
    total_assets = total_current_assets + total_non_current_assets

    total_current_liabilities = sum(l.amount for l in current_liabilities)
    total_non_current_liabilities = sum(l.amount for l in non_current_liabilities)
    total_liabilities = total_current_liabilities + total_non_current_liabilities

    total_equity = total_assets - total_liabilities

    # Structure rows for Excel
    rows = [
        ["Description", "Amount (TZS)"],
        ["Non-Current Assets", ""],
    ]

    rows += [[a.category.name, a.value] for a in non_current_assets] or [["No non-current assets", 0]]
    rows.append(["Total Non-Current Assets", total_non_current_assets])

    rows.append(["Current Assets", ""])
    rows += [[a.category.name, a.value] for a in current_assets] or [["No current assets", 0]]
    rows.append(["Total Current Assets", total_current_assets])

    rows.append(["TOTAL ASSETS", total_assets])
    rows.append(["Equity", total_equity])

    rows.append(["Non-Current Liabilities", ""])
    rows += [[l.category.name, l.amount] for l in non_current_liabilities] or [["No non-current liabilities", 0]]
    rows.append(["Total Non-Current Liabilities", total_non_current_liabilities])

    rows.append(["Current Liabilities", ""])
    rows += [[l.category.name, l.amount] for l in current_liabilities] or [["No current liabilities", 0]]
    rows.append(["Total Current Liabilities", total_current_liabilities])

    rows.append(["TOTAL LIABILITIES", total_liabilities])
    rows.append(["TOTAL EQUITY + LIABILITIES", total_assets])

    # === Excel Generation ===
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet("Financial Position")

    # Formats
    header_format = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#047857", "align": "center", "border": 1})
    section_format = workbook.add_format({"bold": True, "bg_color": "#F3F4F6", "align": "left", "border": 1})
    total_format = workbook.add_format({"bold": True, "bg_color": "#D1FAE5", "align": "left", "border": 1})
    grand_total_format = workbook.add_format({"bold": True, "font_color": "white", "bg_color": "#047857", "align": "left", "border": 1})
    currency_format = workbook.add_format({"num_format": "#,##0.00", "align": "right", "border": 1})
    text_format = workbook.add_format({"align": "left", "border": 1})

    # Write rows dynamically
    for row_num, row in enumerate(rows):
        for col_num, value in enumerate(row):
            if row_num == 0:
                worksheet.write(row_num, col_num, value, header_format)
            elif "TOTAL" in str(row[0]).upper():
                fmt = grand_total_format if "EQUITY + LIABILITIES" in str(row[0]).upper() else total_format
                worksheet.write(row_num, col_num, value, fmt if col_num == 0 else currency_format)
            elif "Assets" in str(row[0]) or "Liabilities" in str(row[0]) and value == "":
                worksheet.write(row_num, col_num, value, section_format)
            else:
                worksheet.write(row_num, col_num, value, text_format if col_num == 0 else currency_format)

    worksheet.set_column(0, 0, 40)
    worksheet.set_column(1, 1, 20)

    workbook.close()
    output.seek(0)

    response = HttpResponse(output, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = 'attachment; filename="financial_position_report.xlsx"'
    return response




@login_required
def export_financial_position_pdf(request):
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    start = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date and start_date != "None" else None
    end = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date and end_date != "None" else None

    # Query models
    assets = Asset.objects.all()
    liabilities = Liability.objects.all()

    if start and end:
        assets = assets.filter(purchase_date__range=(start, end))
        if hasattr(Liability, "due_date"):
            liabilities = liabilities.filter(due_date__range=(start, end))

    # Categorization
    current_assets = assets.filter(category__name__icontains="current")
    non_current_assets = assets.filter(category__name__icontains="non current")
    current_liabilities = liabilities.filter(category__name__icontains="current")
    non_current_liabilities = liabilities.filter(category__name__icontains="non current")

    # Compute totals
    total_current_assets = sum(a.value for a in current_assets)
    total_non_current_assets = sum(a.value for a in non_current_assets)
    total_assets = total_current_assets + total_non_current_assets

    total_current_liabilities = sum(l.amount for l in current_liabilities)
    total_non_current_liabilities = sum(l.amount for l in non_current_liabilities)
    total_liabilities = total_current_liabilities + total_non_current_liabilities

    total_equity = total_assets - total_liabilities

    # Prepare data table
    data = [["Description", "Amount (TZS)"]]

    # --- Non-Current Assets
    data.append(["Non-Current Assets", ""])
    if non_current_assets.exists():
        for a in non_current_assets:
            data.append([a.category.name, f"{a.value:,.2f}"])
    else:
        data.append(["No non-current assets", "0.00"])
    data.append(["Total Non-Current Assets", f"{total_non_current_assets:,.2f}"])

    # --- Current Assets
    data.append(["Current Assets", ""])
    if current_assets.exists():
        for a in current_assets:
            data.append([a.category.name, f"{a.value:,.2f}"])
    else:
        data.append(["No current assets", "0.00"])
    data.append(["Total Current Assets", f"{total_current_assets:,.2f}"])

    # --- Total Assets
    data.append(["TOTAL ASSETS", f"{total_assets:,.2f}"])

    # --- Equity
    data.append(["Equity", f"{total_equity:,.2f}"])

    # --- Non-Current Liabilities
    data.append(["Non-Current Liabilities", ""])
    if non_current_liabilities.exists():
        for l in non_current_liabilities:
            data.append([l.category.name, f"{l.amount:,.2f}"])
    else:
        data.append(["No non-current liabilities", "0.00"])
    data.append(["Total Non-Current Liabilities", f"{total_non_current_liabilities:,.2f}"])

    # --- Current Liabilities
    data.append(["Current Liabilities", ""])
    if current_liabilities.exists():
        for l in current_liabilities:
            data.append([l.category.name, f"{l.amount:,.2f}"])
    else:
        data.append(["No current liabilities", "0.00"])
    data.append(["Total Current Liabilities", f"{total_current_liabilities:,.2f}"])

    # --- Total Liabilities
    data.append(["TOTAL LIABILITIES", f"{total_liabilities:,.2f}"])
    data.append(["TOTAL EQUITY + LIABILITIES", f"{total_assets:,.2f}"])

    # === Generate PDF ===
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Logo
    logo_path = os.path.join(settings.BASE_DIR, "static", "images", "pdf.png")
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=110, height=30)
        logo.hAlign = 'LEFT'
        elements.append(logo)
        elements.append(Spacer(1, 10))

    elements.append(Paragraph("Statement of Financial Position", styles["Title"]))
    elements.append(Spacer(1, 12))

    table = Table(data, colWidths=[300, 150])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type="application/pdf")

