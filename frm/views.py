# from/views.py (final fixed version)
from django.shortcuts import render
from .forms import FarmerCalculationForm
from django.utils import timezone
from django.utils.timezone import localtime
from django.conf import settings

def frm_calculator_view(request):
    form = FarmerCalculationForm(request.POST or None)
    result = {}

    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        full_kg = data['rcn_quantity_kg']
        waste_pct = data['waste_percentage']
        uplift_pct = data['uplift_percentage']

        semi_pct = 100 - waste_pct
        semi_kg = (semi_pct / 100) * full_kg

        # Total cost farmer gets = base + processing
        total_price_paid = (2000 * full_kg) + (550 * full_kg)  # i.e. 2550 per kg RCN
        semi_price = total_price_paid / semi_kg  # price per kg semi output

        semi_price_standard = total_price_paid / semi_kg
        semi_price_uplifted = semi_price_standard * (1 + uplift_pct / 100)

        # Rate paid to farmer per kg RCN
        rate_standard = semi_price * (semi_pct / 100)
        rate_uplifted = rate_standard * (1 + uplift_pct / 100)

        # Final values
        value_standard = rate_standard * full_kg
        value_uplifted = rate_uplifted * full_kg
        farmer_gain = value_uplifted - value_standard
        result = {
            'generated_at': localtime(timezone.now()).strftime('%Y-%m-%d %H:%M:%S'),
            'customer_name': data['farmer_name'],
            'rcn_quantity': full_kg,
            'waste_percentage': waste_pct,
            'semi_percentage': semi_pct,
            'semi_kg': round(semi_kg, 2),
            'semi_price_standard': round(semi_price_standard),  # ~9444 or ~9500
            'semi_price_uplifted': round(semi_price_uplifted),  # No uplift on semi price itself
            'value_standard': round(value_standard),
            'value_uplifted': round(value_uplifted),
            'uplift_percentage': uplift_pct,
            'rate_standard': round(rate_standard),  # ~688.5
            'rate_uplifted': round(rate_uplifted),  # ~826
            'farmer_gain': round(farmer_gain),
        }

        request.session['farmer_result'] = result

    return render(request, 'frm_calculator.html', {
        'form': form,
        'result': result
    })


def frm_export_pdf_view(request):
    from django.template.loader import get_template
    from django.http import HttpResponse
    from xhtml2pdf import pisa

    result = request.session.get('farmer_result')
    if not result:
        return HttpResponse("<h2>No data to export.</h2><p>Please go back and calculate first.</p>")

    template = get_template('frm_export_pdf.html')
    html = template.render({'report': result, 'request': request, 'STATIC_ROOT': settings.STATIC_ROOT})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Farmer_Report.pdf"'

    pisa.CreatePDF(src=html, dest=response)
    return response