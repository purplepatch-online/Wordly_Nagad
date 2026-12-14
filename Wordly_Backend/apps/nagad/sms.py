"""Reve SMS "sendtext" API: GET /sendtext?apikey&secretkey&callerID&toUser&messageContent
-> {"Status":"0","Text":"ACCEPTD","Message_ID":"..."}. Status "0" means accepted.
"""
import logging
from dataclasses import dataclass

import requests

from . import conf
from .models import SmsLog, SmsPurpose

logger = logging.getLogger(__name__)


@dataclass
class SmsResult:
    accepted: bool
    status: str = None
    message_id: str = None


def parse(body):
    import json
    data = json.loads(body)
    status = data.get('Status')
    status = None if status is None else str(status)
    message_id = data.get('Message_ID')
    return SmsResult(status == '0', status, None if message_id is None else str(message_id))


def send(phone, text, purpose, http=None):
    """Sends one SMS and records it in SmsLogs (never the OTP text)."""
    if conf.REVE_SMS_LOG_ONLY:
        logger.warning('REVE_SMS_LOG_ONLY is on, SMS not sent. To %s: %s', phone,
                       '(login code)' if purpose == SmsPurpose.OTP else text)
        result = SmsResult(True, 'LOG_ONLY')
    else:
        params = {
            'apikey': conf.REVE_SMS_API_KEY, 'secretkey': conf.REVE_SMS_SECRET_KEY,
            'callerID': conf.REVE_SMS_CALLER_ID, 'toUser': phone, 'messageContent': text,
        }
        try:
            response = (http or requests).get(conf.REVE_SMS_BASE_URL.rstrip('/') + '/sendtext', params=params, timeout=(5, 20))
            result = parse(response.text)
            if not result.accepted:
                logger.warning('Reve SMS rejected (%s): status %s.', SmsPurpose(purpose).label, result.status)
        except (requests.RequestException, ValueError, AttributeError):
            logger.exception('Reve SMS request failed (%s).', SmsPurpose(purpose).label)
            result = SmsResult(False, 'REQUEST_FAILED')
    SmsLog.objects.create(
        phone_number=phone, purpose=purpose,
        text=None if purpose == SmsPurpose.OTP else text,
        accepted=result.accepted, provider_status=result.status, provider_message_id=result.message_id,
    )
    return result
