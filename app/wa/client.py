"""
WhatsApp Client - Provider Abstraction Layer
Automatically routes to Twilio or Meta based on WA_PROVIDER setting
"""
import requests
from app.config import settings


def send_template(to_e164: str, template: str, body_params: list[str] | None = None):
    """
    Send WhatsApp template message using configured provider.

    Args:
        to_e164: Recipient phone in E.164 format (e.g., +96178807416)
        template: Template name or content SID
        body_params: Optional list of parameter values

    Returns:
        dict: Response with message ID or error details
    """
    provider = settings.WA_PROVIDER.lower()

    if provider == "twilio":
        from app.wa import twilio_client
        return twilio_client.send_template(to_e164, template, body_params)
    elif provider == "meta":
        return _send_template_meta(to_e164, template, body_params)
    else:
        return {"error": f"Unknown WA_PROVIDER: {provider}"}


def _send_template_meta(to_e164: str, template: str, body_params: list[str] | None = None):
    """Send template using Meta's WhatsApp Cloud API."""
    url = f"{settings.WA_API_BASE}/{settings.WA_PNID}/messages"
    headers = {"Authorization": f"Bearer {settings.WA_TOKEN}", "Content-Type":"application/json"}
    payload = {
        "messaging_product":"whatsapp",
        "to": to_e164,
        "type":"template",
        "template": {"name": template, "language":{"code": settings.WA_LANG}}
    }
    if body_params:
        payload["template"]["components"] = [{
            "type":"body",
            "parameters":[{"type":"text","text":p} for p in body_params]
        }]
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    try: return r.json()
    except: return {"status": r.status_code, "text": r.text}