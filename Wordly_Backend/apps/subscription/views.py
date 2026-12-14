"""Wordly subscription endpoints that are not tied to a payment gateway.

Starting, checking and cancelling a subscription is in apps.nagad (Nagad Direct Debit). What is left here:
the ad-network passback crons, which read the Subscriptions ledger and the WebHook rows Nagad writes for
every successful charge, and the list of service types for the CMS.
"""
import datetime
import logging

import requests
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.campaign.passback import get_campaign_passback_url, render_passback_url
from apps.subscription.models import Subscriptions
from apps.webhook.models import WebHook
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication

logger = logging.getLogger(__name__)

WORDLY_PORTAL = 18


def _first_payment(sub):
    return WebHook.objects.filter(subscriptionId=sub.SubscriptionID, paymentStatus='SUCCEEDED_PAYMENT').first()


def send_passback(sub):
    """Tell the ad network about a paid conversion, once, after the first successful Nagad charge."""
    if not sub.campaign or sub.isPassback or not sub.click_id:
        return False
    paid = _first_payment(sub)
    if paid is None:
        return False
    if not sub.firstPaymentVerify:
        sub.firstPaymentVerify = True
        sub.paymentId = paid.paymentId
        sub.save(update_fields=['firstPaymentVerify', 'paymentId'])
    template = get_campaign_passback_url(sub.campaign)
    if not template:
        return False
    try:
        response = requests.get(render_passback_url(template, sub.click_id, sub.source), timeout=(3, 10))
    except requests.RequestException:
        logger.warning('Passback for subscription %s failed.', sub.id, exc_info=True)
        return False
    if response.status_code != 200:
        return False
    sub.isPassback = True
    sub.save(update_fields=['isPassback'])
    sub.campaign.conversion_count = (sub.campaign.conversion_count or 0) + 1
    sub.campaign.save(update_fields=['conversion_count'])
    return True


def _pending_passbacks():
    return (Subscriptions.objects
            .filter(company_id=WORDLY_PORTAL, status='SUCCEEDED', isPassback=False, click_id__isnull=False,
                    campaign__isnull=False)
            .exclude(user_id__isnull=True)
            .select_related('campaign'))


class SendPassback(APIView):
    """Cron, every 20 minutes: today's paid Wordly subscriptions."""

    def get(self, request):
        today = datetime.date.today()
        sent = sum(send_passback(s) for s in _pending_passbacks().filter(created_at__date=today))
        return Response({'sent': sent})


class SendWindowPassback(APIView):
    """Cron, daily: subscriptions made `days` days ago whose first charge came in late."""

    def get(self, request):
        try:
            days = max(1, int(request.GET.get('days', 7)))
        except ValueError:
            return Response({'detail': 'days must be a number'}, status=status.HTTP_400_BAD_REQUEST)
        day = datetime.date.today() - datetime.timedelta(days=days - 1)
        sent = sum(send_passback(s) for s in _pending_passbacks().filter(created_at__date=day))
        return Response({'sent': sent})


class SubscriptionServiceTypesView(ListAPIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def list(self, request, *args, **kwargs):
        from apps.subscription.models import SERVICE_TYPE
        return Response([value for value, label in SERVICE_TYPE], status=status.HTTP_200_OK)
