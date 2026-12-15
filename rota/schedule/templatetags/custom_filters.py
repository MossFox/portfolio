from django import template
from ..models import Pup

register = template.Library()

@register.filter
def get_selected_pup(pups, pup_id):
    try:
        return pups.get(id=pup_id).name
    except:
        return ""
        