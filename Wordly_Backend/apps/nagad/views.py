"""HTTP endpoints for Nagad subscriptions, the Nagad callback, the jobs and OTP login."""
import datetime
import hmac
import logging
from urllib.parse import parse_qsl, urlencode

from django.contrib.auth.models import User
from django.core.cache import cache
from django.http import HttpResponseRedirect
from rest_framework import status as http
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.constants import WORDLY_DOMAIN
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication

from . import bdtime, conf, jobs, otp
from . import phone as phones
from .models import NagadSubscription, NagadSubscriptionStatus as S
from .service import LIVE, NagadSubscriptionService, outcome, service_type_for_event

logger = logging.getLogger(__name__)


def _client_ip(request):
    return (request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
            or request.META.get('REMOTE_ADDR', ''))


# ====================================================================== subscribe / unsubscribe
class SubscribeCreate(APIView):
    """POST wordly/subscription/create/ (same URL and answers as the bKash flow):
    {"redirectURL": <Nagad consent page>} or {"isSubscribe": true}; 502 when Nagad is unavailable."""
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data = {k: (v[0] if isinstance(v, list) and v else v) for k, v in dict(data).items()}
        data['tiktok_ip'] = _client_ip(request)
        data['tiktok_user_agent'] = request.META.get('HTTP_USER_AGENT', '')
        data['snap_landing_url'] = request.META.get('HTTP_REFERER', '')
        service_type = data.get('service_type') or 'Wordly'
        if service_type not in conf.GAMES:
            return Response({'detail': 'Unknown game.'}, status=http.HTTP_400_BAD_REQUEST)
        result = NagadSubscriptionService().start(request.user, service_type, data)
        if result.get('error'):
            return Response({'detail': result['error']}, status=http.HTTP_502_BAD_GATEWAY)
        return Response(result)


class SubscriptionCancel(APIView):
    """GET wordly/subscription/cancel/?portal=&serviceType=&reason= (same URL as the bKash flow)."""
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        service_type = request.query_params.get('serviceType') or 'Wordly'
        reason = request.query_params.get('reason') or 'No Reason'
        sub = (NagadSubscription.objects.filter(user=request.user, service_type=service_type, status__in=LIVE)
               .order_by('-id').first())
        if sub is None:
            return Response({'status': 'Not Found', 'message': 'No active Nagad subscription.'},
                            status=http.HTTP_404_NOT_FOUND)
        NagadSubscriptionService().cancel(sub, reason)
        return Response({'status': 'Success', 'timeStamp': bdtime.now().isoformat()})


class SubscriptionStatus(APIView):
    """GET nagad/status/?eventId= : the real state, read from the DB (never from the redirect link)."""
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        try:
            event_id = int(request.query_params.get('eventId', ''))
        except ValueError:
            return Response({'status': 'FAILED', 'eventId': None})
        sub = NagadSubscription.objects.filter(user=request.user, event_id=event_id).order_by('-id').first()
        state = outcome(sub) if sub else 'FAILED'
        message = None
        if sub and state in ('FAILED', 'CANCELLED'):
            last = sub.payments.order_by('-id').first()
            message = last.message if last else None
        return Response({
            'status': state, 'eventId': event_id,
            'serviceType': sub.service_type if sub else service_type_for_event(event_id),
            'game': sub.game_name if sub else None,
            'nextPayment': sub.next_charge_at.isoformat() if sub and sub.next_charge_at else None,
            'message': message,
        })


# ====================================================================== Nagad callback
class NagadCallback(APIView):
    """GET /nagad/callback?... : Nagad's redirect after its pages. Always ends on the site's /Status page."""
    authentication_classes = ()
    permission_classes = ()

    def get(self, request):
        # Nagad may send "&amp;" instead of "&".
        raw = (request.META.get('QUERY_STRING') or '').replace('&amp;', '&').replace('&AMP;', '&')
        query = dict(parse_qsl(raw, keep_blank_values=True))
        try:
            result = NagadSubscriptionService().handle_callback(query)
        except Exception:  # noqa: BLE001 - the player must always land on a page
            logger.exception('Nagad callback failed.')
            result = None
        base = WORDLY_DOMAIN.rstrip('/') + '/Status?'
        if result is None:
            return HttpResponseRedirect(base + urlencode({'status': 'FAILED'}))
        sub, state = result
        return HttpResponseRedirect(base + urlencode({'status': state, 'eventId': sub.event_id}))


# ====================================================================== jobs (cron URLs)
class RunJob(APIView):
    """GET nagad/jobs/<name>/?token=... : nagad-renewal-reminders or nagad-renewals (Wordly runs jobs from cron URLs)."""
    authentication_classes = ()
    permission_classes = ()

    def get(self, request, name):
        token = request.query_params.get('token') or request.headers.get('X-Jobs-Token') or ''
        if not conf.NAGAD_JOBS_TOKEN or not hmac.compare_digest(token, conf.NAGAD_JOBS_TOKEN):
            return Response({'detail': 'Forbidden'}, status=http.HTTP_403_FORBIDDEN)
        if name not in jobs.JOBS:
            return Response({'detail': 'Unknown job'}, status=http.HTTP_404_NOT_FOUND)
        ran, result = jobs.run(name)
        return Response({'job': name, 'ran': ran, 'result': result})


