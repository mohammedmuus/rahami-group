from django import template

register = template.Library()

@register.filter
def get_cost(order_dict, key):
    return order_dict.get(f'cost_{key}', 0)

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key, 0)


@register.filter
def get_item(dictionary, key):
    try:
        return dictionary.get(key, "")
    except Exception:
        return ""