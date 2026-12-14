from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def pts(value):
    """Баллы без лишних нулей: 1.00 -> 1, 0.25 -> 0.25, 0.50 -> 0.5 (точка, не зависит от языка)."""
    if value is None or value == "":
        return ""
    d = Decimal(str(value)).normalize()
    return format(d, "f")
