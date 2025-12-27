from django import template
from datetime import datetime

register = template.Library()

@register.filter
def date_diff(value, arg):
    """Вычисляет разницу между двумя датами"""
    try:
        date1 = datetime.strptime(str(value), '%Y-%m-%d')
        date2 = datetime.strptime(str(arg), '%Y-%m-%d')
        return (date1 - date2).days
    except:
        return 0

@register.filter
def ru_plural(value, arg):
    """
    Формирует правильное окончание для русских слов
    Использование: {{ number|ru_plural:"яблоко,яблока,яблок" }}
    """
    forms = arg.split(',')
    if len(forms) != 3:
        return value
    
    value = int(value)
    if value % 10 == 1 and value % 100 != 11:
        return f"{value} {forms[0]}"
    elif 2 <= value % 10 <= 4 and (value % 100 < 10 or value % 100 >= 20):
        return f"{value} {forms[1]}"
    else:
        return f"{value} {forms[2]}"