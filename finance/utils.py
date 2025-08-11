# finance/utils.py
from django.utils import timezone

# utils.py (full updated file)

from django.db.models import Sum
from warehouse.models import Consignment

def calculate_other_invoice(quantity_kg, total_sales_price, total_cost):
    """
    Calculates basics for other invoices:
    - sales_price_per_kg = total_sales_price / quantity_kg
    - total_revenue = total_sales_price
    - total_profit = total_revenue - total_cost
    """
    sales_price_per_kg = total_sales_price / quantity_kg if quantity_kg > 0 else 0
    total_revenue = total_sales_price
    total_profit = total_revenue - total_cost
    margin = (total_profit / total_cost * 100) if total_cost > 0 else 0
    return {
        'sales_price_per_kg': sales_price_per_kg,
        'total_revenue': total_revenue,
        'total_profit': total_profit,
        'margin': margin,
        'quantity_kg': quantity_kg,
        'total_sales_price': total_sales_price,
        'total_cost': total_cost,
        'generated_at': timezone.now().strftime("%d %B %Y, %I:%M %p")
    }



def calculate_cost_totals(report):
    cost_totals = {}
    order = report['order']
    weight_final = report.get('weight_final', 0)

    cost_fields = {
        'purchasing': report.get('weight_raw', 0),
        'semi': report.get('weight_raw', 0),
        'dry': report.get('weight_semi', 0),
        'pill': report.get('weight_dry', 0),
        'grade': report.get('weight_pill', 0),
        'fumigation': weight_final,
        'box': weight_final,
        'contingency': weight_final,
        'admin': weight_final,
        'other': weight_final  # Add other cost
    }

    total = 0
    for key, applied_weight in cost_fields.items():
        rate = order.get(f'cost_{key}', 0) if key != 'other' else order.get('cost_other_value', 0)
        subtotal = rate * applied_weight
        cost_totals[key] = subtotal
        total += subtotal

    cost_totals['total'] = total
    return cost_totals

