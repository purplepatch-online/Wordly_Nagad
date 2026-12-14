"""Weekly Wordly game subscriptions paid with Nagad Direct Debit, in place of bKash recurring subscriptions.

One game = one Nagad consent: Nagad's page (number, OTP, PIN) gives a token -> the first week is charged
with that token -> every 7 days the renewal job charges it again, with a reminder SMS the day before.

Wordly decides "subscribed / paid" from the bKash-era ledger: subscription_subscriptions (status SUCCEEDED
per user, portal 18 and serviceType) and webhook_webhook (SUCCEEDED_PAYMENT rows for revenue reports,
passbacks and conversions). This module writes the same rows for every Nagad event, so every existing page,
report and cron keeps working unchanged. Ported from ArcadeRush (NagadSubscriptionService.cs).
"""
import datetime
import logging
import uuid
from decimal import Decimal

from django.db import transaction

from apps.campaign.models import Campaign
from apps.subscription.models import Subscriptions
from apps.webhook.models import WebHook

from . import bdtime, conf, crypto, sms, tokens
from .client import (DEAD_TOKEN_REASONS, PURPOSE_TOKEN_GEN, PURPOSE_TOKEN_TXN, NagadClient, NagadError,
                     PlaceOrderResult)
from .models import (NagadPayment, NagadPaymentKind, NagadPaymentState, NagadSubscription,
                     NagadSubscriptionStatus as S, NagadToken, SmsPurpose)
from . import phone as phones

logger = logging.getLogger(__name__)

WORDLY_PORTAL = 18
LIVE = (S.PENDING_AUTHORIZATION, S.ACTIVE, S.PAST_DUE)
# Ledger ids for Nagad rows. bKash subscription/payment ids are far below these, so they never collide.
LEDGER_SUBSCRIPTION_ID_BASE = 1_900_000_000
LEDGER_PAYMENT_ID_BASE = 1_900_000_000

FRIENDLY_ERRORS = {
    '16_0006_106': 'Not enough balance in your Nagad account.',
    '50_0026_851': 'Not enough balance in your Nagad account.',
    '16_0006_078': 'Your Nagad account is suspended.',
    '16_0006_079': 'This Nagad account cannot be used.',
    '16_0006_090': 'Your Nagad approval has expired. Please approve again.',
    '16_0006_091': 'Your Nagad approval has expired. Please approve again.',
    '16_0006_098': "The amount is below Nagad's minimum.",
    '16_0006_099': 'The amount is above your Nagad limit.',
    '50_0026_838': 'The amount is above your Nagad limit.',
    '16_0006_101': 'Your daily Nagad limit is reached. Please try again tomorrow.',
    '16_0006_102': 'Your daily Nagad limit is reached. Please try again tomorrow.',
    '16_0006_103': 'Your monthly Nagad limit is reached.',
    '16_0006_104': 'Your monthly Nagad limit is reached.',
    '16_0006_118': 'Nagad already has an approval for this account. Please contact support.',
    '16_0003_016': 'The Nagad session expired. Please try again.',
    '16_0003_072': 'Too many wrong PIN attempts on Nagad.',
    '1012': 'Too many wrong OTP attempts on Nagad.',
    '9999': "You cancelled on Nagad's page.",
}

CANCELLED_CODE = '9999'


def friendly_error(reason):
    return FRIENDLY_ERRORS.get(reason or '')


def customer_id_for(user_id, event_id):
    """One Nagad customerId per player and game: each game gets its own consent and token."""
    return f'WD{user_id}E{event_id}'


def game_for(service_type):
    if service_type not in conf.GAMES:
        raise ValueError(f'Unknown game {service_type!r}')
    event_id, name = conf.GAMES[service_type]
    return event_id, name, Decimal(conf.FEES[service_type])


def service_type_for_event(event_id):
    for service_type, (eid, _) in conf.GAMES.items():
        if eid == event_id:
            return service_type
    if event_id == 79:  # Wordly Bangla is part of the Wordly subscription
        return 'Wordly'
    return None


def is_whitelisted(username):
    return str(username)[-10:] in conf.WHITELIST_NUMBERS


