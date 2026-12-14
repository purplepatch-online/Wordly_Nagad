import hashlib
import logging
import time

import requests
from decouple import config


logger = logging.getLogger(__name__)
TIKTOK_EVENTS_ENDPOINT = "https://business-api.tiktok.com/open_api/v1.3/event/track/"


def _sha256(value):
    return hashlib.sha256(str(value).strip().lower().encode("utf-8")).hexdigest()


def _phone(value):
    digits = "".join(character for character in str(value or "") if character.isdigit())
    if digits.startswith("0"):
        digits = "88" + digits
    elif len(digits) == 10:
        digits = "880" + digits
    return f"+{digits}" if digits else ""


def _configuration_for(subscription):
    """Return credentials and defaults for the subscription's own frontend."""
    if str(subscription.company_id) == "18":
        return {
            "pixel_id": config("WORDLY_TIKTOK_PIXEL_ID", default=""),
            "access_token": config("WORDLY_TIKTOK_EVENTS_API_ACCESS_TOKEN", default=""),
            "default_url": "https://wordly.quizard.live/",
            "default_name": "Wordly subscription",
        }
    return {
        "pixel_id": config("TIKTOK_PIXEL_ID", default=""),
        "access_token": config("TIKTOK_EVENTS_API_ACCESS_TOKEN", default=""),
        "default_url": "https://quizard.live/",
        "default_name": "Quizard subscription",
    }


def send_subscription_conversion_events(subscription):
    configuration = _configuration_for(subscription)
    pixel_id = configuration["pixel_id"]
    access_token = configuration["access_token"]
    if not pixel_id or not access_token:
        logger.warning("TikTok Events API skipped because configuration is missing")
        return False

    metadata = dict(subscription.request_data or {})
    if metadata.get("tiktok_events_sent"):
        return True

    event_id = str(
        metadata.get("tiktok_event_id")
        or subscription.paymentId
        or subscription.subscriptionRequestId
    )
    username = getattr(subscription.user, "username", "")
    user = {
        "external_id": _sha256(subscription.user_id),
        "ip": metadata.get("tiktok_ip", ""),
        "user_agent": metadata.get("tiktok_user_agent", ""),
    }
    normalized_phone = _phone(username)
    if normalized_phone:
        user["phone"] = _sha256(normalized_phone)
    if metadata.get("tiktok_ttclid"):
        user["ttclid"] = metadata["tiktok_ttclid"]
    if metadata.get("tiktok_ttp"):
        user["ttp"] = metadata["tiktok_ttp"]

    amount = float(subscription.amount or metadata.get("tiktok_value") or 30)
    content_id = str(metadata.get("tiktok_content_id") or subscription.serviceType or "subscription")
    content_name = str(
        metadata.get("tiktok_content_name")
        or subscription.serviceType
        or configuration["default_name"]
    )
    properties = {
        "contents": [{
            "content_id": content_id,
            "content_type": "product",
            "content_name": content_name,
            "price": amount,
            "num_items": 1,
        }],
        "content_type": "product",
        "currency": subscription.currency or "BDT",
        "value": amount,
        "status": "completed",
    }
    page = {"url": metadata.get("tiktok_page_url") or configuration["default_url"]}
    event_time = int(time.time())
    payload = {
        "event_source": "web",
        "event_source_id": pixel_id,
        "data": [
            {
                "event": event_name,
                "event_time": event_time,
                "event_id": event_id,
                "user": user,
                "properties": properties,
                "page": page,
            }
            for event_name in ("Purchase", "Subscribe")
        ],
    }

    try:
        response = requests.post(
            TIKTOK_EVENTS_ENDPOINT,
            json=payload,
            headers={"Access-Token": access_token, "Content-Type": "application/json"},
            timeout=10,
        )
        response.raise_for_status()
        result = response.json()
        if result.get("code") not in (None, 0):
            logger.error("TikTok Events API rejected conversion: %s", result)
            return False
    except (requests.RequestException, ValueError):
        logger.exception("TikTok Events API conversion request failed")
        return False

    metadata["tiktok_events_sent"] = True
    subscription.request_data = metadata
    subscription.save(update_fields=["request_data", "updated_at"])
    return True
