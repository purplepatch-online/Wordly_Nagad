"""Unit tests for Nagad Direct Debit, renewals, reminders and OTP login.

Run: .venv/Scripts/python.exe manage.py test apps.nagad --settings=quiz_project.settings_test
"""
import base64
import datetime
import json
import tempfile
from decimal import Decimal
from unittest import mock

from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import pad
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.cms.models import Company
from apps.subscription.models import Subscriptions
from apps.webhook.models import WebHook

from . import conf, crypto, otp, service as service_module, tokens
from .client import NagadClient, NagadInit, PaymentStatus, PlaceOrderResult
from .models import (NagadPayment, NagadPaymentKind, NagadPaymentState, NagadSubscription,
                     NagadSubscriptionStatus as S, NagadToken, OtpCode, SmsLog, SmsPurpose)
from .service import NagadSubscriptionService, reminder_due_at

MERCHANT = '683002007104225'
SYM_KEY = '00112233445566778899aabbccddeeff'
SYM_IV = '0f0e0d0c0b0a09080706050403020100'
_TOKEN_DIR = tempfile.mkdtemp(prefix='nagad-token-keys-')


def encrypt_token(plain):
    cipher = AES.new(bytes.fromhex(SYM_KEY), AES.MODE_CBC, bytes.fromhex(SYM_IV))
    return cipher.encrypt(pad(plain.encode(), AES.block_size)).hex().upper()


class Clock:
    def __init__(self, start):
        self.value = start

    def __call__(self):
        return self.value

    def advance(self, **kwargs):
        self.value += datetime.timedelta(**kwargs)


class FakeNagad:
    """Stands in for NagadClient: no network."""

    def __init__(self):
        self.debits = []           # PlaceOrderResult to return for each debit, in order
        self.verify_result = None
        self.eligible = None
        self.cancelled = []
        self.place_calls = 0
        self.inits = 0

    def initialize(self, purpose, order_id):
        self.inits += 1
        return NagadInit(order_id, f'REF{self.inits:04d}', 'CHALLENGE')

    def place_order(self, init, amount, customer_id=None, token=None):
        self.place_calls += 1
        if token is None:
            return PlaceOrderResult(True, True, redirect_url='http://sandbox.mynagad.com:30001/consent/abc', status='Success')
        return self.debits.pop(0) if self.debits else PlaceOrderResult(True, True, status='Success',
                                                                       status_code='00_0000_000', txn_id='TXN1')

    def verify(self, ref):
        return self.verify_result

    def check_eligibility(self, *args):
        return self.eligible

    def cancel_authorization(self, customer_id, masked, token):
        self.cancelled.append(customer_id)
        return True

    @staticmethod
    def decrypt_token(hex_token):
        return crypto.decrypt_token(hex_token, SYM_KEY, SYM_IV)

    @staticmethod
    def is_our_merchant(mid):
        return mid == MERCHANT

    @staticmethod
    def is_nagad_page(url):
        return url.startswith('http://sandbox.mynagad.com:30001/')


