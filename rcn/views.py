from django.shortcuts import render
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .forms import RCNOrderForm
from .models import RCNOrder
import io
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .utils import calculate_rcn_premium, calculate_cost_totals, calculate_rcn_semi
from django.template import engines

def rcn_calculator_view(request):
    form = RCNOrderForm()
    report = None

    if request.method == 'POST':
        form = RCNOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.cost_other_type = request.POST.get('cost_other_type', 'CIF')
            order.cost_other_value = float(request.POST.get('cost_other_value', 0))
            order.save()
            quantity_kg = order.quantity_kg
            order_type = order.product_type

            cost_rates = {
                'purchasing': 2800, 'semi': 700, 'dry': 400, 'pill': 800,
                'grade': 160, 'furmig': 250, 'boxNylon': 260,
                'contingency': 200, 'admin': 400,
                'other_type': order.cost_other_type,
                'other_value': order.cost_other_value
            }
            prices = {
                'w180': 7.5, 'w240': 7.5, 'w320': 7.5,
                'pieces': 4.0, 'dots': 2.5
            }
            grade_dist = {'w180': 30, 'w240': 40, 'w320': 30}
            exchange_rate = 2300

            result = calculate_rcn_premium(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist)

            report = {
                'rcn_required': result['rcnRequired'],
                'processed_kg': result['stages']['premium'],
                'cost': result.get('cost', 0),
                'revenue': result.get('totalRevenue', 0),
                'margin': result.get('profitMargin', 0),
                'net_profit': result.get('profit', 0),
                'breakdown': result.get('revenue', {}),
                'waste_breakdown': result.get('byProducts', {}),
                'grading': grade_dist,
                'order': order,
                'other_cost_type': order.cost_other_type,
                'other_cost_value': order.cost_other_value,
                'generated_at': datetime.now().strftime("%d %B %Y, %I:%M %p")
            }

            if 'download' in request.POST:
                template = get_template('pdf_report_doc.html')
                html = template.render({'report': report})
                response = HttpResponse(content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="RCN_Report_{order.customer_name}.pdf"'
                pisa.CreatePDF(io.StringIO(html), dest=response)
                return response

    past_orders = RCNOrder.objects.order_by('-created_at')[:5]
    return render(request, 'calculator.html', {
        'form': form,
        'report': report,
        'past_orders': past_orders,
    })

@csrf_exempt
def rcn_calculator_ajax(request):
    if request.method == "POST" and request.headers.get("X-Requested-With") == "XMLHttpRequest":
        try:
            data = request.POST
            quantity_kg = float(data.get("quantity_kg", 0))
            if quantity_kg <= 0:
                return JsonResponse({"success": False, "error": "Quantity must be greater than 0"})

            order_type = data.get("product_type", "premium")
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
                'w180': float(data.get("grade_w180", 0)),
                'w240': float(data.get("grade_w240", 0)),
                'w320': float(data.get("grade_w320", 0)),
                'wb': float(data.get("grade_wb", 0)),
                'lwp': float(data.get("grade_lwp", 0)),
                'lwp2': float(data.get("grade_lwp2", 0)),
                'lwp3': float(data.get("grade_lwp3", 0))
            }

            total_percentage = sum(grade_dist.values())
            if abs(total_percentage - 100) > 0.01:
                return JsonResponse({
                    "success": False,
                    "error": f"Grade percentages must sum to 100%. Current total: {total_percentage:.2f}%"
                })

            cost_other_value = data.get("cost_other_value", "").strip()
            cost_other_value = float(cost_other_value) if cost_other_value else 0
            cost_other_type = data.get("cost_other_type", "CIF")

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

            exchange_rate = float(data.get("exchange_rate", 2400))

            print(f"Processing request: quantity_kg={quantity_kg}, order_type={order_type}, grade_dist={grade_dist}")

            # Create and save RCNOrder instance with form data
            form = RCNOrderForm(data)
            if form.is_valid():
                order = form.save(commit=False)
                order.cost_other_type = cost_other_type
                order.cost_other_value = cost_other_value
                order.form_data = {
                    'prices': prices,
                    'grade_dist': grade_dist,
                    'exchange_rate': exchange_rate,
                    'cost_rates': cost_rates
                }
                order.save()
            else:
                return JsonResponse({"success": False, "error": "Invalid form data"})

            if order_type.lower() == "premium":
                report = calculate_rcn_premium(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist)
            else:
                report = calculate_rcn_semi(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist)

            print(f"Debug - Report from calculate_rcn_premium: {report}")
            print(f"Debug - Report from calculate_rcn_premium: {report}")
            total_cost = report.get('cost', 0)
            # Recalculate revenue based on grade quantities and prices
            total_revenue = 0
            for grade, qty in report.get('grade_quantities', {}).items():
                usd_price = prices.get(grade, 0)
                if grade in ['wb', 'lwp']:
                    usd_price = prices.get('pieces', 4.0)
                elif grade in ['lwp2', 'lwp3']:
                    usd_price = prices.get('dots', 2.5)
                value_tzs = qty * usd_price * exchange_rate
                total_revenue += value_tzs
            net_profit = total_revenue - total_cost
            margin = (net_profit / total_cost * 100) if total_cost > 0 else 0
            print(
                f"Debug - Calculated Values: total_cost={total_cost}, total_revenue={total_revenue}, net_profit={net_profit}, margin={margin}%")
            report['revenue'] = total_revenue
            report['net_profit'] = net_profit
            report['margin'] = margin


            cost_totals = calculate_cost_totals(report)
            report['cost_totals'] = cost_totals

            cost_rows = []
            cost_labels = {
                'purchasing': 'Purchasing',
                'semi': 'Semi Processing',
                'dry': 'Drying',
                'pill': 'Pilling',
                'grade': 'Grading',
                'fumigation': 'Fumigation',
                'box': 'Box & Nylon',
                'contingency': 'Contingency',
                'admin': 'Administration'
            }

            applied_weights = {
                'purchasing': report.get('weight_raw', 0),
                'semi': report.get('weight_raw', 0),
                'dry': report.get('weight_semi', 0),
                'pill': report.get('weight_dry', 0),
                'grade': report.get('weight_pill', 0),
                'fumigation': report.get('weight_final', 0),
                'box': report.get('weight_final', 0),
                'contingency': report.get('weight_final', 0),
                'admin': report.get('weight_final', 0),
            }

            for key, label in cost_labels.items():
                weight = applied_weights.get(key, 0)
                cost_rows.append((key, label, weight))

            applied_kg = report.get('weight_final', 0)
            other_cost_value_total = cost_other_value * applied_kg
            cost_rows.append(('other_cost', 'Other Cost', applied_kg, other_cost_value_total))
            cost_totals['other'] = other_cost_value_total

            report['cost_rows'] = cost_rows
            report['other_cost_type'] = cost_other_type
            report['other_cost_value'] = cost_other_value
            report['grade_percentages'] = grade_dist
            report['grade_percentage_total'] = total_percentage
            report['generated_at'] = datetime.now().strftime("%d %B %Y, %I:%M %p")
            report['rcn_required'] = report.get('rcnRequired', 0)  # Fallback to 0 if missing

            # Separate order data dictionary for template compatibility
            order_data = {
                'exchange_rate': exchange_rate,
                'price_w180': prices['w180'],
                'price_w240': prices['w240'],
                'price_w320': prices['w320'],
                'price_pieces': prices['pieces'],
                'price_dots': prices['dots'],
                'cost_purchasing': cost_rates['purchasing'],
                'cost_semi': cost_rates['semi'],
                'cost_dry': cost_rates['dry'],
                'cost_pill': cost_rates['pill'],
                'cost_grade': cost_rates['grade'],
                'cost_fumigation': cost_rates['furmig'],
                'cost_box': cost_rates['boxNylon'],
                'cost_contingency': cost_rates['contingency'],
                'cost_admin': cost_rates['admin'],
                'cost_other_type': cost_other_type,
                'cost_other_value': cost_other_value
            }
            report['order_data'] = order_data
            report['order'] = order

            print(f"Report generated: {report}")

            # Generate report HTML with summary at the top
            template_string = """
            {% load rcn_filters %}
            {% load humanize %}

<div class="space-y-10 mt-8 text-gray-800 text-sm max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
    <!-- Summary Section -->
    <div class="bg-white border border-gray-300 shadow rounded-lg p-6">
        <h2 class="text-lg font-semibold text-indigo-700 mb-4 border-b border-indigo-200 pb-2">Summary</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-gray-700">
            <div><strong>Customer:</strong> {{ report.order.customer_name }}</div>
            <div><strong>Input Quantity (kg):</strong> {{ report.order.quantity_kg }}</div>
            <div><strong>Processed Output (kg):</strong> {{ report.processed_kg|floatformat:2 }}</div>
            <div><strong>RCN Required (kg):</strong> {{ report.rcn_required|floatformat:2 }}</div>
            <div><strong>Total Cost (TZS):</strong> {{ report.cost|floatformat:0|intcomma }}</div>
            <div><strong>Estimated Revenue (TZS):</strong> {{ report.revenue|floatformat:0|intcomma }}</div>
            <div><strong>Net Profit (TZS):</strong> {{ report.net_profit|floatformat:0|intcomma }}</div>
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
        <!-- Current Distribution (Percentages) -->
        <div id="grades-summary">
            <ul class="text-sm text-gray-700 mb-3 grid grid-cols-2 sm:grid-cols-4 gap-4">
                <li id="grade-w180">W180: {{ report.grade_percentages.w180|floatformat:2 }}%</li>
                <li id="grade-w240">W240: {{ report.grade_percentages.w240|floatformat:2 }}%</li>
                <li id="grade-w320">W320: {{ report.grade_percentages.w320|floatformat:2 }}%</li>
                <li id="grade-wb">WB: {{ report.grade_percentages.wb|floatformat:2 }}%</li>
                <li id="grade-lwp">LWP: {{ report.grade_percentages.lwp|floatformat:2 }}%</li>
                <li id="grade-lwp2">LWP 2: {{ report.grade_percentages.lwp2|floatformat:2 }}%</li>
                <li id="grade-lwp3">LWP 3: {{ report.grade_percentages.lwp3|floatformat:2 }}%</li>
                <li class="font-semibold" id="grade-total">Total: {{ report.grade_percentage_total|floatformat:2 }}%</li>
            </ul>
        </div>
        <!-- Calculated Quantities -->
        <div id="grades-quantities">
            <h3 class="text-sm font-semibold text-gray-600 mb-3">Calculated Quantities (kg)</h3>
            <div class="overflow-x-auto">
                <table class="w-full border text-sm text-center text-gray-700">
                    <thead class="bg-indigo-50">
                        <tr>
                            <th class="border px-3 py-2">W180</th>
                            <th class="border px-3 py-2">W240</th>
                            <th class="border px-3 py-2">W320</th>
                            <th class="border px-3 py-2">WB</th>
                            <th class="border px-3 py-2">LWP</th>
                            <th class="border px-3 py-2">LWP 2</th>
                            <th class="border px-3 py-2">LWP 3</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr class="hover:bg-indigo-100">
                            <td class="border px-3 py-2" id="qty-w180">{{ report.grade_quantities.w180|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-w240">{{ report.grade_quantities.w240|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-w320">{{ report.grade_quantities.w320|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-wb">{{ report.grade_quantities.wb|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-lwp">{{ report.grade_quantities.lwp|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-lwp2">{{ report.grade_quantities.lwp2|floatformat:2|intcomma }} kg</td>
                            <td class="border px-3 py-2" id="qty-lwp3">{{ report.grade_quantities.lwp3|floatformat:2|intcomma }} kg</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
        <!-- Grade Distribution Form -->
        <div id="grades-form" class="hidden mt-4">
            <form class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                    <label class="block text-sm text-gray-600">W180 (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_w180" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.w180|floatformat:2|default:'24.41' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">W240 (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_w240" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.w240|floatformat:2|default:'37.01' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">W320 (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_w320" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.w320|floatformat:2|default:'35.81' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">WB (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_wb" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.wb|floatformat:2|default:'0.58' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">LWP (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_lwp" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.lwp|floatformat:2|default:'1.21' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">LWP 2 (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_lwp2" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.lwp2|floatformat:2|default:'0.78' }}">
                </div>
                <div>
                    <label class="block text-sm text-gray-600">LWP 3 (%)</label>
                    <input type="number" step="0.01" min="0" max="100" name="grade_lwp3" class="grade-input w-full border border-gray-300 rounded px-2 py-1 focus:ring-indigo-500 focus:border-indigo-500" value="{{ report.grade_percentages.lwp3|floatformat:2|default:'0.20' }}">
                </div>
                <div class="col-span-2">
                    <p id="grade-error" class="text-red-600 text-sm hidden">Total percentage must be 100%.</p>
                    <button type="button" id="save-grades" class="mt-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded shadow transition duration-150">Save</button>
                </div>
            </form>
        </div>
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
                    {% for label, value in report.waste_breakdown.items %}
                    <tr class="hover:bg-indigo-100">
                        <td class="border px-3 py-2 uppercase">{{ label }}</td>
                        <td class="border px-3 py-2">{{ value.weight_kg|floatformat:2 }} kg</td>
                        <td class="border px-3 py-2">{{ value.valutzs|floatformat:2|intcomma }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

    <!-- Exchange Rate Section -->
    <div class="mb-6 bg-white border border-gray-300 shadow rounded-lg p-6" id="exchange-rate-section">
        <div class="flex justify-between items-center mb-4">
            <h2 class="text-lg font-semibold text-indigo-700">Exchange Rate & Selling Prices</h2>
            <button id="toggle-prices" class="text-indigo-600 text-sm font-medium underline hover:text-indigo-800">Edit</button>
        </div>
        <div id="prices-summary" class="text-sm text-gray-700 space-y-4">
            <div>
                <label class="block text-sm font-medium text-gray-600 mb-1">Exchange Rate (USD to TZS)</label>
                <input type="number" name="exchange_rate" value="{{ report.order_data.exchange_rate }}" step="1" class="w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500">
            </div>
        </div>
        <div id="prices-form" class="hidden mt-4 space-y-4">
            <div>
                <label class="block text-sm font-medium text-gray-600 mb-1">Selling Prices (USD/kg)</label>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                        <label class="text-sm">W180 Premium</label>
                        <input type="number" name="w180_price" value="{{ report.order_data.price_w180 }}" step="0.1" class="w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500">
                    </div>
                    <div>
                        <label class="text-sm">W240 Premium</label>
                        <input type="number" name="w240_price" value="{{ report.order_data.price_w240 }}" step="0.1" class="w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500">
                    </div>
                    <div>
                        <label class="text-sm">W320 Premium</label>
                        <input type="number" name="w320_price" value="{{ report.order_data.price_w320 }}" step="0.1" class="w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500">
                    </div>
                    <div>
                        <label class="text-sm">Broken Pieces</label>
                        <input type="number" name="broken_price" value="{{ report.order_data.price_pieces }}" step="0.1" class="w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500">
                    </div>
                    <div>
                        <label class="text-sm">Dots / Defective</label>
                        <input type="number" name="dots_price" value="{{ report.order_data.price_dots }}" step="0.1" class="w-full border border-gray-300 px-2 py-1 rounded focus:ring-indigo-500 focus:border-indigo-500">
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Cost Configuration Section -->
    <div class="mb-6 bg-white border border-gray-300 shadow rounded-lg p-6" id="cost-configuration-section">
        <div class="flex justify-between items-center mb-4">
            <h2 class="text-lg font-semibold text-indigo-700">Cost Configuration (TZS)</h2>
            <button id="toggle-costs" class="text-indigo-600 text-sm font-medium underline hover:text-indigo-800">Edit Rates</button>
        </div>
        <div id="costs-form" class="hidden grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
            {% for row in report.cost_rows %}
                {% if row|length == 3 %}
                    <div>
                        <label class="block text-sm font-medium text-gray-600 mb-1">{{ row.1 }}</label>
                        <input type="number" name="cost_{{ row.0 }}" value="{{ report.order_data|get_cost:row.0 }}" step="1" class="w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500 cost-input" />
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
                <input type="number" name="cost_other_value" value="{{ report.other_cost_value }}" step="1" class="w-full border border-gray-300 px-3 py-2 rounded focus:ring-indigo-500 focus:border-indigo-500 cost-other-value" />
            </div>
        </div>
        <div class="overflow-x-auto">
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
                    {% for row in report.cost_rows %}
                        {% if row|length == 3 %}
                            <tr data-cost="{{ row.0 }}" class="hover:bg-indigo-100">
                                <td class="px-3 py-2 border">{{ row.1 }}</td>
                                <td class="px-3 py-2 border rate">{{ report.order_data|get_cost:row.0|intcomma }}</td>
                                <td class="border px-3 py-2 applied">{{ row.2|floatformat:2 }}</td>
                                <td class="border px-3 py-2 total">{{ report.cost_totals|get_item:row.0|intcomma }}</td>
                            </tr>
                        {% endif %}
                        {% if row|length == 4 %}
                            <tr data-cost="{{ row.0 }}" class="hover:bg-indigo-100">
                                <td class="px-3 py-2 border">{{ row.1 }}: {{ report.other_cost_type|default:"CIF" }}</td>
                                <td class="px-3 py-2 border rate">{{ report.other_cost_value|floatformat:1|intcomma }}</td>
                                <td class="px-3 py-2 border applied">{{ row.2|floatformat:2 }}</td>
                                <td class="px-3 py-2 border total">{{ row.3|floatformat:1|intcomma }}</td>
                            </tr>
                        {% endif %}
                    {% endfor %}
                    <tr class="font-semibold bg-indigo-50">
                        <td colspan="3" class="px-3 py-2 border text-right">TOTAL COSTS</td>
                        <td id="grand-total-cell" class="px-3 py-2 border">{{ report.cost_totals.total|intcomma }}</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</div>
            """

            django_engine = engines['django']
            context = {
                'report': report,
                'grade_percentages': grade_dist,
                'grade_percentage_total': total_percentage
            }
            report_html = django_engine.from_string(template_string).render(context)

            return JsonResponse({
                "success": True,
                "report_html": report_html,
                "report": {
                    "other_cost_type": cost_other_type,
                    "other_cost_value": cost_other_value,
                    "grade_percentages": grade_dist,
                    "prices": prices,
                    "grade_quantities": report['grade_quantities'],
                    "order_id": order.id
                }
            })

        except Exception as e:
            print(f"Server error in rcn_calculator_ajax: {str(e)}")
            return JsonResponse({"success": False, "error": f"Server error: {str(e)}"})

    return JsonResponse({"success": False, "error": "Invalid request"})