def calculate_rcn_premium(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist, consignment_id=None):
    if consignment_id:
        try:
            cons = Consignment.objects.get(id=consignment_id)
            if cons.status == 'closed':
                rates = cons.get_rates()
                grade_dist = cons.get_grade_dist()  # Override with actual if closed
            else:
                rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}
        except Consignment.DoesNotExist:
            rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}
    else:
        rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}

    # Ensure grade_dist values are numeric
    grade_dist = {k: float(v) if isinstance(v, (int, float)) else 0 for k, v in grade_dist.items()}
    total_percentage = sum(grade_dist.values())

    # Determine yield logic based on order type
    PREMIUM_YIELD = rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']) * (1 - rates['pieces_loss']) * (1 - rates['dots_loss'])
    rcn_required = quantity_kg / PREMIUM_YIELD if PREMIUM_YIELD > 0 else 0

    # Processing stages
    stages = {
        'rcn': rcn_required,
        'semi': rcn_required * rates['semi_rate'],
        'dried': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']),
        'husked': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']),
        'whole': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']) * (1 - rates['pieces_loss']),
        'premium': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']) * (1 - rates['pieces_loss']) * (1 - rates['dots_loss'])
    }

    weight_final = stages['premium']  # This is where the weight_final is set
    report = {}  # Create or update your report dictionary
    report['weight_final'] = weight_final

    # By-products
    by_products = {
        'initialWaste': stages['rcn'] - stages['semi'],
        'moisture': stages['semi'] - stages['dried'],
        'husks': stages['dried'] - stages['husked'],
        'pieces': stages['husked'] - stages['whole'],
        'dots': stages['whole'] - stages['premium']
    }

    # Grade breakdown
    grade_quantities = {
        'w180': stages['premium'] * (grade_dist.get('w180', 0) / 100),
        'w240': stages['premium'] * (grade_dist.get('w240', 0) / 100),
        'w320': stages['premium'] * (grade_dist.get('w320', 0) / 100),
        'wb': stages['premium'] * (grade_dist.get('wb', 0) / 100),
        'lwp': stages['premium'] * (grade_dist.get('lwp', 0) / 100),
        'lwp2': stages['premium'] * (grade_dist.get('lwp2', 0) / 100),
        'lwp3': stages['premium'] * (grade_dist.get('lwp3', 0) / 100),
        'ws': stages['premium'] * (grade_dist.get('ws', 0) / 100),
        'sk1': stages['premium'] * (grade_dist.get('sk1', 0) / 100),
        'sk2': stages['premium'] * (grade_dist.get('sk2', 0) / 100),
        'swp': stages['premium'] * (grade_dist.get('swp', 0) / 100),
        'dwt': stages['premium'] * (grade_dist.get('dwt', 0) / 100),
        'scotch': stages['premium'] * (grade_dist.get('scotch', 0) / 100),
        'west': stages['premium'] * (grade_dist.get('west', 0) / 100),
        'hp': stages['premium'] * (grade_dist.get('hp', 0) / 100),
        'browm': stages['premium'] * (grade_dist.get('browm', 0) / 100),
        'mould': stages['premium'] * (grade_dist.get('mould', 0) / 100),
        'husk_magnda': stages['premium'] * (grade_dist.get('husk_magnda', 0) / 100),
    }

    # Revenue per grade (in TZS)
    grade_revenue = {
        k: round(grade_quantities[k] * prices.get(k, 0) * exchange_rate, 0)
        for k in grade_quantities
    }

    # Costs (in TZS)
    costs = {
        'purchasing': cost_rates['purchasing'] * stages['rcn'],
        'semi': cost_rates['semi'] * stages['rcn'],
        'dry': cost_rates['dry'] * stages['semi'],
        'pill': cost_rates['pill'] * stages['dried'],
        'grade': cost_rates['grade'] * stages['husked'],
        'cost_fumigation': cost_rates['furmig'] * stages['premium'],
        'cost_box': cost_rates['boxNylon'] * stages['premium'],
        'contingency': cost_rates['contingency'] * stages['premium'],
        'admin': cost_rates['admin'] * stages['premium'],
        'other': cost_rates['other_value'] * stages['premium']
    }
    total_costs = sum(costs.values())

    # Revenue (in TZS)
    revenue = {
        'w180': grade_quantities['w180'] * prices.get('w180', 0) * exchange_rate,
        'w240': grade_quantities['w240'] * prices.get('w240', 0) * exchange_rate,
        'w320': grade_quantities['w320'] * prices.get('w320', 0) * exchange_rate,
        'ws': grade_quantities['ws'] * prices.get('ws', 0) * exchange_rate,
        'sk1': grade_quantities['sk1'] * prices.get('sk1', 0) * exchange_rate,
        'sk2': grade_quantities['sk2'] * prices.get('sk2', 0) * exchange_rate,
        'swp': grade_quantities['swp'] * prices.get('swp', 0) * exchange_rate,
        'dwt': grade_quantities['dwt'] * prices.get('dwt', 0) * exchange_rate,
        'scotch': grade_quantities['scotch'] * prices.get('scotch', 0) * exchange_rate,
        'west': grade_quantities['west'] * prices.get('west', 0) * exchange_rate,
        'hp': grade_quantities['hp'] * prices.get('hp', 0) * exchange_rate,
        'browm': grade_quantities['browm'] * prices.get('browm', 0) * exchange_rate,
        'mould': grade_quantities['mould'] * prices.get('mould', 0) * exchange_rate,
        'husk_magnda': grade_quantities['husk_magnda'] * prices.get('husk_magnda', 0) * exchange_rate,
        'pieces': by_products['pieces'] * prices.get('pieces', 0) * exchange_rate,
        'dots': by_products['dots'] * prices.get('dots', 0) * exchange_rate
    }

    total_revenue = sum(revenue.values())

    profit = total_revenue - total_costs
    margin = (profit / total_revenue) * 100 if total_revenue > 0 else 0

    # Stage-by-stage loss breakdown
    stage_table = [
        {
            'label': 'RCN to Semi',
            'input': stages['rcn'],
            'output': stages['semi'],
            'waste': by_products['initialWaste'],
            'loss_percent': 100 * by_products['initialWaste'] / stages['rcn'] if stages['rcn'] != 0 else 0,
        },
        {
            'label': 'Semi to Dried',
            'input': stages['semi'],
            'output': stages['dried'],
            'waste': by_products['moisture'],
            'loss_percent': 100 * by_products['moisture'] / stages['semi'] if stages['semi'] != 0 else 0,
        },
        {
            'label': 'Dried to Husked',
            'input': stages['dried'],
            'output': stages['husked'],
            'waste': by_products['husks'],
            'loss_percent': 100 * by_products['husks'] / stages['dried'] if stages['dried'] != 0 else 0,
        },
        {
            'label': 'Husked to Whole',
            'input': stages['husked'],
            'output': stages['whole'],
            'waste': by_products['pieces'],
            'loss_percent': 100 * by_products['pieces'] / stages['husked'] if stages['husked'] != 0 else 0,
        },
        {
            'label': 'Whole to Premium',
            'input': stages['whole'],
            'output': stages['premium'],
            'waste': by_products['dots'],
            'loss_percent': 100 * by_products['dots'] / stages['whole'] if stages['whole'] != 0 else 0,
        },
        {
            'label': 'Overall Yield',
            'input': stages['rcn'],
            'output': stages['premium'],
            'waste': stages['rcn'] - stages['premium'],
            'loss_percent': 100 * (stages['rcn'] - stages['premium']) / stages['rcn'] if stages['rcn'] != 0 else 0,
        }
    ]

    # Define friendly names before return
    friendly_stages = [
        f"Stage 1: Semi-Processing ({round(rates['semi_rate']*100, 2)}% retention)",
        f"Stage 2: Drying Process ({round(rates['dry_loss']*100, 2)}% moisture loss)",
        f"Stage 3: Dehusking ({round(rates['husk_loss']*100, 2)}% husk loss)",
        f"Stage 4: Pieces Sorting ({round(rates['pieces_loss']*100, 2)}% pieces loss)",
        f"Stage 5: Dots Grading ({round(rates['dots_loss']*100, 2)}% dots removal)",
        "Overall Yield"
    ]
    report['waste_breakdown'] = {
        k: {
            'weight_kg': round(v, 2),
            'valutzs': (
                round(v * prices.get('dots', 0) * exchange_rate, 2) if k == 'dots'
                else round(v * prices.get('pieces', 0) * exchange_rate, 2) if k == 'pieces'
                else round(v * prices.get('waste', 200) * exchange_rate, 2)  # Default price for other by-products
            )
        }
        for k, v in by_products.items()
    }

    return {
        'rcnRequired': round(rcn_required, 2),
        'processed_kg': round(stages['premium'], 2),
        'stages': {k: round(v, 2) for k, v in stages.items()},
        'margin': round(margin, 2),
        'processing_summary': [
            {'stage': friendly_stages[i], 'input': round(row['input'], 2), 'output': round(row['output'], 2), 'waste': round(row['waste'], 2), 'loss_pct': round(row['loss_percent'], 2)}
            for i, row in enumerate(stage_table)
        ],
        'waste_breakdown': report['waste_breakdown'],
        'grade_quantities': grade_quantities,
        'grade_breakdown': grade_revenue,
        'grade_percentages': grade_dist,
        'cost': round(total_costs),
        'revenue': round(total_revenue),
        'net_profit': round(profit),
        'margin': round(margin, 2),
        'weight_raw': stages['rcn'],
        'weight_semi': stages['semi'],
        'weight_dry': stages['dried'],
        'weight_pill': stages['husked'],
        'weight_final': stages['premium'],
        'generated_at': 'Now',
        'order': {
            'exchange_rate': exchange_rate,
            'price_w180': prices.get('w180', 0),
            'price_w240': prices.get('w240', 0),
            'price_w320': prices.get('w320', 0),
            'price_pieces': prices.get('pieces', 0),
            'price_dots': prices.get('dots', 0),
            'price_ws': prices.get('ws', 0),
            'price_sk1': prices.get('sk1', 0),
            'price_sk2': prices.get('sk2', 0),
            'price_swp': prices.get('swp', 0),
            'price_dwt': prices.get('dwt', 0),
            'price_scotch': prices.get('scotch', 0),
            'price_west': prices.get('west', 0),
            'price_hp': prices.get('hp', 0),
            'price_browm': prices.get('browm', 0),
            'price_mould': prices.get('mould', 0),
            'price_husk_magnda': prices.get('husk_magnda', 0),
            'cost_purchasing': cost_rates['purchasing'],
            'cost_semi': cost_rates['semi'],
            'cost_dry': cost_rates['dry'],
            'cost_pill': cost_rates['pill'],
            'cost_grade': cost_rates['grade'],
            'cost_fumigation': cost_rates['furmig'],
            'cost_box': cost_rates['boxNylon'],
            'cost_contingency': cost_rates['contingency'],
            'cost_admin': cost_rates['admin'],
            'cost_other_type': cost_rates.get('other_type', 'default'),  # Fixed with .get()
            'cost_other_value': cost_rates.get('other_value', 0),  # Fixed with .get()
        }
    }

