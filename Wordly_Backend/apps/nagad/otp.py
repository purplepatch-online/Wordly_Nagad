"""OTP login codes: 6 digits, valid 5 minutes, max 5 wrong tries, max 6 codes per number per hour.

Resend waits double each time within one login (30 s, 1 min, 2 min, 4 min ...).
Codes are stored only as HMAC-SHA256 hashes keyed with OTP_HASH_SECRET.
"""
import datetime
import hashlib
import hmac
import secrets

from . import bdtime, conf, sms
from .models import OtpCode, OtpPurpose, SmsPurpose

SENT, TOO_SOON, TOO_MANY, SMS_FAILED = 'SENT', 'TOO_SOON', 'TOO_MANY', 'SMS_FAILED'
VALID, INVALID, EXPIRED, TOO_MANY_ATTEMPTS = 'VALID', 'INVALID', 'EXPIRED', 'TOO_MANY_ATTEMPTS'


def resend_wait(sent_so_far, resend_seconds=None):
    """Wait after the last code of this login: 0 before the first, then 30 s, 1, 2, 4 ... minutes."""
    resend_seconds = conf.OTP_RESEND_SECONDS if resend_seconds is None else resend_seconds
    if sent_so_far <= 0:
        return datetime.timedelta(0)
    return datetime.timedelta(seconds=resend_seconds * (2 ** min(sent_so_far - 1, 16)))


def _hash(phone, purpose, code):
    secret = conf.OTP_HASH_SECRET
    if not secret:
        raise RuntimeError('OTP_HASH_SECRET is not set.')
    return hmac.new(secret.encode('utf-8'), f'{phone}|{int(purpose)}|{code}'.encode('utf-8'), hashlib.sha256).hexdigest()


def _sends_since(phone, since):
    return list(OtpCode.objects.filter(phone_number=phone, created_at__gte=since)
                .order_by('-created_at').values_list('created_at', flat=True))


def next_send_at(phone, login_started_at, now=None):
    """When the next code of this login may be sent, or None for right now."""
    now = now or bdtime.now()
    sends = _sends_since(phone, login_started_at)
    if not sends:
        return None
    nxt = sends[0] + resend_wait(len(sends))
    return nxt if nxt > now else None


def send_code(phone, login_started_at, purpose=OtpPurpose.LOGIN, now=None, sender=None):
    now = now or bdtime.now()
    sends = _sends_since(phone, login_started_at)
    if sends and sends[0] + resend_wait(len(sends)) > now:
        return TOO_SOON
    if OtpCode.objects.filter(phone_number=phone, created_at__gt=now - datetime.timedelta(hours=1)).count() >= conf.OTP_MAX_PER_HOUR:
        return TOO_MANY
    code = str(secrets.randbelow(10 ** conf.OTP_LENGTH)).zfill(conf.OTP_LENGTH)
    OtpCode.objects.create(phone_number=phone, purpose=purpose, code_hash=_hash(phone, purpose, code),
                           created_at=now, expires_at=now + datetime.timedelta(minutes=conf.OTP_VALID_MINUTES))
    text = conf.OTP_MESSAGE_TEMPLATE.replace('{code}', code).replace('{minutes}', str(conf.OTP_VALID_MINUTES))
    result = (sender or sms.send)(phone, text, SmsPurpose.OTP)
    return SENT if result.accepted else SMS_FAILED


def verify_code(phone, code, purpose=OtpPurpose.LOGIN, now=None):
    now = now or bdtime.now()
    otp = (OtpCode.objects.filter(phone_number=phone, purpose=purpose, consumed_at__isnull=True)
           .order_by('-created_at').first())
    if otp is None:
        return INVALID
    if otp.expires_at <= now:
        return EXPIRED
    if otp.failed_attempts >= conf.OTP_MAX_ATTEMPTS:
        return TOO_MANY_ATTEMPTS
    if not hmac.compare_digest(otp.code_hash, _hash(phone, purpose, (code or '').strip())):
        otp.failed_attempts += 1
        otp.save(update_fields=['failed_attempts'])
        return TOO_MANY_ATTEMPTS if otp.failed_attempts >= conf.OTP_MAX_ATTEMPTS else INVALID
    otp.consumed_at = now
    otp.save(update_fields=['consumed_at'])
    return VALID