# ===================================================================== crypto
class CryptoTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.merchant = RSA.generate(2048)
        cls.gateway = RSA.generate(2048)
        cls.other = RSA.generate(2048)

    def test_seal_and_open_round_trip(self):
        payload = crypto.to_json_bytes({'merchantId': MERCHANT, 'orderId': 'AU123', 'challenge': 'X'})
        # We seal for Nagad; Nagad answers sealed for us. Simulate Nagad's side with swapped keys.
        sensitive, signature = crypto.seal(payload, self.merchant.publickey(), self.gateway)
        self.assertEqual(crypto.open_sealed(sensitive, signature, self.merchant, self.gateway.publickey()), payload)

    def test_bad_signature_is_rejected(self):
        payload = crypto.to_json_bytes({'paymentReferenceId': 'R1', 'challenge': 'C'})
        sensitive, signature = crypto.seal(payload, self.merchant.publickey(), self.other)  # signed by someone else
        self.assertIsNone(crypto.open_sealed(sensitive, signature, self.merchant, self.gateway.publickey()))
        self.assertIsNone(crypto.open_sealed('not-base64!!', signature, self.merchant, self.gateway.publickey()))

    def test_keys_load_from_base64_der_and_pem(self):
        der = base64.b64encode(self.merchant.export_key('DER', pkcs=8)).decode()
        pem = self.gateway.publickey().export_key().decode()
        self.assertTrue(crypto.read_key(der).has_private())
        self.assertFalse(crypto.read_key(pem).has_private())

    def test_token_decryption(self):
        self.assertEqual(crypto.decrypt_token(encrypt_token('TOKEN-123'), SYM_KEY, SYM_IV), 'TOKEN-123')
        with self.assertRaises(ValueError):
            crypto.decrypt_token('00ff', SYM_KEY, SYM_IV)

    def test_initialize_rejects_unsigned_answer(self):
        merchant_b64 = base64.b64encode(self.merchant.export_key('DER', pkcs=8)).decode()
        gateway_b64 = base64.b64encode(self.gateway.publickey().export_key('DER')).decode()
        fields = crypto.to_json_bytes({'paymentReferenceId': 'R1', 'challenge': 'C'})
        good = crypto.seal(fields, self.merchant.publickey(), self.gateway)
        forged = crypto.seal(fields, self.merchant.publickey(), self.other)

        def answer(sealed):
            response = mock.Mock(ok=True, status_code=200, headers={})
            response.json.return_value = {'sensitiveData': sealed[0], 'signature': sealed[1]}
            return response

        with mock.patch.multiple(conf, NAGAD_MERCHANT_ID=MERCHANT, NAGAD_MERCHANT_PRIVATE_KEY=merchant_b64,
                                 NAGAD_GATEWAY_PUBLIC_KEY=gateway_b64):
            session = mock.Mock()
            session.request.return_value = answer(good)
            init = NagadClient(session).initialize('DIRECT_DEBIT_TOKEN_GEN', 'AU1')
            self.assertEqual((init.payment_reference_id, init.challenge), ('R1', 'C'))
            sent = json.loads(session.request.call_args.kwargs['data'])
            self.assertEqual(set(sent), {'dateTime', 'sensitiveData', 'signature'})
            session.request.return_value = answer(forged)
            with self.assertRaisesMessage(Exception, 'signature is not from Nagad'):
                NagadClient(session).initialize('DIRECT_DEBIT_TOKEN_GEN', 'AU2')

    def test_only_nagad_pages_are_followed(self):
        with mock.patch.object(conf, 'NAGAD_BASE_URL', 'http://sandbox.mynagad.com:30001'):
            self.assertTrue(NagadClient.is_nagad_page('http://sandbox.mynagad.com:30001/x'))
            self.assertTrue(NagadClient.is_nagad_page('https://api.mynagad.com/consent'))
            self.assertFalse(NagadClient.is_nagad_page('https://evil.example.com/mynagad.com'))
            self.assertFalse(NagadClient.is_nagad_page('https://user@api.mynagad.com/'))
            self.assertFalse(NagadClient.is_nagad_page('http://api.mynagad.com/'))


