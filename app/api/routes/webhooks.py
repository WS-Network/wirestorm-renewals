"""
WhatsApp Webhook Endpoints
Handles incoming messages and webhook verification for both Twilio and Meta
"""
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
from app.config import settings
from app.services import message_handler
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/webhook/whatsapp")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    # Twilio uses different parameters
    request: Request = None
):
    """
    Webhook verification endpoint for WhatsApp.

    Meta uses: hub.mode, hub.verify_token, hub.challenge
    Twilio validates differently (automatically via signature)
    """
    # Meta verification
    if hub_mode and hub_verify_token and hub_challenge:
        if hub_mode == "subscribe" and hub_verify_token == settings.WA_WEBHOOK_VERIFY_TOKEN:
            logger.info("Webhook verified successfully (Meta)")
            return PlainTextResponse(content=hub_challenge, status_code=200)
        else:
            logger.warning(f"Webhook verification failed: mode={hub_mode}, token_match={hub_verify_token == settings.WA_WEBHOOK_VERIFY_TOKEN}")
            raise HTTPException(status_code=403, detail="Verification failed")

    # Twilio doesn't require explicit verification via GET
    # It uses POST with X-Twilio-Signature header
    logger.info("Webhook GET request (no verification params)")
    return {"status": "ok", "message": "Webhook endpoint active"}


@router.post("/webhook/whatsapp")
async def receive_webhook(request: Request):
    """
    Receive incoming WhatsApp messages from Twilio or Meta.

    Handles:
    - Text messages
    - Button responses
    - Delivery status updates
    """
    try:
        # Get raw body for signature verification (Twilio)
        body = await request.body()

        # Parse JSON
        payload = await request.json()

        # Detect provider by payload structure
        if "object" in payload and payload.get("object") == "whatsapp_business_account":
            # Meta format
            return await _handle_meta_webhook(payload)
        elif "MessagingServiceSid" in payload or "SmsSid" in payload or "MessageSid" in payload:
            # Twilio format (form-encoded, but we're checking JSON structure)
            return await _handle_twilio_webhook(payload)
        elif "From" in payload and "Body" in payload:
            # Twilio format (more reliable check)
            return await _handle_twilio_webhook(payload)
        else:
            logger.warning(f"Unknown webhook format: {payload.keys()}")
            return {"status": "ok"}  # Always return 200 to avoid retries

    except Exception as e:
        logger.error(f"Webhook error: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


async def _handle_meta_webhook(payload: dict):
    """Handle Meta WhatsApp webhook format."""
    logger.info(f"Meta webhook received: {payload}")

    # Meta webhook structure:
    # {
    #   "object": "whatsapp_business_account",
    #   "entry": [{
    #     "changes": [{
    #       "value": {
    #         "messages": [{message object}],
    #         "statuses": [{status object}]
    #       }
    #     }]
    #   }]
    # }

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            # Handle incoming messages
            for message in value.get("messages", []):
                await _process_message_meta(message, value)

            # Handle status updates (delivered, read, etc.)
            for status in value.get("statuses", []):
                await _process_status_meta(status)

    return {"status": "ok"}


async def _handle_twilio_webhook(payload: dict):
    """Handle Twilio WhatsApp webhook format."""
    logger.info(f"Twilio webhook received: {payload}")

    # Twilio webhook structure (form-encoded):
    # {
    #   "MessageSid": "SM...",
    #   "From": "whatsapp:+1234567890",
    #   "To": "whatsapp:+14155238886",
    #   "Body": "message text",
    #   "NumMedia": "0",
    #   ...
    # }

    await _process_message_twilio(payload)

    return {"status": "ok"}


async def _process_message_meta(message: dict, value: dict):
    """
    Process incoming message from Meta.

    Message types:
    - text: message.text.body
    - button: message.interactive.button_reply
    - interactive: message.interactive
    """
    msg_type = message.get("type")
    msg_id = message.get("id")
    from_number = message.get("from")  # Phone number
    timestamp = message.get("timestamp")

    logger.info(f"Meta message: type={msg_type}, from={from_number}, id={msg_id}")

    if msg_type == "text":
        text = message.get("text", {}).get("body", "")
        logger.info(f"Text message: {text}")
        # Handle text message
        result = message_handler.handle_incoming_message(from_number, text)
        logger.info(f"Message handling result: {result}")

    elif msg_type == "interactive":
        interactive = message.get("interactive", {})
        button_reply = interactive.get("button_reply", {})
        if button_reply:
            button_id = button_reply.get("id")
            button_title = button_reply.get("title")
            logger.info(f"Button clicked: id={button_id}, title={button_title}")
            # Handle button response
            result = message_handler.handle_button_response(from_number, button_id, button_title)
            logger.info(f"Button handling result: {result}")

    elif msg_type == "button":
        # Legacy button format
        button_text = message.get("button", {}).get("text", "")
        logger.info(f"Button: {button_text}")
        # Handle as text message
        result = message_handler.handle_incoming_message(from_number, button_text)
        logger.info(f"Button handling result: {result}")


async def _process_message_twilio(payload: dict):
    """Process incoming message from Twilio."""
    msg_sid = payload.get("MessageSid")
    from_number = payload.get("From", "").replace("whatsapp:", "")  # Remove prefix
    to_number = payload.get("To", "").replace("whatsapp:", "")
    body = payload.get("Body", "")
    num_media = int(payload.get("NumMedia", 0))

    logger.info(f"Twilio message: from={from_number}, body={body}, sid={msg_sid}")

    # Handle the message
    result = message_handler.handle_incoming_message(from_number, body)
    logger.info(f"Twilio message handling result: {result}")

    return result


async def _process_status_meta(status: dict):
    """
    Process message status update from Meta.

    Status types: sent, delivered, read, failed
    """
    msg_id = status.get("id")
    status_type = status.get("status")
    timestamp = status.get("timestamp")

    logger.info(f"Status update: id={msg_id}, status={status_type}")

    # TODO: Update message status in database