class NagadSubscriptionService:
    def __init__(self, client=None, sms_sender=None, clock=None):
        self.nagad = client or NagadClient()
        self.sms_send = sms_sender or sms.send
        self.now = clock or bdtime.now

    # ============================================================ start (consent)
    def start(self, user, service_type, request_data=None):
        """Returns {'redirectURL': ...} for Nagad's consent page, {'isSubscribe': True} when already subscribed,
        or {'error': ...}."""
        event_id, game_name, fee = game_for(service_type)
        msisdn = user.username
        if Subscriptions.objects.filter(user=user, company_id=WORDLY_PORTAL, serviceType=service_type,
                                        status='SUCCEEDED').exists():
            return {'isSubscribe': True}

        live = (NagadSubscription.objects.filter(user=user, event_id=event_id, status__in=LIVE)
                .order_by('-id').first())
        if live and live.status in (S.ACTIVE, S.PAST_DUE):
            return {'isSubscribe': True}
        if live:
            # An earlier attempt the player did not finish on Nagad's page.
            live.status = S.FAILED
            live.save(update_fields=['status'])

        customer_id = customer_id_for(user.id, event_id)
        sub = NagadSubscription.objects.create(
            user=user, msisdn=msisdn, event_id=event_id, service_type=service_type, game_name=game_name,
            weekly_fee=fee, nagad_customer_id=customer_id,
            subscription_request_id=f'WD-{msisdn}-{event_id}-{uuid.uuid4()}',
            status=S.PENDING_AUTHORIZATION, created_at=self.now(), request_data=_clean_request_data(request_data),
        )

        if is_whitelisted(msisdn):
            # Internal numbers never see Nagad (same idea as bKash's LISTED_MOBILE sandbox route).
            sub.status = S.ACTIVE
            sub.activated_at = self.now()
            sub.paid_until = sub.next_charge_at = None
            sub.save()
            self._ledger_activate(sub, None)
            return {'isSubscribe': True}

        # Every new subscription asks for consent on Nagad's page. A leftover approval for this game (its cancel
        # did not reach Nagad) is removed first: Nagad refuses a second approval for one customerId (16_0006_118).
        leftover = active_token(customer_id, self.now())
        if leftover:
            try:
                if leftover.masked_account_no:
                    self.nagad.cancel_authorization(customer_id, leftover.masked_account_no,
                                                    tokens.unprotect(leftover.protected_token))
            except Exception:  # noqa: BLE001 - a leftover must never block a new subscription
                logger.warning('Could not cancel the old Nagad approval for %s.', customer_id, exc_info=True)
            leftover.revoked_at = self.now()
            leftover.save(update_fields=['revoked_at'])

        authorization = None
        error = None
        try:
            init = self.nagad.initialize(PURPOSE_TOKEN_GEN, crypto.new_order_id('AU'))
            authorization = NagadPayment.objects.create(
                subscription=sub, kind=NagadPaymentKind.AUTHORIZATION, order_id=init.order_id,
                payment_reference_id=init.payment_reference_id, amount=0, created_at=self.now())
            order = self.nagad.place_order(init, 0, customer_id=customer_id)
            if order.success and self.nagad.is_nagad_page(order.redirect_url):
                return {'redirectURL': order.redirect_url, 'subscriptionRequestId': sub.subscription_request_id}
            if order.success:
                logger.error('Nagad returned an authorization page we do not trust: %s', order.redirect_url)
            authorization.status_code = order.status_code
            authorization.message = _cut(order.message)
            error = friendly_error(order.reason or order.status_code)
        except Exception as exc:  # noqa: BLE001 - Nagad down / bad keys: tell the player, keep the site up
            logger.exception('Could not start Nagad authorization for subscription %s.', sub.id)
            error = friendly_error(getattr(exc, 'reason', None))
            if authorization is not None:
                authorization.message = _cut(str(exc))

        if authorization is not None:
            authorization.status = NagadPaymentState.FAILED
            authorization.completed_at = self.now()
            authorization.save()
        sub.status = S.FAILED
        sub.save(update_fields=['status'])
        return {'error': error or 'Nagad is not available right now. Please try again.'}

    # ============================================================ callback
    def handle_callback(self, q):
        """Nagad's redirect after its consent/OTP/PIN pages. Returns (subscription, outcome) or None for junk.

        The query alone is not trusted: the payment must be one we started, and the token must decrypt with our
        symmetric key (only Nagad has it). Safe to call more than once.
        Outcome: SUCCEEDED, PENDING, CANCELLED or FAILED.
        """
        def g(key):
            value = q.get(key)
            value = value.strip() if isinstance(value, str) else None
            return value or None

        payment_ref = g('payment_ref_id')
        if not payment_ref or not self.nagad.is_our_merchant(g('merchant')):
            return None
        payment = NagadPayment.objects.select_related('subscription').filter(payment_reference_id=payment_ref).first()
        if payment is None:
            return None
        sub = payment.subscription
        if g('order_id') and g('order_id') != payment.order_id:
            logger.warning('Nagad callback order id does not match payment %s.', payment_ref)
            return None

        if payment.kind == NagadPaymentKind.CHARGE:
            if payment.status == NagadPaymentState.PENDING:
                self.reconcile_charge(payment)
            sub.refresh_from_db()
            return sub, outcome(sub)

        with transaction.atomic():
            payment = NagadPayment.objects.select_for_update().get(pk=payment.pk)
            if payment.status != NagadPaymentState.PENDING:
                sub.refresh_from_db()
                return sub, outcome(sub)

            now = self.now()
            payment.status_code = g('status_code')
            payment.message = _cut(friendly_error(g('status_code')) or g('message'))
            payment.nagad_txn_id = g('issuer_payment_ref')
            payment.completed_at = now

            plain_token = None
            if g('status') == 'Success' and g('token') and g('customer_id') == sub.nagad_customer_id:
                try:
                    plain_token = self.nagad.decrypt_token(g('token'))
                except (ValueError, TypeError, UnicodeDecodeError):
                    logger.warning('Nagad callback token did not decrypt for payment %s.', payment_ref)

            if not plain_token:
                aborted = g('status') == 'Aborted' or g('status_code') == CANCELLED_CODE
                if g('status') == 'Success':
                    payment.message = "Nagad's answer could not be verified. Please try again."
                elif not payment.message:
                    payment.message = "You cancelled on Nagad's page." if aborted else 'Nagad approval did not go through.'
                if aborted:
                    payment.status_code = CANCELLED_CODE
                payment.status = NagadPaymentState.FAILED
                payment.save()
                sub.status = S.FAILED
                sub.save(update_fields=['status'])
                return sub, 'CANCELLED' if aborted else 'FAILED'

            payment.status = NagadPaymentState.SUCCEEDED
            payment.save()
            NagadToken.objects.filter(nagad_customer_id=sub.nagad_customer_id, revoked_at__isnull=True).update(revoked_at=now)
            NagadToken.objects.create(
                user=sub.user, nagad_customer_id=sub.nagad_customer_id, protected_token=tokens.protect(plain_token),
                masked_account_no=g('account_no'), expires_at=bdtime.parse_nagad_datetime(g('token_expiry_dt')),
                created_at=now)

        self.charge(sub)
        sub.refresh_from_db()
        return sub, outcome(sub)

    # ============================================================ charges
    def charge(self, sub):
        """Charges one week with the saved token: the first payment and every renewal."""
        first = sub.paid_until is None
        token = active_token(sub.nagad_customer_id, self.now())
        if token is None:
            self._fail_charge(sub, first)
            return None

        # Never two charges for one subscription at once: lock it, and skip while one is unresolved.
        with transaction.atomic():
            locked = NagadSubscription.objects.select_for_update().get(pk=sub.pk)
            if locked.status not in LIVE:
                return None
            if NagadPayment.objects.filter(subscription=locked, kind=NagadPaymentKind.CHARGE,
                                           status=NagadPaymentState.PENDING).exists():
                return None
            plain_token = tokens.unprotect(token.protected_token)

            # Renewals: ask Nagad first, so a known "no" does not create a failed transaction.
            if not first and token.masked_account_no:
                try:
                    eligible = self.nagad.check_eligibility(locked.nagad_customer_id, token.masked_account_no,
                                                            locked.weekly_fee, plain_token)
                except NagadError:
                    logger.warning('Nagad eligibility check failed for subscription %s.', locked.id, exc_info=True)
                    eligible = None
                if eligible is False:
                    logger.info('Nagad says subscription %s is not eligible for %s.', locked.id, locked.weekly_fee)
                    self._fail_charge(locked, first)
                    return None

            try:
                init = self.nagad.initialize(PURPOSE_TOKEN_TXN, crypto.new_order_id('DD'))
            except Exception:  # noqa: BLE001 - Initialize only opens a session: nothing was charged
                logger.exception('Nagad Initialize for a charge failed (subscription %s).', locked.id)
                self._fail_charge(locked, first)
                return None

            now = self.now()
            period_start = locked.paid_until if locked.paid_until and locked.paid_until > now else now
            payment = NagadPayment.objects.create(
                subscription=locked, kind=NagadPaymentKind.CHARGE, order_id=init.order_id,
                payment_reference_id=init.payment_reference_id, amount=locked.weekly_fee,
                period_start=period_start, period_end=period_start + datetime.timedelta(days=conf.RENEWAL_PERIOD_DAYS),
                created_at=now)

        try:
            result = self.nagad.place_order(init, sub.weekly_fee, token=plain_token)
        except Exception as exc:  # noqa: BLE001 - failed before sending (signing/keys): nothing was charged
            logger.exception('Nagad Place Order could not be sent (subscription %s).', sub.id)
            result = PlaceOrderResult(False, True, message=str(exc))

        payment.status_code = result.status_code
        payment.message = _cut(friendly_error(result.reason or result.status_code) or result.message)
        payment.nagad_txn_id = result.txn_id
        payment.save()

        if not result.definitive:
            # We do not know whether Nagad took the money. Ask now; the renewal job asks again later.
            self.reconcile_charge(payment)
            return payment

        if not result.success and result.reason in DEAD_TOKEN_REASONS:
            token.revoked_at = self.now()
            token.save(update_fields=['revoked_at'])
        self._settle_charge(payment, result.success)
        return payment

    def _settle_charge(self, payment, success):
        with transaction.atomic():
            payment = NagadPayment.objects.select_for_update().get(pk=payment.pk)
            if payment.status != NagadPaymentState.PENDING:
                return
            sub = NagadSubscription.objects.select_for_update().get(pk=payment.subscription_id)
            first = not NagadPayment.objects.filter(subscription=sub, kind=NagadPaymentKind.CHARGE,
                                                    status=NagadPaymentState.SUCCEEDED).exclude(pk=payment.pk).exists()
            payment.completed_at = self.now()
            payment.status = NagadPaymentState.SUCCEEDED if success else NagadPaymentState.FAILED
            payment.save()

            if not success:
                self._ledger_payment(sub, payment, 'FAILED_PAYMENT', first)
                if sub.status != S.CANCELLED:
                    self._fail_charge(sub, first)
                return

            # A late success after a cancel still gives the paid week, but does not restart renewals.
            if sub.status != S.CANCELLED:
                sub.status = S.ACTIVE
                sub.next_charge_at = payment.period_end
            if sub.paid_until is None or payment.period_end > sub.paid_until:
                sub.paid_until = payment.period_end
            sub.failed_renewals = 0
            activated = sub.activated_at is None
            if activated:
                sub.activated_at = payment.completed_at
            sub.save()
            if activated:
                self._ledger_activate(sub, payment)
            self._ledger_payment(sub, payment, 'SUCCEEDED_PAYMENT', first)

        self._notify(sub, conf.RENEWAL_PAID_TEMPLATE, sub.next_charge_at, SmsPurpose.RENEWAL_RESULT)
        if first:
            _send_conversions(sub)

    def reconcile_charge(self, payment):
        """Settles a pending charge with Check Payment Status. Leaves it pending while Nagad is still processing."""
        if payment.kind != NagadPaymentKind.CHARGE or payment.status != NagadPaymentState.PENDING:
            return
        try:
            status = self.nagad.verify(payment.payment_reference_id)
        except NagadError:
            logger.exception('Nagad Check Payment Status failed for %s.', payment.payment_reference_id)
            status = None
        if status is not None and status.order_id and status.order_id != payment.order_id:
            logger.error('Nagad status for %s is for order %s, expected %s.', payment.payment_reference_id,
                         status.order_id, payment.order_id)
            return
        if status is not None and status.is_success:
            payment.nagad_txn_id = payment.nagad_txn_id or status.issuer_payment_ref
            payment.status_code = status.status_code or payment.status_code
            payment.message = 'Successful Transaction'
            payment.save()
            self._settle_charge(payment, True)
        elif (status is not None and status.is_final_failure) or self.now() - payment.created_at > datetime.timedelta(hours=24):
            # A day without a final answer: Nagad's sessions are long gone, so it was not paid.
            payment.status_code = (status.status_code if status else None) or payment.status_code
            payment.message = payment.message or ('No answer from Nagad.' if status is None else f'Nagad status: {status.status}')
            payment.save()
            self._settle_charge(payment, False)

    def reconcile_pending(self):
        now = self.now()
        charges = (NagadPayment.objects.select_related('subscription')
                   .filter(kind=NagadPaymentKind.CHARGE, status=NagadPaymentState.PENDING,
                           created_at__lt=now - datetime.timedelta(minutes=2)).order_by('created_at')[:200])
        for payment in charges:
            self.reconcile_charge(payment)
        # Authorizations: without the callback there is no token, so an old pending one failed.
        NagadPayment.objects.filter(kind=NagadPaymentKind.AUTHORIZATION, status=NagadPaymentState.PENDING,
                                    created_at__lt=now - datetime.timedelta(hours=1)).update(
            status=NagadPaymentState.FAILED, completed_at=now, message="Not completed on Nagad's page.")

    def _fail_charge(self, sub, first):
        if first:
            sub.status = S.FAILED
            sub.save(update_fields=['status'])
            return
        sub.failed_renewals += 1
        retries = conf.RENEWAL_RETRY_AFTER_HOURS
        if sub.failed_renewals <= len(retries):
            sub.status = S.PAST_DUE
            sub.next_charge_at = self.now() + datetime.timedelta(hours=retries[sub.failed_renewals - 1])
            sub.save(update_fields=['status', 'failed_renewals', 'next_charge_at'])
            self._notify(sub, conf.RENEWAL_FAILED_TEMPLATE, sub.next_charge_at, SmsPurpose.RENEWAL_RESULT)
        else:
            sub.status = S.EXPIRED
            sub.next_charge_at = None
            sub.save(update_fields=['status', 'failed_renewals', 'next_charge_at'])
            self._ledger_end(sub, 'EXPIRED', 'Renewal failed too many times', 'SYSTEM')

    # ============================================================ cancel
    def cancel(self, sub, reason=None):
        """Stops renewals and reminders, writes the ledger CANCELLED row and revokes the token at Nagad."""
        with transaction.atomic():
            sub = NagadSubscription.objects.select_for_update().get(pk=sub.pk)
            sub.status = S.CANCELLED
            sub.cancelled_at = self.now()
            sub.cancel_reason = _cut(reason, 255)
            sub.next_charge_at = None
            sub.save()
            self._ledger_end(sub, 'CANCELLED', reason, 'CUSTOMER')

        still_live = NagadSubscription.objects.filter(nagad_customer_id=sub.nagad_customer_id, status__in=LIVE).exists()
        token = None if still_live else active_token(sub.nagad_customer_id, self.now())
        if token is not None:
            try:
                if token.masked_account_no and self.nagad.cancel_authorization(
                        sub.nagad_customer_id, token.masked_account_no, tokens.unprotect(token.protected_token)):
                    token.revoked_at = self.now()
                    token.save(update_fields=['revoked_at'])
            except Exception:  # noqa: BLE001 - our side is cancelled either way; the next subscribe retries
                logger.warning('Could not cancel the Nagad authorization for %s.', sub.nagad_customer_id, exc_info=True)
        return sub

    # ============================================================ jobs
    def send_reminders(self):
        """One SMS on the day before each renewal, from RENEWAL_REMINDER_TIME_OF_DAY Bangladesh time."""
        now = self.now()
        candidates = list(NagadSubscription.objects.filter(
            status=S.ACTIVE, next_charge_at__gt=now, next_charge_at__lte=now + datetime.timedelta(days=2)))
        sent = 0
        for sub in candidates:
            if sub.reminder_sent_for == sub.next_charge_at or reminder_due_at(sub.next_charge_at) > now:
                continue
            # The player may have unsubscribed since the list was read: reload right before sending.
            sub.refresh_from_db()
            if sub.status != S.ACTIVE or sub.next_charge_at is None or sub.reminder_sent_for == sub.next_charge_at:
                continue
            self._notify(sub, conf.RENEWAL_REMINDER_TEMPLATE, sub.next_charge_at, SmsPurpose.RENEWAL_REMINDER)
            NagadSubscription.objects.filter(pk=sub.pk, status=S.ACTIVE).update(reminder_sent_for=sub.next_charge_at)
            sent += 1
        return sent

    def renew_due(self):
        # First settle charges whose answer we never got, so nobody is charged twice.
        self.reconcile_pending()
        now = self.now()
        ids = list(NagadSubscription.objects.filter(status__in=(S.ACTIVE, S.PAST_DUE), next_charge_at__lte=now)
                   .values_list('id', flat=True))
        for sub_id in ids:
            sub = NagadSubscription.objects.get(pk=sub_id)
            if sub.status in (S.ACTIVE, S.PAST_DUE) and sub.next_charge_at and sub.next_charge_at <= now:
                self.charge(sub)
        # Players who never finished Nagad's pages (and no first charge is still being settled).
        stale = (NagadSubscription.objects.filter(status=S.PENDING_AUTHORIZATION, created_at__lt=now - datetime.timedelta(hours=1))
                 .exclude(payments__kind=NagadPaymentKind.CHARGE, payments__status=NagadPaymentState.PENDING))
        NagadSubscription.objects.filter(pk__in=list(stale.values_list('pk', flat=True))).update(status=S.FAILED)
        return len(ids)

    # ============================================================ ledger (bKash-era tables)
    def _ledger_activate(self, sub, payment):
        data = dict(sub.request_data or {})
        campaign = Campaign.objects.filter(id=data.get('qcid')).first() if str(data.get('qcid') or '').isdigit() else None
        click_id = None
        if campaign is not None:
            try:
                click_id = data.get(campaign.vendor.click_id_name)
            except AttributeError:
                click_id = data.get('click_id')
        now = self.now()
        ledger = Subscriptions.objects.create(
            user=sub.user, company_id=WORDLY_PORTAL, campaign=campaign, serviceType=sub.service_type,
            click_id=click_id, source=data.get('source'),
            SubscriptionID=LEDGER_SUBSCRIPTION_ID_BASE + sub.id, subscriptionRequestId=sub.subscription_request_id,
            paymentType='FIXED', subscriptionType='BASIC', amount=float(sub.weekly_fee), frequency='WEEKLY',
            startDate=now.date(), payerType='CUSTOMER', payer=sub.msisdn, currency='BDT',
            nextPaymentDate=sub.next_charge_at.date() if sub.next_charge_at else None,
            status='SUCCEEDED', subscriptionReference='NAGAD', enabled=True, active=True, verified=True,
            firstPaymentVerify=payment is not None, paymentStatus='SUCCEEDED_PAYMENT' if payment else None,
            request_data={**data, 'provider': 'NAGAD'},
        )
        NagadSubscription.objects.filter(pk=sub.pk).update(ledger_subscription_id=ledger.pk)
        sub.ledger_subscription_id = ledger.pk
        WebHook.objects.create(
            timeStamp=now, subscriptionRequestId=sub.subscription_request_id,
            subscriptionId=LEDGER_SUBSCRIPTION_ID_BASE + sub.id, subscriptionStatus='SUCCEEDED',
            nextPaymentDate=ledger.nextPaymentDate, payer=sub.msisdn, amount=float(sub.weekly_fee), frequency='WEEKLY',
            subscriptionReference='NAGAD', isVerified=True, redditEventSent=True, message='Nagad consent approved')
        # The live DB has a trigger on webhook_webhook that copies payer and amount from this row into
        # subscription_subscriptions, so the row carries the weekly fee (without it the amount becomes NULL).

    def _ledger_payment(self, sub, payment, payment_status, first):
        now = self.now()
        paid = payment_status == 'SUCCEEDED_PAYMENT'
        next_date = sub.next_charge_at.date() if sub.next_charge_at else None
        WebHook.objects.create(
            timeStamp=now, subscriptionRequestId=sub.subscription_request_id,
            subscriptionId=LEDGER_SUBSCRIPTION_ID_BASE + sub.id, paymentId=LEDGER_PAYMENT_ID_BASE + payment.id,
            paymentStatus=payment_status, dueDate=now.date(), nextPaymentDate=next_date,
            amount=float(payment.amount), trxId=(payment.nagad_txn_id or payment.order_id) if paid else None,
            trxDate=payment.completed_at if paid else None, firstPayment=first, payer=sub.msisdn, frequency='WEEKLY',
            subscriptionReference='NAGAD', isVerified=True, redditEventSent=True,
            message=_cut(payment.message, 255), errorCode=None if paid else payment.status_code)
        updates = {'paymentId': LEDGER_PAYMENT_ID_BASE + payment.id, 'paymentStatus': payment_status}
        if paid:
            updates.update(last_payment=now.date(), next_payment=next_date, nextPaymentDate=next_date)
        Subscriptions.objects.filter(subscriptionRequestId=sub.subscription_request_id, company_id=WORDLY_PORTAL).update(**updates)

    def _ledger_end(self, sub, status, reason, by):
        now = self.now()
        Subscriptions.objects.filter(subscriptionRequestId=sub.subscription_request_id, company_id=WORDLY_PORTAL).update(
            status='CANCELLED', enabled=False, active=False, expired=status == 'EXPIRED',
            cancelledBy=by, cancelledTime=now)
        if sub.activated_at is not None:
            WebHook.objects.create(
                timeStamp=now, subscriptionRequestId=sub.subscription_request_id,
                subscriptionId=LEDGER_SUBSCRIPTION_ID_BASE + sub.id, subscriptionStatus='CANCELLED',
                payer=sub.msisdn, frequency='WEEKLY', subscriptionReference='NAGAD', cancelledBy=by,
                isVerified=True, redditEventSent=True, message=_cut(reason or status, 255))

    # ============================================================ SMS
    def _notify(self, sub, template, date, purpose):
        phone = phones.normalize(sub.msisdn)
        if not phone:
            return
        text = (template.replace('{amount}', f'{sub.weekly_fee:.2f}'.rstrip('0').rstrip('.'))
                .replace('{game}', sub.game_name)
                .replace('{date}', date.strftime('%d %b %Y') if date else '')
                .replace('{url}', conf.RENEWAL_MANAGE_URL))
        try:
            self.sms_send(phone, text, purpose)
        except Exception:  # noqa: BLE001 - an SMS problem never undoes a payment
            logger.exception('SMS to %s failed (%s).', phone, purpose)