# ====================================================================== OTP login
def _rate_limited(request):
    """At most OTP_RATE_LIMIT_PER_MINUTE requests per minute per IP."""
    key = 'otp-rate:' + _client_ip(request) + ':' + bdtime.now().strftime('%Y%m%d%H%M')
    if cache.add(key, 1, 70):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, 70)
        count = 1
    return count > conf.OTP_RATE_LIMIT_PER_MINUTE


def _login_started_at(request, phone):
    """When this login began (the first code), kept in the cache for the resend doubling."""
    key = 'otp-login:' + phone
    started = cache.get(key)
    if started is None or request.data.get('restart'):
        started = bdtime.now().isoformat()
        cache.set(key, started, 3600)
    return datetime.datetime.fromisoformat(started)


def _wait_seconds(phone, started):
    nxt = otp.next_send_at(phone, started)
    return max(0, int((nxt - bdtime.now()).total_seconds() + 0.999)) if nxt else 0


class OtpSend(APIView):
    """POST api/otp/send/ {msisdn} -> sends a 6-digit code, returns the code page URL and the resend wait."""
    authentication_classes = ()
    permission_classes = ()

    def post(self, request):
        if _rate_limited(request):
            return Response({'detail': 'অনেক বেশি অনুরোধ। এক মিনিট পরে আবার চেষ্টা করুন।'}, status=http.HTTP_429_TOO_MANY_REQUESTS)
        phone = phones.normalize(request.data.get('msisdn'))
        if not phone:
            return Response({'detail': 'সঠিক মোবাইল নম্বর দিন।'}, status=http.HTTP_400_BAD_REQUEST)
        started = _login_started_at(request, phone)
        result = otp.send_code(phone, started)
        wait = _wait_seconds(phone, started)
        body = {'result': result, 'resendIn': wait, 'verifyUrl': '/Account/VerifyOtp',
                'msisdn': phones.username(phone), 'validMinutes': conf.OTP_VALID_MINUTES}
        if result == otp.SENT:
            return Response(body)
        if result == otp.TOO_SOON:
            body['detail'] = 'নতুন কোড চাওয়ার আগে কিছুক্ষণ অপেক্ষা করুন।'
            return Response(body, status=http.HTTP_429_TOO_MANY_REQUESTS)
        if result == otp.TOO_MANY:
            body['detail'] = 'এই নম্বরে অনেকবার কোড পাঠানো হয়েছে। এক ঘণ্টা পরে আবার চেষ্টা করুন।'
            return Response(body, status=http.HTTP_429_TOO_MANY_REQUESTS)
        body['detail'] = 'SMS পাঠানো যায়নি। আবার চেষ্টা করুন।'
        return Response(body, status=http.HTTP_502_BAD_GATEWAY)


class OtpVerify(APIView):
    """POST api/otp/verify/ {msisdn, code, portal, qcid} -> runs Wordly's existing login and returns its answer."""
    authentication_classes = ()
    permission_classes = ()

    def post(self, request):
        if _rate_limited(request):
            return Response({'detail': 'অনেক বেশি অনুরোধ। এক মিনিট পরে আবার চেষ্টা করুন।'}, status=http.HTTP_429_TOO_MANY_REQUESTS)
        phone = phones.normalize(request.data.get('msisdn'))
        if not phone:
            return Response({'detail': 'সঠিক মোবাইল নম্বর দিন।'}, status=http.HTTP_400_BAD_REQUEST)
        result = otp.verify_code(phone, str(request.data.get('code') or ''))
        if result != otp.VALID:
            messages = {
                otp.EXPIRED: 'কোডের মেয়াদ শেষ হয়ে গেছে। নতুন কোড নিন।',
                otp.TOO_MANY_ATTEMPTS: 'অনেকবার ভুল কোড দেওয়া হয়েছে। নতুন কোড নিন।',
            }
            return Response({'result': result, 'detail': messages.get(result, 'কোডটি সঠিক নয়। আবার চেষ্টা করুন।')},
                            status=http.HTTP_400_BAD_REQUEST)
        cache.delete('otp-login:' + phone)
        return _existing_login(request, phones.username(phone))


def otp_skip_allowed(msisdn):
    """Internal test numbers may log in without a code, only in local development (DEBUG on)."""
    from django.conf import settings
    phone = phones.normalize(msisdn)
    return bool(settings.DEBUG and phone and phones.username(phone) in [n[-10:] for n in conf.OTP_DEV_SKIP_NUMBERS if n])


def _existing_login(request, username):
    """Wordly's own login (api/login/): creates the user if new, returns token and subscription flags."""
    from api.accounts.views import ParticipantLoginView
    data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
    data['msisdn'] = username
    request._full_data = data  # the login view reads request.data
    return ParticipantLoginView().post(request)


class LoginWithoutOtp(APIView):
    """api/login/ without a code: closed, except internal test numbers in local development (DEBUG)."""
    authentication_classes = ()
    permission_classes = ()

    def post(self, request):
        if otp_skip_allowed(request.data.get('msisdn')):
            phone = phones.normalize(request.data.get('msisdn'))
            return _existing_login(request, phones.username(phone))
        return Response({'detail': 'SMS-এ পাঠানো কোড দিয়ে লগ ইন করুন।', 'otpRequired': True},
                        status=http.HTTP_403_FORBIDDEN)
