from django import template
from django.contrib.humanize.templatetags.humanize import intcomma
import datetime
register= template.Library()

@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)

@register.filter
def currency(dollars):
    dollars = round(float(dollars), 2)
    return "$%s%s" % (intcomma(int(dollars)), ("%0.2f" % dollars)[-3:])

@register.filter
def isDate(date):
    if (type(date) == datetime.date or type(date) == datetime.datetime):
        return True
    else:
        return False