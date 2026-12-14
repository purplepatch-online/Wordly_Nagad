def get_campaign_passback_url(campaign):
    """Return a campaign-specific callback, falling back to its network URL."""
    if not campaign:
        return None
    if campaign.passback_url:
        return campaign.passback_url
    if campaign.vendor:
        return campaign.vendor.passback_url
    return None


def render_passback_url(url_template, click_id, source=None):
    """Substitute the standard attribution macros in a network callback URL."""
    if not url_template or not click_id:
        return None
    url = url_template.replace("{click_id}", str(click_id))
    if source:
        url = url.replace("{source}", str(source))
    return url
