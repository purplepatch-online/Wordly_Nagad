"""Wordly player login and logout.

Players log in with a code sent by SMS (apps.nagad: api/otp/send/ and api/otp/verify/). Once the code is
right, OtpVerify calls ParticipantLoginView.post, which creates the player if new and returns the token and
the subscribed-or-not flag of every game. The view has no URL of its own, so nobody can log in without a code.
"""
import logging
import re

from django.contrib.auth import logout
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.constants import DOMAIN, SERVICE_TYPES
from apps.quizapp.models import ParticipantDetail
from apps.subscription.wordly_status import WORDLY_PORTAL, get_subscription_status_list
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication

logger = logging.getLogger(__name__)

SUBSCRIBE_URL = f'{DOMAIN}/wordly/subscription/create/'


def normalize_msisdn(msisdn):
    """Last 10 digits of a Bangladeshi mobile number (the username Wordly has always used)."""
    msisdn = re.sub(r'\D', '', msisdn or '')
    if msisdn.startswith('880'):
        msisdn = msisdn[3:]
    if msisdn.startswith('0'):
        msisdn = msisdn[1:]
    return msisdn


def subscription_flags(subscribed):
    """{'isSubscribe': .., 'isSubscribeWordly': .., ...}: the keys the Wordly frontend reads."""
    flags = {}
    for service in SERVICE_TYPES:
        key = service.lower()
        flags['isSubscribe' if key == 'daily' else f'isSubscribe{service}'] = subscribed.get(key, False)
    return flags


class ParticipantLoginView(APIView):
    """Called by OtpVerify after the SMS code is checked. Not routed on its own."""
    authentication_classes = ()
    permission_classes = ()

    def post(self, request, format=None):
        msisdn = normalize_msisdn(request.data.get('msisdn', ''))
        if not re.fullmatch(r'1[3-9]\d{8}', msisdn):
            return Response({'detail': 'Please enter a valid mobile number.'}, status=status.HTTP_400_BAD_REQUEST)
        promo = request.query_params.get('promo')

        user, user_created = User.objects.get_or_create(username=msisdn)
        participant, participant_created = ParticipantDetail.objects.get_or_create(
            user=user, company_id=WORDLY_PORTAL, defaults={'is_verified': True})
        if promo:
            participant.promo = promo
            participant.save(update_fields=['promo'])

        token, _ = Token.objects.get_or_create(user=user)
        if participant.promo:
            subscribed = {k.lower(): True for k in SERVICE_TYPES}
        else:
            subscribed = get_subscription_status_list(user)

        return Response({
            'message': 'Login successful',
            'token': token.key,
            'subURL': SUBSCRIBE_URL,
            'is_verified': participant.is_verified,
            'is_new_user': bool(user_created or participant_created),
            **subscription_flags(subscribed),
        }, status=status.HTTP_200_OK)


class ParticipantLogoutView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, format=None):
        request.user.auth_token.delete()
        logout(request)
        return Response(status=status.HTTP_200_OK)
