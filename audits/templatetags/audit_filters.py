from django import template

register = template.Library()


@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Template filter to get an item from a dictionary.

    Usage in templates: {{ dictionary|get_item:key }}
    """
    if dictionary is None:
        return None
    return dictionary.get(key, '')