# ===================================================================== subscriptions
@override_settings(DEBUG=False)
class SubscriptionTests(TestCase):
    def setUp(self):
        self.patches = [mock.patch.object(conf, 'NAGAD_TOKEN_KEY_DIR', _TOKEN_DIR),
                        mock.patch.object(conf, 'WHITELIST_NUMBERS', [])]
        for p in self.patches:
            p.start()
        Company.objects.create(id=18, email='wordly@example.com', name='Wordly', msisdn=18)
        self.user = User.objects.create(username='1712345678')
        self.clock = Clock(datetime.datetime(2026, 12, 13, 12, 0, 0))
        self.nagad = FakeNagad()
        self.sms = []
        self.svc = NagadSubscriptionService(client=self.nagad, sms_sender=self._sms, clock=self.clock)

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def _sms(self, phone, text, purpose):
        self.sms.append((phone, text, purpose))

    def _approve(self, service_type='SpellingBee'):
        start = self.svc.start(self.user, service_type, {'qcid': None, 'source': 'test'})
        self.assertIn('redirectURL', start)
        sub = NagadSubscription.objects.get()
        auth = NagadPayment.objects.get(kind=NagadPaymentKind.AUTHORIZATION)
        q = {'merchant': MERCHANT, 'order_id': auth.order_id, 'payment_ref_id': auth.payment_reference_id,
             'status': 'Success', 'status_code': '00_0000_000', 'customer_id': sub.nagad_customer_id,
             'token': encrypt_token('PLAIN-TOKEN'), 'account_no': '017*****678', 'token_expiry_dt': '20291231235959'}
        return sub, q

    def test_success_activates_and_writes_ledger(self):
        sub, q = self._approve()
        self.assertEqual(sub.nagad_customer_id, f'WD{self.user.id}E134')
        result_sub, state = self.svc.handle_callback(q)
        self.assertEqual(state, 'SUCCEEDED')
        sub.refresh_from_db()
        self.assertEqual(sub.status, S.ACTIVE)
        self.assertEqual(sub.paid_until, self.clock() + datetime.timedelta(days=7))
        self.assertEqual(sub.next_charge_at, sub.paid_until)
        token = NagadToken.objects.get()
        self.assertNotIn('PLAIN-TOKEN', token.protected_token)
        self.assertEqual(tokens.unprotect(token.protected_token), 'PLAIN-TOKEN')
        ledger = Subscriptions.objects.get()
        self.assertEqual((ledger.status, ledger.serviceType, ledger.company_id, ledger.verified), ('SUCCEEDED', 'SpellingBee', 18, True))
        self.assertTrue(WebHook.objects.filter(subscriptionStatus='SUCCEEDED').exists())
        paid = WebHook.objects.get(paymentStatus='SUCCEEDED_PAYMENT')
        self.assertEqual((paid.amount, paid.firstPayment), (40.0, True))
        self.assertEqual(len(self.sms), 1)
        self.assertIn('was paid with Nagad', self.sms[0][1])
        # A second callback (refresh / replay) changes nothing.
        self.svc.handle_callback(q)
        self.assertEqual(NagadPayment.objects.filter(kind=NagadPaymentKind.CHARGE).count(), 1)
        # The existing "is subscribed" check sees it.
        from apps.subscription.wordly_status import get_subscription_status_list, wordly_subscription_verify
        self.assertTrue(wordly_subscription_verify(self.user, 18, 'SpellingBee'))
        self.assertFalse(wordly_subscription_verify(self.user, 18, 'MemoryMatch'))
        flags = get_subscription_status_list(self.user)
        self.assertTrue(flags['spellingbee'])
        self.assertFalse(flags['wordly'])

    def test_aborted_is_cancelled(self):
        sub, q = self._approve()
        q.update(status='Aborted', status_code='9999', token='')
        _, state = self.svc.handle_callback(q)
        self.assertEqual(state, 'CANCELLED')
        sub.refresh_from_db()
        self.assertEqual(sub.status, S.FAILED)
        self.assertFalse(Subscriptions.objects.exists())

    def test_junk_and_forged_callbacks(self):
        sub, q = self._approve()
        self.assertIsNone(self.svc.handle_callback({}))
        self.assertIsNone(self.svc.handle_callback({**q, 'merchant': '999999999999999'}))
        self.assertIsNone(self.svc.handle_callback({**q, 'payment_ref_id': 'nope'}))
        # Success claimed, but the token is not encrypted with our key: FAILED.
        _, state = self.svc.handle_callback({**q, 'token': 'ABCDEF'})
        self.assertEqual(state, 'FAILED')
        self.assertFalse(NagadToken.objects.exists())

    def test_wrong_customer_fails(self):
        sub, q = self._approve()
        _, state = self.svc.handle_callback({**q, 'customer_id': 'WD999E134'})
        self.assertEqual(state, 'FAILED')

    def test_first_charge_failure_fails_subscription(self):
        sub, q = self._approve()
        self.nagad.debits = [PlaceOrderResult(False, True, status='Failed', status_code='16_0006_106',
                                              reason='16_0006_106')]
        _, state = self.svc.handle_callback(q)
        self.assertEqual(state, 'FAILED')
        self.assertFalse(Subscriptions.objects.filter(status='SUCCEEDED').exists())
        self.assertEqual(NagadPayment.objects.get(kind=NagadPaymentKind.CHARGE).message,
                         'Not enough balance in your Nagad account.')

    def test_renewal_success_and_retry_schedule_then_expiry(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        # Week 2 renews.
        self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        self.svc.renew_due()
        sub.refresh_from_db()
        self.assertEqual(sub.status, S.ACTIVE)
        self.assertEqual(WebHook.objects.filter(paymentStatus='SUCCEEDED_PAYMENT').count(), 2)
        self.assertFalse(WebHook.objects.filter(paymentStatus='SUCCEEDED_PAYMENT', firstPayment=False).count() != 1)

        # Week 3 fails: retries after 6 h, 24 h, 48 h, then expires.
        failed = PlaceOrderResult(False, True, status='Failed', status_code='16_0006_106', reason='16_0006_106')
        self.nagad.debits = [failed, failed, failed, failed]
        self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        for hours in (6, 24, 48):
            before = self.clock()
            self.svc.renew_due()
            sub.refresh_from_db()
            self.assertEqual(sub.status, S.PAST_DUE)
            self.assertEqual(sub.next_charge_at, before + datetime.timedelta(hours=hours))
            self.assertIn('could not take', self.sms[-1][1])
            self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        self.svc.renew_due()
        sub.refresh_from_db()
        self.assertEqual(sub.status, S.EXPIRED)
        self.assertIsNone(sub.next_charge_at)
        self.assertEqual(Subscriptions.objects.get().status, 'CANCELLED')
        self.assertTrue(WebHook.objects.filter(subscriptionStatus='CANCELLED').exists())

    def test_no_double_charge_when_result_unknown(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        self.nagad.debits = [PlaceOrderResult(False, False, message='No answer from Nagad.')]
        self.nagad.verify_result = None  # Nagad cannot say yet
        self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        self.svc.renew_due()
        pending = NagadPayment.objects.get(kind=NagadPaymentKind.CHARGE, status=NagadPaymentState.PENDING)
        calls = self.nagad.place_calls
        # Next runs must not place a second debit while the first is unresolved.
        self.clock.advance(minutes=15)
        self.svc.renew_due()
        self.svc.charge(NagadSubscription.objects.get())
        self.assertEqual(self.nagad.place_calls, calls)
        # Nagad then confirms the first one went through: settled once, week extended.
        self.nagad.verify_result = PaymentStatus('Success', '00_0000_000', pending.order_id, 'ISS1', '40.00')
        self.clock.advance(minutes=15)
        self.svc.renew_due()
        pending.refresh_from_db()
        self.assertEqual(pending.status, NagadPaymentState.SUCCEEDED)
        self.assertEqual(NagadPayment.objects.filter(kind=NagadPaymentKind.CHARGE).count(), 2)
        self.assertEqual(NagadSubscription.objects.get().status, S.ACTIVE)

    def test_unknown_result_older_than_a_day_counts_as_failed(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        self.nagad.debits = [PlaceOrderResult(False, False)]
        self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        self.svc.renew_due()
        self.clock.advance(hours=25)
        self.svc.renew_due()
        self.assertFalse(NagadPayment.objects.filter(status=NagadPaymentState.PENDING, kind=NagadPaymentKind.CHARGE).exists())

    def test_reminder_sent_once_and_skipped_after_unsubscribe(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        self.sms.clear()
        due = reminder_due_at(sub.next_charge_at)
        self.assertEqual(due, datetime.datetime.combine(sub.next_charge_at.date() - datetime.timedelta(days=1),
                                                        datetime.time(10, 0)))
        self.clock.value = due - datetime.timedelta(minutes=1)
        self.assertEqual(self.svc.send_reminders(), 0)
        self.clock.value = due + datetime.timedelta(minutes=1)
        self.assertEqual(self.svc.send_reminders(), 1)
        self.assertIn('renews tomorrow', self.sms[0][1])
        self.assertEqual(self.sms[0][2], SmsPurpose.RENEWAL_REMINDER)
        self.assertEqual(self.svc.send_reminders(), 0)  # once only
        self.assertEqual(len(self.sms), 1)

        # Next week, the player unsubscribes before the reminder time: no reminder.
        self.clock.value = sub.next_charge_at + datetime.timedelta(minutes=1)
        self.svc.renew_due()
        sub.refresh_from_db()
        self.svc.cancel(sub, 'test')
        self.clock.value = reminder_due_at(sub.paid_until) + datetime.timedelta(minutes=1)
        self.sms.clear()
        self.assertEqual(self.svc.send_reminders(), 0)
        self.assertEqual(self.sms, [])

    def test_reminder_skipped_when_cancelled_between_listing_and_sending(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        self.clock.value = reminder_due_at(sub.next_charge_at) + datetime.timedelta(minutes=1)
        original = NagadSubscription.refresh_from_db

        def cancel_then_reload(instance, *args, **kwargs):
            NagadSubscription.objects.filter(pk=instance.pk).update(status=S.CANCELLED, next_charge_at=None)
            return original(instance, *args, **kwargs)

        self.sms.clear()
        with mock.patch.object(NagadSubscription, 'refresh_from_db', cancel_then_reload):
            self.assertEqual(self.svc.send_reminders(), 0)
        self.assertEqual(self.sms, [])

    def test_cancel_stops_charges_and_revokes_token(self):
        sub, q = self._approve()
        self.svc.handle_callback(q)
        sub.refresh_from_db()
        self.svc.cancel(sub, 'too expensive')
        sub.refresh_from_db()
        self.assertEqual(sub.status, S.CANCELLED)
        self.assertIsNone(sub.next_charge_at)
        self.assertEqual(sub.cancel_reason, 'too expensive')
        self.assertEqual(self.nagad.cancelled, [sub.nagad_customer_id])
        self.assertIsNotNone(NagadToken.objects.get().revoked_at)
        self.assertEqual(Subscriptions.objects.get().status, 'CANCELLED')
        calls = self.nagad.place_calls
        self.clock.advance(days=8)
        self.svc.renew_due()
        self.assertEqual(self.nagad.place_calls, calls)

    def test_each_game_needs_its_own_consent(self):
        sub, q = self._approve('SpellingBee')
        self.svc.handle_callback(q)
        start = self.svc.start(self.user, 'MemoryMatch', {})
        self.assertIn('redirectURL', start)
        self.assertEqual(NagadSubscription.objects.filter(status=S.PENDING_AUTHORIZATION).get().nagad_customer_id,
                         f'WD{self.user.id}E151')
        self.assertEqual(self.svc.start(self.user, 'SpellingBee', {}), {'isSubscribe': True})

    def test_leftover_token_is_cancelled_before_new_consent(self):
        NagadToken.objects.create(user=self.user, nagad_customer_id=f'WD{self.user.id}E134',
                                  protected_token=tokens.protect('OLD'), masked_account_no='017***',
                                  created_at=self.clock())
        self.svc.start(self.user, 'SpellingBee', {})
        self.assertEqual(self.nagad.cancelled, [f'WD{self.user.id}E134'])
        self.assertIsNotNone(NagadToken.objects.get().revoked_at)

    def test_stale_pending_authorization_fails_after_an_hour(self):
        self.svc.start(self.user, 'Wordly', {})
        self.clock.advance(minutes=61)
        self.svc.renew_due()
        self.assertEqual(NagadSubscription.objects.get().status, S.FAILED)


# ===================================================================== OTP
class OtpTests(TestCase):
    def setUp(self):
        self.sent = []
        self.now = datetime.datetime(2026, 12, 13, 12, 0, 0)

    def _sender(self, phone, text, purpose):
        self.sent.append(text)
        return mock.Mock(accepted=True)

    def _code(self):
        return self.sent[-1].split('code is ')[1][:6]

    def test_resend_wait_doubles(self):
        waits = [otp.resend_wait(n, 30).total_seconds() for n in range(0, 6)]
        self.assertEqual(waits, [0, 30, 60, 120, 240, 480])

    def test_send_verify_and_doubling(self):
        phone = '8801712345678'
        start = self.now
        self.assertEqual(otp.send_code(phone, start, now=self.now, sender=self._sender), otp.SENT)
        self.assertNotIn(self._code(), ''.join(OtpCode.objects.values_list('code_hash', flat=True)))
        self.assertEqual(otp.send_code(phone, start, now=self.now + datetime.timedelta(seconds=29), sender=self._sender), otp.TOO_SOON)
        t = self.now + datetime.timedelta(seconds=30)
        self.assertEqual(otp.send_code(phone, start, now=t, sender=self._sender), otp.SENT)
        self.assertEqual(otp.send_code(phone, start, now=t + datetime.timedelta(seconds=59), sender=self._sender), otp.TOO_SOON)
        self.assertEqual(otp.send_code(phone, start, now=t + datetime.timedelta(seconds=60), sender=self._sender), otp.SENT)
        self.assertEqual(otp.verify_code(phone, self._code(), now=t + datetime.timedelta(seconds=61)), otp.VALID)
        self.assertEqual(otp.verify_code(phone, self._code(), now=t + datetime.timedelta(seconds=62)), otp.INVALID)  # used

    def test_expiry(self):
        phone = '8801712345679'
        otp.send_code(phone, self.now, now=self.now, sender=self._sender)
        self.assertEqual(otp.verify_code(phone, self._code(), now=self.now + datetime.timedelta(minutes=5, seconds=1)), otp.EXPIRED)

    def test_max_attempts(self):
        phone = '8801712345670'
        otp.send_code(phone, self.now, now=self.now, sender=self._sender)
        code = self._code()
        wrong = '000000' if code != '000000' else '111111'
        results = [otp.verify_code(phone, wrong, now=self.now) for _ in range(5)]
        self.assertEqual(results[:4], [otp.INVALID] * 4)
        self.assertEqual(results[4], otp.TOO_MANY_ATTEMPTS)
        self.assertEqual(otp.verify_code(phone, code, now=self.now), otp.TOO_MANY_ATTEMPTS)

    def test_hourly_limit(self):
        phone = '8801712345671'
        for i in range(6):
            # each code starts a new login, so no resend wait applies
            t = self.now + datetime.timedelta(minutes=i)
            self.assertEqual(otp.send_code(phone, t, now=t, sender=self._sender), otp.SENT)
        t = self.now + datetime.timedelta(minutes=7)
        self.assertEqual(otp.send_code(phone, t, now=t, sender=self._sender), otp.TOO_MANY)
        t = self.now + datetime.timedelta(minutes=61)
        self.assertEqual(otp.send_code(phone, t, now=t, sender=self._sender), otp.SENT)

    def test_sms_log_never_stores_the_code(self):
        from . import sms
        with mock.patch.object(conf, 'REVE_SMS_LOG_ONLY', True):
            otp.send_code('8801712345672', self.now, now=self.now)
        log = SmsLog.objects.get()
        self.assertEqual(log.purpose, SmsPurpose.OTP)
        self.assertIsNone(log.text)

    def test_reve_response_parsing(self):
        from . import sms
        self.assertTrue(sms.parse('{"Status":"0","Text":"ACCEPTD","Message_ID":"123"}').accepted)
        self.assertFalse(sms.parse('{"Status":"109","Text":"Invalid"}').accepted)


# ===================================================================== HTTP
@override_settings(DEBUG=False)
class HttpTests(TestCase):
    def setUp(self):
        cache.clear()
        Company.objects.create(id=18, email='wordly@example.com', name='Wordly', msisdn=18)
        self.api = APIClient()
        self.user = User.objects.create(username='1712345600')
        self.token = Token.objects.create(user=self.user)

    def test_callback_with_junk_goes_to_failed(self):
        response = self.api.get('/nagad/callback?foo=bar&amp;status=Success')
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response['Location'].endswith('/Status?status=FAILED'))

    def test_status_page_reads_the_database(self):
        self.api.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        self.assertEqual(self.api.get('/nagad/status/?eventId=134').json()['status'], 'FAILED')
        NagadSubscription.objects.create(user=self.user, msisdn='1712345600', event_id=134, service_type='SpellingBee',
                                         game_name='Spelling Bee', weekly_fee=Decimal('40'), nagad_customer_id='x',
                                         subscription_request_id='r1', status=S.PENDING_AUTHORIZATION,
                                         created_at=datetime.datetime.now())
        self.assertEqual(self.api.get('/nagad/status/?eventId=134').json()['status'], 'PENDING')
        NagadSubscription.objects.update(status=S.ACTIVE)
        self.assertEqual(self.api.get('/nagad/status/?eventId=134').json()['status'], 'SUCCEEDED')

    def test_login_without_code_is_closed(self):
        response = self.api.post('/api/login/', {'msisdn': '01712345600', 'portal': 18}, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertTrue(response.json()['otpRequired'])

    def test_otp_login_flow(self):
        with mock.patch.object(conf, 'REVE_SMS_LOG_ONLY', True), \
                mock.patch('apps.nagad.otp.secrets.randbelow', return_value=123456):
            sent = self.api.post('/api/otp/send/', {'msisdn': '01712345600'}, format='json')
            self.assertEqual(sent.status_code, 200)
            self.assertEqual(sent.json()['verifyUrl'], '/Account/VerifyOtp')
            self.assertEqual(sent.json()['resendIn'], 30)
            again = self.api.post('/api/otp/send/', {'msisdn': '01712345600'}, format='json')
            self.assertEqual(again.status_code, 429)
            bad = self.api.post('/api/otp/verify/', {'msisdn': '01712345600', 'code': '000000', 'portal': 18}, format='json')
            self.assertEqual(bad.status_code, 400)
            good = self.api.post('/api/otp/verify/', {'msisdn': '01712345600', 'code': '123456', 'portal': 18}, format='json')
        self.assertEqual(good.status_code, 200, good.content)
        self.assertEqual(good.json()['token'], self.token.key)

    def test_login_flags_count_only_nagad_subscriptions(self):
        from api.accounts.views import ParticipantLoginView  # noqa: F401 - not routed on its own
        Subscriptions.objects.create(user=self.user, company_id=18, serviceType='Wordly', status='SUCCEEDED',
                                     subscriptionRequestId='old-bkash', verified=True)
        Subscriptions.objects.create(user=self.user, company_id=18, serviceType='SpellingBee', status='SUCCEEDED',
                                     subscriptionRequestId='nagad-1', subscriptionReference='NAGAD', verified=True)
        with mock.patch.object(conf, 'REVE_SMS_LOG_ONLY', True), \
                mock.patch('apps.nagad.otp.secrets.randbelow', return_value=123456):
            self.api.post('/api/otp/send/', {'msisdn': '01712345600'}, format='json')
            body = self.api.post('/api/otp/verify/', {'msisdn': '01712345600', 'code': '123456'}, format='json').json()
        self.assertTrue(body['isSubscribeSpellingBee'])
        self.assertFalse(body['isSubscribeWordly'])  # a bKash subscription does not pay for Wordly on Nagad
        self.assertEqual(self.api.post('/api/login_platform/', {'msisdn': '01712345600'}, format='json').status_code, 403)

    def test_otp_rate_limit_per_ip(self):
        codes = [self.api.post('/api/otp/send/', {'msisdn': 'bad'}, format='json').status_code for _ in range(11)]
        self.assertEqual(codes[:10], [400] * 10)
        self.assertEqual(codes[10], 429)

    def test_jobs_url_needs_the_token(self):
        self.assertEqual(self.api.get('/nagad/jobs/nagad-renewals/').status_code, 403)
        ok = self.api.get('/nagad/jobs/nagad-renewals/?token=test-jobs-token')
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()['ran'])

    def test_unsubscribe_endpoint(self):
        self.api.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        missing = self.api.get('/wordly/subscription/cancel/?portal=18&serviceType=Wordly&reason=x')
        self.assertEqual(missing.status_code, 404)


class PassbackTests(TestCase):
    """The ad-network passback crons still work from the rows Nagad writes."""

    def setUp(self):
        from apps.campaign.models import Adnetwork, Campaign
        Company.objects.create(id=18, email='wordly@example.com', name='Wordly', msisdn=18)
        self.user = User.objects.create(username='1712345601')
        vendor = Adnetwork.objects.create(name='net', description='', passback_url='https://ads.example/pb?click={click_id}')
        self.campaign = Campaign.objects.create(name='c', vendor=vendor, campaign_type='cpa', service=18)
        self.sub = Subscriptions.objects.create(
            user=self.user, company_id=18, serviceType='Wordly', status='SUCCEEDED', verified=True,
            subscriptionRequestId='nagad-9', subscriptionReference='NAGAD', SubscriptionID=1900000009,
            campaign=self.campaign, click_id='abc', isPassback=False)

    def test_passback_waits_for_the_first_charge_then_fires_once(self):
        from apps.subscription.views import send_passback
        with mock.patch('apps.subscription.views.requests.get') as get:
            get.return_value.status_code = 200
            self.assertFalse(send_passback(self.sub))
            WebHook.objects.create(timeStamp=datetime.datetime.now(), subscriptionId=1900000009,
                                   paymentStatus='SUCCEEDED_PAYMENT', paymentId=77)
            self.assertTrue(send_passback(self.sub))
            self.assertFalse(send_passback(self.sub))
        self.assertEqual(get.call_count, 1)
        self.sub.refresh_from_db()
        self.assertTrue(self.sub.isPassback and self.sub.firstPaymentVerify)
