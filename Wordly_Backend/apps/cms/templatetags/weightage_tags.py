from django import template
from django.utils.html import escape

from apps.cms.models import Weightage

register = template.Library()


@register.filter(name="get_weightage_tag")
def get_weightage_tag(wlist):
    if not wlist:
        return ''

    try:
        weightages = list(Weightage.objects.filter(id__in=wlist).values_list('complexity_level', flat=True))
        return ' '.join([f'<span class="badge bg-success bg-glow">{escape(str(elem))}</span>' for elem in weightages])
    except Weightage.DoesNotExist:
        return ''
    except Exception as e:
        # Optionally log the exception
        return ''

