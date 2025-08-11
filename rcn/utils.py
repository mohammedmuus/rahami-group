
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




def calculate_rcn_premium(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist):
    SEMI_RATE = 0.27
    DRY_LOSS = 0.07
    HUSK_LOSS = 0.12
    PIECES_LOSS = 0.10
    DOTS_LOSS = 0.06
    # Ensure grade_dist values are numeric
    grade_dist = {k: float(v) if isinstance(v, (int, float)) else 0 for k, v in grade_dist.items()}
    total_percentage = sum(grade_dist.values())

    # Determine yield logic based on order type


    PREMIUM_YIELD = SEMI_RATE * (1 - DRY_LOSS) * (1 - HUSK_LOSS) * (1 - PIECES_LOSS) * (1 - DOTS_LOSS)
    rcn_required = quantity_kg / PREMIUM_YIELD

    # Processing stages
    stages = {
        'rcn': rcn_required,
        'semi': rcn_required * SEMI_RATE,
        'dried': rcn_required * SEMI_RATE * (1 - DRY_LOSS),
        'husked': rcn_required * SEMI_RATE * (1 - DRY_LOSS) * (1 - HUSK_LOSS),
        'whole': rcn_required * SEMI_RATE * (1 - DRY_LOSS) * (1 - HUSK_LOSS) * (1 - PIECES_LOSS),
        'premium': rcn_required * SEMI_RATE * (1 - DRY_LOSS) * (1 - HUSK_LOSS) * (1 - PIECES_LOSS) * (1 - DOTS_LOSS)
    }

    weight_final = stages['premium']  # This is where the weight_final is set
    report = {}  # Create or update your report dictionary
    report['weight_final'] = weight_final  #
    # By-products
    by_products = {
        'initialWaste': stages['rcn'] - stages['semi'],
        'moisture': stages['semi'] - stages['dried'],
        'husks': stages['dried'] - stages['husked'],
        'pieces': stages['husked'] - stages['whole'],
        'dots': stages['whole'] - stages['premium']
    }

    # Grade breakdown
    # Grade breakdown (extended with WB, LWP, LWP2, LWP3)
    grade_quantities = {
        'w180': stages['premium'] * (grade_dist.get('w180', 0) / 100),
        'w240': stages['premium'] * (grade_dist.get('w240', 0) / 100),
        'w320': stages['premium'] * (grade_dist.get('w320', 0) / 100),
        'wb': stages['premium'] * (grade_dist.get('wb', 0) / 100),
        'lwp': stages['premium'] * (grade_dist.get('lwp', 0) / 100),
        'lwp2': stages['premium'] * (grade_dist.get('lwp2', 0) / 100),
        'lwp3': stages['premium'] * (grade_dist.get('lwp3', 0) / 100),
    }

    # Then calculate revenue per grade (TZS)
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
    # Revenue (in TZS)
    revenue = {
        'w180': grade_quantities['w180'] * prices['w180'] * exchange_rate,
        'w240': grade_quantities['w240'] * prices['w240'] * exchange_rate,
        'w320': grade_quantities['w320'] * prices['w320'] * exchange_rate,
        'pieces': by_products['pieces'] * prices['pieces'] * exchange_rate,
        'dots': by_products['dots'] * prices['dots'] * exchange_rate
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
        "Stage 1: Semi-Processing (27% retention)",
        "Stage 2: Drying Process (7% moisture loss)",
        "Stage 3: Dehusking (12% husk loss)",
        "Stage 4: Pieces Sorting (10% pieces loss)",
        "Stage 5: Dots Grading (6% dots removal)",
        "Overall Yield"
    ]
    report['waste_breakdown'] = {
        k: {
            'weight_kg': round(v, 2),
            'valutzs': (
                round(v * prices['dots'] * exchange_rate, 2) if k == 'dots'
                else round(v * prices['pieces'] * exchange_rate, 2) if k == 'pieces'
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
            {
                'stage': friendly_stages[i],
                'input': round(row['input'], 2),
                'output': round(row['output'], 2),
                'waste': round(row['waste'], 2),
                'loss_pct': round(row['loss_percent'], 2)
            } for i, row in enumerate(stage_table)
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
            'cost_other_type': cost_rates['other_type'],
                        'cost_other_value': cost_rates['other_value']
        }
    }


def calculate_rcn_semi(quantity_kg, order_type, cost_rates, prices, exchange_rate, grade_dist):
    SEMI_RATE = 0.27  # Same semi-rate as in premium for consistency (you may modify if needed)
    # Semi-specific loss constants (adjust as per your actual processing logic)
    SEMI_DRY_LOSS = 0.07  # Same drying loss for semi-processing, but can be adjusted
    SEMI_HUSK_LOSS = 0.12  # Same husk loss for semi-processing
    SEMI_PIECES_LOSS = 0.10  # Same pieces loss for semi-processing
    SEMI_DOTS_LOSS = 0.06  # No dots loss for semi-processing (adjust if required)

    # Ensure grade distribution values are numeric
    grade_dist = {k: float(v) if isinstance(v, (int, float)) else 0 for k, v in grade_dist.items()}
    total_percentage = sum(grade_dist.values())

    # RCN Required Calculation (semi-specific)
    rcn_required = quantity_kg / SEMI_RATE  # Directly based on semi-processing rate

    # Processing stages (specific to semi)
    stages = {
        'rcn': rcn_required,
        'semi': rcn_required * SEMI_RATE,
        'dried': rcn_required * SEMI_RATE * (1 - SEMI_DRY_LOSS),
        'husked': rcn_required * SEMI_RATE * (1 - SEMI_DRY_LOSS) * (1 - SEMI_HUSK_LOSS),
        'whole': rcn_required * SEMI_RATE * (1 - SEMI_DRY_LOSS) * (1 - SEMI_HUSK_LOSS) * (1 - SEMI_PIECES_LOSS),
        'premium': rcn_required * SEMI_RATE * (1 - SEMI_DRY_LOSS) * (1 - SEMI_HUSK_LOSS) * (1 - SEMI_PIECES_LOSS) * (1 - SEMI_DOTS_LOSS)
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

    # Grade breakdown (same as premium, adjust for semi if needed)
    grade_quantities = {
        'w180': stages['premium'] * (grade_dist.get('w180', 0) / 100),
        'w240': stages['premium'] * (grade_dist.get('w240', 0) / 100),
        'w320': stages['premium'] * (grade_dist.get('w320', 0) / 100),
        'wb': stages['premium'] * (grade_dist.get('wb', 0) / 100),
        'lwp': stages['premium'] * (grade_dist.get('lwp', 0) / 100),
        'lwp2': stages['premium'] * (grade_dist.get('lwp2', 0) / 100),
        'lwp3': stages['premium'] * (grade_dist.get('lwp3', 0) / 100),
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

    # Revenue from by-products (pieces and dots, adjust as necessary)
    revenue = {
        'w180': grade_quantities['w180'] * prices['w180'] * exchange_rate,
        'w240': grade_quantities['w240'] * prices['w240'] * exchange_rate,
        'w320': grade_quantities['w320'] * prices['w320'] * exchange_rate,
        'pieces': by_products['pieces'] * prices['pieces'] * exchange_rate,
        'dots': by_products['dots'] * prices['dots'] * exchange_rate
    }

    total_revenue = sum(revenue.values())

    # Profit and margin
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
        "Stage 1: Semi-Processing (27% retention)",
        "Stage 2: Drying Process (7% moisture loss)",
        "Stage 3: Dehusking (12% husk loss)",
        "Stage 4: Pieces Sorting (10% pieces loss)",
        "Stage 5: Dots Grading (6% dots removal)",
        "Overall Yield"
    ]

    report['waste_breakdown'] = {
        k: {
            'weight_kg': round(v, 2),
            'valutzs': (
                round(v * prices['dots'] * exchange_rate, 2) if k == 'dots'
                else round(v * prices['pieces'] * exchange_rate, 2) if k == 'pieces'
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
            'cost_other_type': cost_rates['other_type'],
            'cost_other_value': cost_rates['other_value']
        }
    }


