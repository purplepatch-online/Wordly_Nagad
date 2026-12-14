

from django import template
from django.utils.html import escape

from apps.cms.models import Category, Weightage

register = template.Library()


@register.filter(name="get_cat_tag")
def get_cat_tag(clist):
    if not clist:
        return ''

    try:
        categories = list(Category.objects.filter(id__in=clist).values_list('name', flat=True))
        return ' '.join([f'<span class="badge bg-success bg-glow">{escape(str(elem))}</span>' for elem in categories])
    except Category.DoesNotExist:
        return ''
    except Exception as e:
        # Optionally log the exception
        return ''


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

        return ''



