"""Nagad Direct Debit Payment API (guide v1.5, API v-4.0.1).

Check Out Initialize, Place Order, Check Payment Eligibility, Cancel Authorization, Check Payment Status
and the callback token decryption. Ported from ArcadeRush (Services/Nagad/NagadClient.cs).
"""
import json
import logging
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional
from urllib.parse import quote, urlparse

import requests

from . import bdtime, conf, crypto

logger = logging.getLogger(__name__)

PURPOSE_TOKEN_GEN = 'DIRECT_DEBIT_TOKEN_GEN'   # consent page; amount is always 0
PURPOSE_TOKEN_TXN = 'DIRECT_DEBIT_TOKEN_TXN'   # debit with a saved token, no customer interaction

SUCCESS_CODE = '00_0000_000'
# Guide 4.5.2: on these errors the merchant must delete the stored token.
DEAD_TOKEN_REASONS = {'16_0006_078', '16_0006_079', '16_0006_090', '16_0006_091'}
FINAL_FAILURES = {'Failed', 'Aborted', 'InvalidRequest', 'Fraud', 'UnKnownFailed', 'Cancelled'}

TIMEOUT = (5, 30)


class NagadError(Exception):
    def __init__(self, message, reason=None):
        super().__init__(message)
        self.reason = reason


@dataclass
class NagadInit:
    order_id: str
    payment_reference_id: str
    challenge: str


@dataclass
class PlaceOrderResult:
    success: bool
    definitive: bool          # False: we cannot tell whether Nagad took the money -> check status later
    redirect_url: Optional[str] = None
    status: Optional[str] = None
    status_code: Optional[str] = None
    message: Optional[str] = None
    txn_id: Optional[str] = None
    reason: Optional[str] = None


@dataclass
class PaymentStatus:
    status: str
    status_code: Optional[str] = None
    order_id: Optional[str] = None
    issuer_payment_ref: Optional[str] = None
    amount: Optional[str] = None

    @property
    def is_success(self):
        return self.status == 'Success'

    @property
    def is_final_failure(self):
        return self.status in FINAL_FAILURES


def _opt(obj, name):
    if isinstance(obj, dict):
        value = obj.get(name)
        if isinstance(value, str):
            value = value.strip()
            return value or None
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return str(value)
    return None


def _parse_error(body):
    try:
        data = json.loads(body)
    except (ValueError, TypeError):
        return None, None, None
    return _opt(data, 'reason'), _opt(data, 'message'), _opt(data, 'devMessage')


def _amount(value):
    return f'{Decimal(value):.2f}'