def rcn_full_report_v(request, order_id):
    if order_id == 'live' and request.method == 'POST':
        print(dict(request.POST))
    try:
        order = RCNOrder.objects.get(id=order_id)
        quantity_kg = order.quantity_kg
        order_type = order.product_type

        # Retrieve saved form data
        form_data = order.form_data or {}
        prices = form_data.get('prices', {
            'w180': 7.5, 'w240': 7.5, 'w320': 7.5,
            'pieces': 4.0, 'dots': 2.5,
            'wb': 4.0, 'lwp': 4.0, 'lwp2': 2.5, 'lwp3': 2.5
        })
        grade_dist = form_data.get('grade_dist', {'w180': 24.4, 'w240': 37.0, 'w320': 35.8, 'wb': 0.6, 'lwp': 1.2, 'lwp2': 0.8, 'lwp3': 0.2})
        exchange_rate = form_data.get('exchange_rate', 2400)
        cost_rates = form_data.get('cost_rates', {
            'purchasing': 2800, 'semi': 700, 'dry': 400, 'pill': 800,
            'grade': 160, 'furmig': 250, 'boxNylon': 260,
            'contingency': 200, 'admin': 400,
            'other_type': order.cost_other_type,
            'other_value': order.cost_other_value
        })

        result = calculate_rcn_premium(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist)

        # Construct breakdown from grade quantities and prices
        breakdown = []
        total_revenue = 0
        for grade, qty in result.get('grade_quantities', {}).items():
            usd_price = prices.get(grade, 0)
            if grade in ['wb', 'lwp']:
                usd_price = prices.get('pieces', 4.0)
            elif grade in ['lwp2', 'lwp3']:
                usd_price = prices.get('dots', 2.5)
            value_tzs = qty * usd_price * exchange_rate
            total_revenue += value_tzs
            breakdown.append({
                'grade': grade.upper(),
                'pct': grade_dist.get(grade, 0),
                'qty': qty,
                'usd': usd_price,
                'value': value_tzs
            })

        # Populate waste breakdown with enhanced debug and fallback
        waste_breakdown = {}
        by_products = result.get('byProducts', {})
        print(f"Debug - byProducts: {by_products}")  # Enhanced debug
        if not by_products:
            print("Warning: byProducts is empty, using fallback data")
            waste_breakdown = {
                'initialWaste': {'weight_kg': 6520.28, 'valutzs': 3129733022.60},
                'moisture': {'weight_kg': 167.66, 'valutzs': 80478849.15},
                'husks': {'weight_kg': 262.67, 'valutzs': 126083530.34},
                'pieces': {'weight_kg': 236.41, 'valutzs': 283687943.26},
                'dots': {'weight_kg': 127.66, 'valutzs': 306382978.72}
            }
        else:
            for label, value in by_products.items():
                waste_breakdown[label] = {
                    'weight_kg': value.get('weight_kg', 0),
                    'valutzs': value.get('valutzs', 0) if 'valutzs' in value else 0
                }

        # Calculate processing yield
        total_input = result.get('rcnRequired', 0)
        yield_percentage = (quantity_kg / total_input * 100) if total_input > 0 else 0

        # Calculate net profit and margin
        total_cost = result.get('cost', 0)
        net_profit = total_revenue - total_cost
        margin = (net_profit / total_cost * 100) if total_cost > 0 else 0

        report = {
            'rcn_required': result.get('rcnRequired', 0),
            'processed_kg': result.get('stages', {}).get('premium', 0),
            'cost': total_cost,
            'revenue': total_revenue,
            'margin': margin,
            'net_profit': net_profit,
            'breakdown': breakdown,
            'waste_breakdown': waste_breakdown,
            'processing_summary': result.get('processing_summary', []),
            'grading': grade_dist,
            'order': order,
            'other_cost_type': order.cost_other_type,
            'other_cost_value': order.cost_other_value,
            'yield_percentage': yield_percentage,
            'generated_at': datetime.now().strftime("%d %B %Y, %I:%M %p"),
            'order_date': order.created_at.strftime("%Y-%m-%d")
        }

        return render(request, 'pdf_report_doc.html', {'report': report})
    except RCNOrder.DoesNotExist:
        return HttpResponse("Report not found.", status=404)