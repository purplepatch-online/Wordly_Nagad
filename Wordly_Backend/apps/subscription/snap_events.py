import logging
from datetime import timezone as datetime_timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from urllib.parse import parse_qs, urlparse

import requests
from decouple import config
from django.utils import timezone


logger = logging.getLogger(__name__)
SNAP_CAPI_URL = "https://tr.snapchat.com/v3/{pixel_id}/events"
SNAP_CAPI_VALIDATE_URL = "https://tr.snapchat.com/v3/{pixel_id}/events/validate"
SUPPORTED_CURRENCIES = {
    "USD", "AED", "AUD", "BGN", "BRL", "CAD", "CHF", "CLP", "CNY", "COP",
    "CZK", "DKK", "EGP", "EUR", "GBP", "GIP", "HKD", "HRK", "HUF", "IDR",
    "ILS", "INR", "JPY", "KRW", "KWD", "KZT", "LBP", "MXN", "MYR", "NGN",
    "NOK", "NZD", "PEN", "PHP", "PKR", "PLN", "QAR", "RON", "RUB", "SAR",
    "SEK", "SGD", "THB", "TRY", "TWD", "TZS", "UAH", "VND", "ZAR", "ALL",
    "BHD", "DZD", "GHS", "IQD", "ISK", "JOD", "KES", "MAD", "OMR", "XOF",
}


def _normalized_phone(value):
    """Return a Bangladesh phone number in Snap's digits-only normalized form."""
    digits = "".join(character for character in str(value or "") if character.isdigit())
    if digits.startswith("00"):
        digits = digits[2:]
    if digits.startswith("880"):
        local = digits[3:]
    elif digits.startswith("0"):
        local = digits[1:]
    elif len(digits) == 10 and digits.startswith("1"):
        local = digits
    else:
        return ""

    if len(local) != 10 or not local.startswith("1"):
        return ""
    return f"880{local}"


def _hash_phone(value):
    normalized = _normalized_phone(value)
    return sha256(normalized.encode("utf-8")).hexdigest() if normalized else ""


def _purchase_value_and_currency(subscription, webhook):
    amount = webhook.amount if webhook.amount is not None else subscription.amount
    if amount is None:
        logger.warning("Snap CAPI skipped payment %s: amount is missing", webhook.paymentId)
        return None

    try:
        value = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        logger.warning("Snap CAPI skipped payment %s: invalid amount", webhook.paymentId)
        return None
    if value <= 0:
        logger.warning("Snap CAPI skipped payment %s: amount must be positive", webhook.paymentId)
        return None

    source_currency = str(subscription.currency or "BDT").upper()
    if source_currency in SUPPORTED_CURRENCIES:
        return value, source_currency

    # Snap does not list BDT as a supported Purchase currency. Convert only the
    # Snap event using the business-approved rate: 1 USD = 122.85 BDT.
    target_currency = "USD"
    bdt_per_usd_value = config("SNAP_CAPI_BDT_PER_USD", default="122.85")
    if source_currency != "BDT" or target_currency not in SUPPORTED_CURRENCIES:
        logger.error(
            "Snap CAPI skipped payment %s: unsupported currency %s",
            webhook.paymentId,
            source_currency,
        )
        return None

    try:
        bdt_per_usd = Decimal(str(bdt_per_usd_value))
    except (InvalidOperation, TypeError, ValueError):
        logger.error("Snap CAPI skipped payment %s: invalid BDT-per-USD rate", webhook.paymentId)
        return None
    if bdt_per_usd <= 0:
        logger.error("Snap CAPI skipped payment %s: BDT-per-USD rate must be positive", webhook.paymentId)
        return None
    return (value / bdt_per_usd).quantize(Decimal("0.01")), target_currency


