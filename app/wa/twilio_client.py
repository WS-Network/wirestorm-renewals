"""
Twilio WhatsApp Client
Sends WhatsApp messages using Twilio API (for sandbox testing)
"""
from twilio.rest import Client
from app.config import settings


def send_template(to_e164: str, template: str, body_params: list[str] | None = None):
    """
    Send WhatsApp template message using Twilio API.

    Args:
        to_e164: Recipient phone number in E.164 format (e.g., +96178807416)
        template: Template name/content SID from Twilio
        body_params: Optional list of parameter values for template variables

    Returns:
        dict: Response with message SID or error details
    """
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

        # Format numbers with whatsapp: prefix for Twilio
        to_whatsapp = to_e164 if to_e164.startswith('whatsapp:') else f"whatsapp:{to_e164}"
        from_whatsapp = settings.TWILIO_WHATSAPP_FROM

        # If template is a content SID, use it directly
        if template.startswith('HX'):  # Twilio content SIDs start with HX
            message = client.messages.create(
                from_=from_whatsapp,
                to=to_whatsapp,
                content_sid=template,
                content_variables=_build_content_variables(body_params) if body_params else None
            )
        else:
            # Otherwise, send as plain text body (for testing)
            body_text = template
            if body_params:
                # Simple parameter substitution for {{1}}, {{2}}, etc.
                for idx, param in enumerate(body_params, start=1):
                    body_text = body_text.replace(f"{{{{{idx}}}}}", param)

            message = client.messages.create(
                from_=from_whatsapp,
                to=to_whatsapp,
                body=body_text
            )

        return {
            "messaging_product": "whatsapp",
            "messages": [{"id": message.sid}],
            "status": "sent",
            "twilio_status": message.status
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "error"
        }


def _build_content_variables(body_params: list[str]) -> str:
    """
    Build JSON string of content variables for Twilio templates.

    Args:
        body_params: List of parameter values

    Returns:
        str: JSON string like '{"1":"value1","2":"value2"}'
    """
    import json
    variables = {str(idx): value for idx, value in enumerate(body_params, start=1)}
    return json.dumps(variables)