def calculate_rcn_semi(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist, consignment_id=None):
    if consignment_id:
        try:
            cons = Consignment.objects.get(id=consignment_id)
            if cons.status == 'closed':
                rates = cons.get_rates()
                grade_dist = cons.get_grade_dist()
            else:
                rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}
        except Consignment.DoesNotExist:
            rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}
    else:
        rates = {'semi_rate': 0.27, 'dry_loss': 0.07, 'husk_loss': 0.12, 'pieces_loss': 0.10, 'dots_loss': 0.06}

    # RCN Required Calculation (semi-specific)
    rcn_required = quantity_kg / rates['semi_rate']  # Directly based on semi-processing rate

    # Processing stages (specific to semi)
    stages = {
        'rcn': rcn_required,
        'semi': rcn_required * rates['semi_rate'],
        'dried': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']),
        'husked': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']),
        'whole': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']) * (1 - rates['pieces_loss']),
        'premium': rcn_required * rates['semi_rate'] * (1 - rates['dry_loss']) * (1 - rates['husk_loss']) * (1 - rates['pieces_loss']) * (1 - rates['dots_loss'])
    }

    weight_final = stages['premium']  # This is where the weight_final is set
    report = {}  # Create or update your report dictionary
    report['weight_final'] = weight_final

    # By-products (losses)
    by_products = {
        'initialWaste': stages['rcn'] - stages['semi'],
        'moisture': stages['semi'] - stages['dried'],
        'husks': stages['dried'] - stages['husked'],
        'pieces': stages['husked'] - stages['whole'],
        'dots': stages['whole'] - stages['premium']
    }

    # Grade breakdown
    grade_quantities = {
        'w180': stages['premium'] * (grade_dist.get('w180', 0) / 100),
        'w240': stages['premium'] * (grade_dist.get('w240', 0) / 100),
        'w320': stages['premium'] * (grade_dist.get('w320', 0) / 100),
        'wb': stages['premium'] * (grade_dist.get('wb', 0) / 100),
        'lwp': stages['premium'] * (grade_dist.get('lwp', 0) / 100),
        'lwp2': stages['premium'] * (grade_dist.get('lwp2', 0) / 100),
        'lwp3': stages['premium'] * (grade_dist.get('lwp3', 0) / 100),
        'ws': stages['premium'] * (grade_dist.get('ws', 0) / 100),
        'sk1': stages['premium'] * (grade_dist.get('sk1', 0) / 100),
        'sk2': stages['premium'] * (grade_dist.get('sk2', 0) / 100),
        'swp': stages['premium'] * (grade_dist.get('swp', 0) / 100),
        'dwt': stages['premium'] * (grade_dist.get('dwt', 0) / 100),
        'scotch': stages['premium'] * (grade_dist.get('scotch', 0) / 100),
        'west': stages['premium'] * (grade_dist.get('west', 0) / 100),
        'hp': stages['premium'] * (grade_dist.get('hp', 0) / 100),
        'browm': stages['premium'] * (grade_dist.get('browm', 0) / 100),
        'mould': stages['premium'] * (grade_dist.get('mould', 0) / 100),
        'husk_magnda': stages['premium'] * (grade_dist.get('husk_magnda', 0) / 100),
    }

    # Revenue per grade (in TZS)
    grade_revenue = {
        k: round(grade_quantities[k] * prices.get(k, 0) * exchange_rate, 0)
        for k in grade_quantities
    }

    # Costs (in TZS)
    costs = {
        'purchasing': cost_rates['purchasing'] * stages['rcn'],
        'semi': cost_rates['semi'] * stages['rcn'],
        'dry': cost_rates['dry'] * stages['semi'],
        'pill': cost_rates['pill'] * stages['dried'],
        'grade': cost_rates['grade'] * stages['husked'],
        'cost_fumigation': cost_rates['furmig'] * stages['premium'],
        'cost_box': cost_rates['boxNylon'] * stages['premium'],
        'contingency': cost_rates['contingency'] * stages['premium'],
        'admin': cost_rates['admin'] * stages['premium'],
        'other': cost_rates['other_value'] * stages['premium']
    }
    total_costs = sum(costs.values())

    # Revenue (in TZS)
    revenue = {
        'w180': grade_quantities['w180'] * prices.get('w180', 0) * exchange_rate,
        'w240': grade_quantities['w240'] * prices.get('w240', 0) * exchange_rate,
        'w320': grade_quantities['w320'] * prices.get('w320', 0) * exchange_rate,
        'ws': grade_quantities['ws'] * prices.get('ws', 0) * exchange_rate,
        'sk1': grade_quantities['sk1'] * prices.get('sk1', 0) * exchange_rate,
        'sk2': grade_quantities['sk2'] * prices.get('sk2', 0) * exchange_rate,
        'swp': grade_quantities['swp'] * prices.get('swp', 0) * exchange_rate,
        'dwt': grade_quantities['dwt'] * prices.get('dwt', 0) * exchange_rate,
        'scotch': grade_quantities['scotch'] * prices.get('scotch', 0) * exchange_rate,
        'west': grade_quantities['west'] * prices.get('west', 0) * exchange_rate,
        'hp': grade_quantities['hp'] * prices.get('hp', 0) * exchange_rate,
        'browm': grade_quantities['browm'] * prices.get('browm', 0) * exchange_rate,
        'mould': grade_quantities['mould'] * prices.get('mould', 0) * exchange_rate,
        'husk_magnda': grade_quantities['husk_magnda'] * prices.get('husk_magnda', 0) * exchange_rate,
        'pieces': by_products['pieces'] * prices.get('pieces', 0) * exchange_rate,
        'dots': by_products['dots'] * prices.get('dots', 0) * exchange_rate
    }

    total_revenue = sum(revenue.values())

    profit = total_revenue - total_costs
    margin = (profit / total_revenue) * 100 if total_revenue > 0 else 0

    # Stage-by-stage breakdown
    stage_table = [
        {
            'label': 'RCN to Semi',
            'input': stages['rcn'],
            'output': stages['semi'],
            'waste': by_products['initialWaste'],
            'loss_percent': 100 * by_products['initialWaste'] / stages['rcn'] if stages['rcn'] != 0 else 0,
        },
        {
            'label': 'Semi to Dried',
            'input': stages['semi'],
            'output': stages['dried'],
            'waste': by_products['moisture'],
            'loss_percent': 100 * by_products['moisture'] / stages['semi'] if stages['semi'] != 0 else 0,
        },
        {
            'label': 'Dried to Husked',
            'input': stages['dried'],
            'output': stages['husked'],
            'waste': by_products['husks'],
            'loss_percent': 100 * by_products['husks'] / stages['dried'] if stages['dried'] != 0 else 0,
        },
        {
            'label': 'Husked to Whole',
            'input': stages['husked'],
            'output': stages['whole'],
            'waste': by_products['pieces'],
            'loss_percent': 100 * by_products['pieces'] / stages['husked'] if stages['husked'] != 0 else 0,
        },
        {
            'label': 'Whole to Premium',
            'input': stages['whole'],
            'output': stages['premium'],
            'waste': by_products['dots'],
            'loss_percent': 100 * by_products['dots'] / stages['whole'] if stages['whole'] != 0 else 0,
        },
        {
            'label': 'Overall Yield',
            'input': stages['rcn'],
            'output': stages['premium'],
            'waste': stages['rcn'] - stages['premium'],
            'loss_percent': 100 * (stages['rcn'] - stages['premium']) / stages['rcn'] if stages['rcn'] != 0 else 0,
        }
    ]

    # Friendly names for each stage
    friendly_stages = [
        f"Stage 1: Semi-Processing ({round(rates['semi_rate']*100, 2)}% retention)",
        f"Stage 2: Drying Process ({round(rates['dry_loss']*100, 2)}% moisture loss)",
        f"Stage 3: Dehusking ({round(rates['husk_loss']*100, 2)}% husk loss)",
        f"Stage 4: Pieces Sorting ({round(rates['pieces_loss']*100, 2)}% pieces loss)",
        f"Stage 5: Dots Grading ({round(rates['dots_loss']*100, 2)}% dots removal)",
        "Overall Yield"
    ]

    report['waste_breakdown'] = {
        k: {
            'weight_kg': round(v, 2),
            'valutzs': (
                round(v * prices.get('dots', 0) * exchange_rate, 2) if k == 'dots'
                else round(v * prices.get('pieces', 0) * exchange_rate, 2) if k == 'pieces'
                else round(v * prices.get('waste', 200) * exchange_rate, 2)  # Default price for other by-products
            )
        }
        for k, v in by_products.items()
    }

    # Final output structure
    return {
        'rcnRequired': round(rcn_required, 2),
        'processed_kg': round(stages['premium'], 2),
        'stages': {k: round(v, 2) for k, v in stages.items()},
        'margin': round(margin, 2),
        'processing_summary': [
            {'stage': friendly_stages[i], 'input': round(row['input'], 2), 'output': round(row['output'], 2), 'waste': round(row['waste'], 2), 'loss_pct': round(row['loss_percent'], 2)}
            for i, row in enumerate(stage_table)
        ],
        'waste_breakdown': report['waste_breakdown'],
        'grade_quantities': grade_quantities,
        'grade_breakdown': grade_revenue,
        'grade_percentages': grade_dist,
        'cost': round(total_costs),
        'revenue': round(total_revenue),
        'net_profit': round(profit),
        'margin': round(margin, 2),
        'weight_raw': stages['rcn'],
        'weight_semi': stages['semi'],
        'weight_dry': stages['dried'],
        'weight_pill': stages['husked'],
        'weight_final': stages['premium'],
        'generated_at': 'Now',
        'order': {
            'exchange_rate': exchange_rate,
            'price_w180': prices.get('w180', 0),
            'price_w240': prices.get('w240', 0),
            'price_w320': prices.get('w320', 0),
            'price_pieces': prices.get('pieces', 0),
            'price_dots': prices.get('dots', 0),
            'price_ws': prices.get('ws', 0),
            'price_sk1': prices.get('sk1', 0),
            'price_sk2': prices.get('sk2', 0),
            'price_swp': prices.get('swp', 0),
            'price_dwt': prices.get('dwt', 0),
            'price_scotch': prices.get('scotch', 0),
            'price_west': prices.get('west', 0),
            'price_hp': prices.get('hp', 0),
            'price_browm': prices.get('browm', 0),
            'price_mould': prices.get('mould', 0),
            'price_husk_magnda': prices.get('husk_magnda', 0),
            'cost_purchasing': cost_rates['purchasing'],
            'cost_semi': cost_rates['semi'],
            'cost_dry': cost_rates['dry'],
            'cost_pill': cost_rates['pill'],
            'cost_grade': cost_rates['grade'],
            'cost_fumigation': cost_rates['furmig'],
            'cost_box': cost_rates['boxNylon'],
            'cost_contingency': cost_rates['contingency'],
            'cost_admin': cost_rates['admin'],
            'cost_other_type': cost_rates.get('other_type', 'default'),  # Fixed with .get()
            'cost_other_value': cost_rates.get('other_value', 0),  # Fixed with .get()
        }
    }