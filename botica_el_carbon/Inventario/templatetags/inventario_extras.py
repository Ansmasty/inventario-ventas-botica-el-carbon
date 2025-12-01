from django import template

register = template.Library()

@register.filter
def mul(value, arg):
    """Multiplica dos valores"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter  
def pluralize_es(value, forms="s"):
    """
    Pluralización en español
    Uso: {{ cantidad|pluralize_es:"producto,productos" }}
    """
    try:
        value = int(value)
    except (ValueError, TypeError):
        return ""
    
    if "," in forms:
        singular, plural = forms.split(",", 1)
        return singular if value == 1 else plural
    else:
        return "" if value == 1 else forms

@register.filter
def format_currency(value):
    """
    Formatear moneda chilena
    """
    try:
        value = float(value)
        return f"${value:,.0f}".replace(",", ".")
    except (ValueError, TypeError):
        return "$0"

@register.filter
def stock_class(stock, stock_critico):
    """
    Retorna la clase CSS según el estado del stock
    """
    try:
        stock = int(stock)
        stock_critico = int(stock_critico)
        
        if stock <= 0:
            return "text-red-600 font-bold"
        elif stock <= stock_critico:
            return "text-orange-600 font-medium"
        else:
            return "text-green-600"
    except (ValueError, TypeError):
        return "text-gray-600"

@register.filter
def days_until_expiry(fecha_vencimiento):
    """
    Calcula días hasta el vencimiento
    """
    from datetime import date
    if not fecha_vencimiento:
        return None
    
    try:
        today = date.today()
        if isinstance(fecha_vencimiento, str):
            from datetime import datetime
            fecha_vencimiento = datetime.strptime(fecha_vencimiento, "%Y-%m-%d").date()
        
        delta = fecha_vencimiento - today
        return delta.days
    except:
        return None

@register.filter
def percentage(value, total):
    """
    Calcula el porcentaje
    """
    try:
        value = float(value)
        total = float(total)
        if total == 0:
            return 0
        return round((value / total) * 100, 1)
    except (ValueError, TypeError):
        return 0