# ================================================================ helpers
def outcome(sub):
    if sub.status in (S.ACTIVE, S.PAST_DUE):
        return 'SUCCEEDED'
    if sub.status == S.PENDING_AUTHORIZATION:
        return 'PENDING'
    if sub.status == S.FAILED and NagadPayment.objects.filter(
            subscription=sub, kind=NagadPaymentKind.AUTHORIZATION, status_code=CANCELLED_CODE).exists():
        return 'CANCELLED'
    return 'FAILED'


def reminder_due_at(next_charge):
    """The day before the renewal, at RENEWAL_REMINDER_TIME_OF_DAY (Bangladesh time)."""
    day_before = next_charge.date() - datetime.timedelta(days=1)
    return datetime.datetime.combine(day_before, conf.RENEWAL_REMINDER_TIME_OF_DAY)


def active_token(customer_id, now):
    return (NagadToken.objects.filter(nagad_customer_id=customer_id, revoked_at__isnull=True)
            .exclude(expires_at__lte=now).order_by('-created_at').first())


def _cut(value, size=500):
    return None if value is None else str(value)[:size]


_KEEP_KEYS = ('qcid', 'click_id', 'source', 'portal', 'service_type', 'event_id', 'revlinkerid', 'tiktok_ip',
              'tiktok_user_agent', 'snap_landing_url', 'ttclid', 'ttp', 'fbclid', 'fbp', 'fbc', 'gclid', 'utm_source',
              'utm_medium', 'utm_campaign', 'tiktok_event_id', 'ScCid', 'rdt_cid', 'clickid', 'click', 'subid',
              'transaction_id', 'aff_sub', 'tid', 'cid')


def _clean_request_data(data):
    """Campaign/attribution parameters from the subscribe request, as the bKash flow saved them."""
    out = {}
    for key, value in dict(data or {}).items():
        if isinstance(value, (list, tuple)):
            value = value[0] if value else None
        if value is None or isinstance(value, (dict,)):
            continue
        if key in _KEEP_KEYS or len(out) < 40:
            out[str(key)[:60]] = str(value)[:500]
    return out


def _send_conversions(sub):
    """TikTok/Snap/Reddit events for a first payment, as the bKash webhook path did. Best effort."""
    try:
        from apps.subscription.tiktok_events import send_subscription_conversion_events
        ledger = Subscriptions.objects.filter(subscriptionRequestId=sub.subscription_request_id,
                                              company_id=WORDLY_PORTAL).first()
        if ledger is not None:
            send_subscription_conversion_events(ledger)
    except Exception:  # noqa: BLE001
        logger.warning('Conversion events failed for Nagad subscription %s.', sub.id, exc_info=True)