def _event_source_url(subscription):
    request_data = dict(subscription.request_data or {})
    url = str(request_data.get("snap_landing_url") or "").strip()
    if not url:
        url = "https://wordly.quizard.live/" if str(subscription.company_id) == "18" else "https://quizard.live/"

    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.netloc
        or not (hostname == "quizard.live" or hostname.endswith(".quizard.live"))
    ):
        return "https://wordly.quizard.live/" if str(subscription.company_id) == "18" else "https://quizard.live/"
    # Retain Snap's attribution click ID, but don't forward unrelated query data
    # (which can contain application identifiers or other private parameters).
    click_id = parse_qs(parsed.query).get("ScCid", [""])[0]
    query = f"ScCid={click_id}" if click_id else ""
    return parsed._replace(query=query, fragment="").geturl()


def send_snap_purchase_event(subscription, webhook):
    """Send one wallet-confirmed first subscription payment to Snap CAPI v3."""
    if getattr(webhook, "snapEventSent", False):
        return True

    pixel_id = config("SNAP_PIXEL_ID", default="").strip()
    access_token = config("SNAP_CONVERSIONS_API_ACCESS_TOKEN", default="").strip()
    if not pixel_id or not access_token:
        logger.error("Snap CAPI skipped: SNAP_PIXEL_ID or SNAP_CONVERSIONS_API_ACCESS_TOKEN is missing")
        return False

    payment_id = webhook.paymentId or webhook.trxId
    if not payment_id:
        logger.error("Snap CAPI skipped: successful payment has no stable payment ID")
        return False

    phone = webhook.payer or getattr(getattr(subscription, "user", None), "username", "")
    hashed_phone = _hash_phone(phone)
    if not hashed_phone:
        logger.error("Snap CAPI skipped payment %s: no valid Bangladesh phone match key", payment_id)
        return False

    purchase = _purchase_value_and_currency(subscription, webhook)
    if not purchase:
        return False
    value, currency = purchase

    event_time = webhook.trxDate or webhook.timeStamp or timezone.now()
    if timezone.is_naive(event_time):
        event_time = timezone.make_aware(event_time, timezone.get_current_timezone())
    event_timestamp = int(event_time.astimezone(datetime_timezone.utc).timestamp())
    if event_timestamp < int(timezone.now().timestamp()) - (6 * 24 * 60 * 60):
        logger.info("Snap CAPI skipped payment %s: event is outside the six-day retry window", payment_id)
        return False

    event_id = f"quizard-payment-{payment_id}"
    source_url = _event_source_url(subscription)
    user_data = {"ph": hashed_phone}
    click_id = parse_qs(urlparse(source_url).query).get("ScCid", [""])[0]
    if click_id:
        user_data["sc_click_id"] = click_id

    service_type = str(subscription.serviceType or "Quizard game")
    event = {
        "event_name": "PURCHASE",
        "event_time": event_timestamp,
        "event_id": event_id,
        "action_source": "WEB",
        "event_source_url": source_url,
        "user_data": user_data,
        "custom_data": {
            "currency": currency,
            "value": str(value.quantize(Decimal("0.01"))),
            "order_id": str(payment_id),
            "content_ids": [f"{subscription.company_id or 'quizard'}-{service_type}"],
            "content_name": f"Quizard {service_type} subscription",
            "content_category": "game subscription",
            "num_items": "1",
        },
    }

    test_mode = config("SNAP_CAPI_TEST_MODE", default=False, cast=bool)
    endpoint = SNAP_CAPI_VALIDATE_URL if test_mode else SNAP_CAPI_URL
    try:
        response = requests.post(
            endpoint.format(pixel_id=pixel_id),
            params={"access_token": access_token},
            json={"data": [event]},
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        if not response.ok:
            logger.error("Snap CAPI returned HTTP %s for payment event %s", response.status_code, event_id)
            return False
        response_data = response.json()
        if response_data.get("status") == "INVALID" or response_data.get("errors"):
            logger.error("Snap CAPI rejected payment event %s: %s", event_id, response_data)
            return False
    except requests.RequestException as error:
        # Request exceptions can include the full URL, which contains the access token.
        logger.error("Snap CAPI request failed for payment event %s (%s)", event_id, type(error).__name__)
        return False
    except ValueError:
        logger.error("Snap CAPI returned a non-JSON response for payment event %s", event_id)
        return False

    webhook.snapEventSent = True
    webhook.save(update_fields=["snapEventSent"])
    return True
