from django import template
register = template.Library()

@register.filter
def dict_get(d, key):
    return d.get(key)

@register.filter
def get_item(dictionary, key):
    if dictionary and key in dictionary:
        return dictionary.get(key)
    return None



@register.filter
def calculate_percentage(kg_value, kernel_weight):
    """
    Calculate the percentage of a grade based on its kg value and kernel weight.
    Returns the percentage rounded to 2 decimal places, or 0 if kernel_weight is 0.
    """
    try:
        kernel_weight = float(kernel_weight) if kernel_weight else 0
        kg_value = float(kg_value) if kg_value else 0
        return round((kg_value / kernel_weight * 100) if kernel_weight else 0, 2) if kg_value else 0
    except (ValueError, TypeError):
        return 0