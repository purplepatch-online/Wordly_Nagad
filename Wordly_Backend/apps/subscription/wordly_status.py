"""Who is subscribed to which Wordly game, now that Wordly takes payments through Nagad Direct Debit.

Wordly used to ask bKash about any row that was not verified yet. Nagad writes its own rows to the
Subscriptions ledger (company 18, subscriptionReference 'NAGAD', verified) when a consent is approved,
and marks them CANCELLED when the subscription ends, so these checks only read the ledger.

Rows left over from bKash are not counted: a bKash subscription does not pay for Wordly on Nagad.
"""
from django.db.models import Max

from api.constants import SERVICE_TYPES
from apps.subscription.models import Subscriptions

WORDLY_PORTAL = 18
NAGAD_REFERENCE = 'NAGAD'


def _nagad_rows(user):
    return Subscriptions.objects.filter(user=user, company_id=WORDLY_PORTAL, subscriptionReference=NAGAD_REFERENCE)


def wordly_subscription_verify(user, portal=WORDLY_PORTAL, serviceType='Wordly'):
    """True when the user's latest Nagad subscription for this game is live."""
    if user is None or not getattr(user, 'pk', None):
        return False
    latest = _nagad_rows(user).filter(serviceType=serviceType).order_by('-id').first()
    return bool(latest and latest.status == 'SUCCEEDED')


def get_subscription_status_list(user):
    """{service type in lower case: subscribed?} for every Wordly game."""
    result = {k.strip().lower(): False for k in SERVICE_TYPES}
    if user is None or not getattr(user, 'pk', None):
        return result
    latest_ids = (_nagad_rows(user)
                  .exclude(serviceType__isnull=True).exclude(serviceType='')
                  .values('serviceType').annotate(latest_id=Max('id'))
                  .values_list('latest_id', flat=True))
    for sub in Subscriptions.objects.filter(id__in=list(latest_ids), status='SUCCEEDED'):
        key = sub.serviceType.strip().lower()
        if key in result:
            result[key] = True
    return result


def get_sub_history(user, portal=WORDLY_PORTAL):
    """Last and next weekly charge dates of the user's most recent Nagad subscription."""
    from apps.nagad.models import NagadPayment, NagadPaymentState, NagadSubscription

    sub = NagadSubscription.objects.filter(user=user).order_by('-id').first()
    if sub is None:
        return {'last_payment': '', 'next_payment': ''}
    paid = (NagadPayment.objects.filter(subscription=sub, status=NagadPaymentState.SUCCEEDED)
            .order_by('-completed_at').first())
    return {
        'last_payment': paid.completed_at.date() if paid and paid.completed_at else '',
        'next_payment': sub.next_charge_at.date() if sub.next_charge_at else '',
    }