class NagadClient:
    def __init__(self, session=None):
        self.http = session or requests.Session()

    # ------------------------------------------------------------ config
    @property
    def merchant_id(self):
        mid = (conf.NAGAD_MERCHANT_ID or '').strip()
        if len(mid) != 15 or not mid.isdigit():
            raise NagadError('NAGAD_MERCHANT_ID must be the 15-digit merchant id.')
        return mid

    def _keys(self):
        return crypto.read_key(conf.NAGAD_MERCHANT_PRIVATE_KEY), crypto.read_key(conf.NAGAD_GATEWAY_PUBLIC_KEY)

    def _seal(self, payload):
        merchant, gateway = self._keys()
        return crypto.seal(crypto.to_json_bytes(payload), gateway, merchant)

    def _send(self, method, path, body=None, token=None):
        url = conf.NAGAD_BASE_URL.rstrip('/') + '/api/dfs/' + path
        headers = {
            'X-KM-IP-V4': conf.NAGAD_CLIENT_IP_V4,
            'X-KM-Client-Type': conf.NAGAD_CLIENT_TYPE,
            'X-KM-Api-Version': conf.NAGAD_API_VERSION,
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }
        if token is not None:
            headers['X-KM-Payment-Token'] = token
        data = json.dumps(body, separators=(',', ':')) if body is not None else None
        response = self.http.request(method, url, data=data, headers=headers, timeout=TIMEOUT)
        correlation = response.headers.get('x-km-correlation-id')
        if correlation:
            logger.debug('Nagad %s %s: correlation id %s', method, path.split('?')[0], correlation)
        return response

    # ------------------------------------------------------------ 5.3 Check Out Initialize
    def initialize(self, purpose, order_id):
        date_time = bdtime.nagad_datetime()
        sensitive, signature = self._seal({
            'merchantId': self.merchant_id, 'datetime': date_time,
            'orderId': order_id, 'challenge': crypto.new_challenge(),
        })
        path = (f'check-out/initialize/{self.merchant_id}/{order_id}'
                f'?locale={quote(conf.NAGAD_LOCALE)}&purpose={purpose}')
        response = self._send('POST', path, {'dateTime': date_time, 'sensitiveData': sensitive, 'signature': signature})
        if not response.ok:
            reason, message, dev = _parse_error(response.text)
            logger.warning('Nagad Initialize (%s) failed: HTTP %s %s %s %s', purpose, response.status_code, reason, message, dev)
            raise NagadError(f'Initialize failed ({response.status_code}): {reason} {message}', reason)
        try:
            result = response.json()
        except ValueError as exc:
            raise NagadError('Initialize answer is not JSON.') from exc
        merchant, gateway = self._keys()
        opened = crypto.open_sealed(_opt(result, 'sensitiveData') or '', _opt(result, 'signature') or '', merchant, gateway)
        if opened is None:
            raise NagadError('Initialize response signature is not from Nagad.')
        fields = json.loads(opened)
        ref, challenge = _opt(fields, 'paymentReferenceId'), _opt(fields, 'challenge')
        if not ref or not challenge:
            raise NagadError('Initialize response is missing paymentReferenceId or challenge.')
        return NagadInit(order_id, ref, challenge)

    # ------------------------------------------------------------ 5.4 Place Order
    def place_order(self, init, amount, customer_id=None, token=None):
        """Authorization: amount 0 + customerId, no token. Debit: amount + decrypted token (X-KM-Payment-Token).

        For a debit this never raises once the request may have reached Nagad: it returns definitive=False instead.
        """
        debit = token is not None
        payload = {
            'merchantId': self.merchant_id,
            'orderId': init.order_id,
            'amount': _amount(amount) if debit else '0',
            'currencyCode': '050',
            'challenge': init.challenge,
        }
        if not debit:
            if not customer_id:
                raise ValueError('Authorization needs a customerId.')
            payload['customerId'] = customer_id
        sensitive, signature = self._seal(payload)
        request_body = {'sensitiveData': sensitive, 'signature': signature,
                        'merchantCallbackURL': conf.NAGAD_CALLBACK_URL or None}
        try:
            response = self._send('POST', 'check-out/complete/' + quote(init.payment_reference_id, safe=''),
                                  request_body, token)
        except requests.RequestException:
            if not debit:
                raise
            logger.warning('Nagad Place Order (Direct Debit) for %s got no answer.', init.order_id)
            return PlaceOrderResult(False, False, message='No answer from Nagad.')

        try:
            root = response.json()
        except ValueError:
            logger.warning('Nagad Place Order for %s: HTTP %s with a body that is not JSON.', init.order_id, response.status_code)
            return PlaceOrderResult(False, (not debit) or response.status_code < 500, message='Unexpected answer from Nagad.')

        status = _opt(root, 'status')
        reason = _opt(root, 'reason')
        info = root.get('paymentInfo') if isinstance(root, dict) and isinstance(root.get('paymentInfo'), dict) else {}
        status_code = _opt(info, 'statusCode') or _opt(root, 'statusCode') or reason
        message = _opt(info, 'message') or _opt(root, 'message')
        redirect = _opt(root, 'callBackUrl')

        if not response.ok or status != 'Success':
            success = False
        elif debit:
            success = status_code is None or status_code == SUCCESS_CODE
        else:
            success = bool(redirect)
        if not success:
            logger.warning('Nagad Place Order (%s) for %s not successful: HTTP %s status=%s code=%s %s %s',
                           'Direct Debit' if debit else 'Authorization', init.order_id, response.status_code,
                           status, status_code, message, _opt(root, 'devMessage'))
        definitive = success or not debit or response.status_code < 500
        return PlaceOrderResult(success, definitive, redirect, status, status_code, message, _opt(info, 'txnId'), reason)

    # ------------------------------------------------------------ 5.6 Check Payment Eligibility
    def check_eligibility(self, customer_id, masked_acc_no, amount, token):
        """True/False from Nagad; None when Nagad could not answer (then just try the debit)."""
        sensitive, signature = self._seal({
            'merchantId': self.merchant_id, 'customerId': customer_id, 'maskedAccNo': masked_acc_no,
            'tokenType': 'DIRECT_DEBIT', 'amount': _amount(amount),
            'dateTime': bdtime.nagad_datetime(), 'challenge': crypto.new_challenge(),
        })
        try:
            response = self._send('POST', 'purchase/check/eligibility',
                                  {'merchantId': self.merchant_id, 'sensitiveData': sensitive, 'signature': signature}, token)
            if not response.ok:
                reason, message, _ = _parse_error(response.text)
                logger.warning('Nagad eligibility check failed: HTTP %s %s %s', response.status_code, reason, message)
                return False if reason in DEAD_TOKEN_REASONS else None
            eligible = response.json().get('eligible')
            return eligible if isinstance(eligible, bool) else None
        except (requests.RequestException, ValueError, AttributeError):
            logger.warning('Nagad eligibility check got no usable answer.', exc_info=True)
            return None

    # ------------------------------------------------------------ 5.7 Cancel Authorization
    def cancel_authorization(self, customer_id, masked_acc_no, token):
        sensitive, signature = self._seal({
            'merchantId': self.merchant_id, 'customerId': customer_id, 'maskedAccNo': masked_acc_no,
            'tokenType': 'DIRECT_DEBIT', 'dateTime': bdtime.nagad_datetime(), 'challenge': crypto.new_challenge(),
        })
        response = self._send('POST', 'authorization/cancel',
                              {'merchantId': self.merchant_id, 'sensitiveData': sensitive, 'signature': signature}, token)
        if not response.ok:
            reason, message, _ = _parse_error(response.text)
            logger.warning('Nagad cancel authorization failed: HTTP %s %s %s', response.status_code, reason, message)
            # Already dead at Nagad: nothing left to cancel.
            return reason in DEAD_TOKEN_REASONS
        return True

    # ------------------------------------------------------------ 5.8 Check Payment Status
    def verify(self, payment_reference_id):
        """Check Payment Status. None when Nagad could not answer."""
        try:
            response = self._send('GET', 'verify/payment/' + quote(payment_reference_id, safe=''))
            if not response.ok:
                reason, message, _ = _parse_error(response.text)
                logger.warning('Nagad Check Payment Status failed: HTTP %s %s %s', response.status_code, reason, message)
                return None
            root = response.json()
        except (requests.RequestException, ValueError):
            logger.warning('Nagad Check Payment Status got no usable answer.', exc_info=True)
            return None
        mid = _opt(root, 'merchantId')
        if mid and mid != self.merchant_id:
            raise NagadError('Check Payment Status answered for another merchant.')
        status = _opt(root, 'status')
        if not status:
            return None
        return PaymentStatus(status, _opt(root, 'statusCode'), _opt(root, 'orderId'),
                             _opt(root, 'issuerPaymentRefNo'), _opt(root, 'amount'))

    # ------------------------------------------------------------ helpers
    @staticmethod
    def decrypt_token(hex_token):
        return crypto.decrypt_token(hex_token, conf.NAGAD_SYMMETRIC_KEY, conf.NAGAD_SYMMETRIC_IV)

    @staticmethod
    def is_our_merchant(merchant_id):
        return bool(merchant_id) and merchant_id == (conf.NAGAD_MERCHANT_ID or '').strip()

    @staticmethod
    def is_nagad_page(url):
        """Only send customers to Nagad's own pages: the configured Nagad host, or a *.mynagad.com host over https."""
        try:
            page = urlparse((url or '').strip())
        except ValueError:
            return False
        if page.username or page.password or not page.hostname:
            return False
        api_host = (urlparse(conf.NAGAD_BASE_URL).hostname or '').lower()
        host = page.hostname.lower()
        if host == api_host:
            return page.scheme in ('http', 'https')
        return page.scheme == 'https' and (host == 'mynagad.com' or host.endswith('.mynagad.com'))
