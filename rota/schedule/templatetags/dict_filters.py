from django import template
from ..models import Block_Match

register = template.Library()

@register.simple_tag
def get_match(match_dict, staff_id, pup_id):
    return match_dict.get((staff_id, pup_id))

@register.simple_tag
def get_block_match(staff_id, shift_id):
    try:
        return Block_Match.objects.get(staff_id=staff_id, block_id=shift_id)
    except Block_Match.DoesNotExist:
        return None