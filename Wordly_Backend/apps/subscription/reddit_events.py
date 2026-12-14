import logging
from datetime import timezone as datetime_timezone
from hashlib import sha256

import requests
from decouple import config
from django.utils import timezone


logger = logging.getLogger(__name__)
REDDIT_CAPI_URL = "https://ads-api.reddit.com/api/v3/pixels/{pixel_id}/conversion_events"


def _hash_match_key(value):
    return sha256(str(value).strip().lower().encode("utf-8")).hexdigest()


def _normalize_phone(value):
    digits = "".join(character for character in str(value or "") if character.isdigit())
    if digits.startswith("880"):
        digits = digits[3:]
    if digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits.startswith("1"):
        return f"+880{digits}"
    return ""


def _event_timestamp(webhook):
    event_time = webhook.trxDate or webhook.timeStamp or timezone.now()
    if timezone.is_naive(event_time):
        event_time = timezone.make_aware(event_time, timezone.get_current_timezone())
    return int(event_time.astimezone(datetime_timezone.utc).timestamp() * 1000)


def send_reddit_purchase_event(subscription, webhook):
    """Send a confirmed, Reddit-attributed first-payment event through CAPI."""
    request_data = dict(subscription.request_data or {})
    # The webhook callback and the scheduled retry can race or process the same
    # payment on separate requests. The payment-scoped marker makes delivery
    # idempotent across both paths.
    if request_data.get("reddit_purchase_sent"):
        return True

    click_id = str(request_data.get("reddit_rdt_cid") or "").strip()
    utm_source = str(request_data.get("reddit_utm_source") or "").strip().lower()
    if not click_id and utm_source != "reddit":
        return True

    pixel_id = config("REDDIT_PIXEL_ID", default="a2_jrcruzos0yum")
    access_token = config("REDDIT_CONVERSION_ACCESS_TOKEN", default="")
    if not access_token:
        logger.warning("Reddit CAPI skipped: REDDIT_CONVERSION_ACCESS_TOKEN is not configured")
        return False

    payment_id = webhook.paymentId or webhook.trxId
    if not payment_id:
        logger.warning("Reddit CAPI skipped: successful payment has no stable payment ID")
        return False

    event_id = f"quizard-payment-{payment_id}"
    landing_url = request_data.get("reddit_landing_url")
    if not landing_url:
        landing_url = "https://wordly.quizard.live/" if str(subscription.company_id) == "18" else "https://quizard.live/"

    amount = webhook.amount if webhook.amount is not None else subscription.amount
    service_type = str(subscription.serviceType or "Quizard game")
    metadata = {
        "conversion_id": event_id,
        "currency": str(subscription.currency or "BDT").upper(),
        "item_count": 1,
        "products": [{
            "id": f"{subscription.company_id or 'quizard'}-{service_type}",
            "name": f"Quizard {service_type} subscription",
            "category": "game subscription",
            "quantity": 1,
        }],
    }
    if amount is not None:
        metadata["value"] = float(amount)
        metadata["products"][0]["item_price"] = float(amount)

    event = {
        "event_at": _event_timestamp(webhook),
        "event_source_url": landing_url,
        "action_source": "WEBSITE",
        "type": {"tracking_type": "PURCHASE"},
        "metadata": metadata,
    }
    if click_id:
        event["click_id"] = click_id

    # Identity/device match keys are opt-in so they are only transmitted after
    # the advertiser has confirmed the applicable notice/consent requirements.
    if config("REDDIT_SEND_MATCH_KEYS", default=False, cast=bool):
        user = {}
        ip_address = request_data.get("reddit_ip") or request_data.get("tiktok_ip")
        user_agent = request_data.get("reddit_user_agent") or request_data.get("tiktok_user_agent")
        if ip_address:
            user["ip_address"] = str(ip_address).split(",", 1)[0].strip()
        if user_agent:
            user["user_agent"] = str(user_agent)
        payer_phone = _normalize_phone(webhook.payer or getattr(subscription.user, "username", ""))
        if payer_phone:
            user["phone_number"] = _hash_match_key(payer_phone)
        if subscription.user_id:
            user["external_id"] = _hash_match_key(subscription.user_id)
        if user:
            event["user"] = user

    try:
        response = requests.post(
            REDDIT_CAPI_URL.format(pixel_id=pixel_id),
            json={"data": {"events": [event]}},
            headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"},
            timeout=10,
        )
        response.raise_for_status()
        response_data = response.json()
        if response_data.get("errors"):
            logger.error("Reddit CAPI rejected purchase event %s: %s", event_id, response_data["errors"])
            return False
    except (requests.RequestException, ValueError):
        logger.exception("Reddit CAPI request failed for payment event %s", event_id)
        return False

    request_data["reddit_purchase_sent"] = event_id
    subscription.request_data = request_data
    subscription.save(update_fields=["request_data", "updated_at"])
    return True
