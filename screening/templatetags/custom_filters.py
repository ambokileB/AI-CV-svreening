# screening/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter and return list"""
    return value.split(delimiter)

@register.filter
def trim(value):
    """Trim whitespace from string"""
    return value.strip()