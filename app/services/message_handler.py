"""
WhatsApp Message Handler Service
Processes incoming messages and button responses
"""
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import Customer, Invoice, PortalAction
from app.db import SessionLocal
from app.isp.client import session_login_with, renew_with, _portal_root
from app.api.routes.portal import PortalConfig
from sqlalchemy import select

logger = logging.getLogger(__name__)


def handle_incoming_message(from_phone: str, message_body: str) -> dict:
    """
    Handle incoming WhatsApp message from customer.

    Args:
        from_phone: Customer phone number in E.164 format
        message_body: Text content of the message

    Returns:
        dict: Response with action taken
    """
    db = SessionLocal()
    try:
        # Find customer by phone number
        customer = db.query(Customer).filter(Customer.phone_e164 == from_phone).first()

        if not customer:
            logger.warning(f"Unknown phone number: {from_phone}")
            return {
                "action": "unknown_customer",
                "message": f"No customer found for {from_phone}"
            }

        logger.info(f"Message from {customer.username} ({from_phone}): {message_body}")

        # Parse message content and determine action
        message_lower = message_body.lower().strip()

        if "renew" in message_lower or "refill" in message_lower:
            return handle_renew_request(db, customer)

        elif "paid" in message_lower or "payment" in message_lower:
            return handle_payment_confirmation(db, customer)

        elif "balance" in message_lower or "amount" in message_lower:
            return handle_balance_inquiry(db, customer)

        else:
            # Unknown message
            logger.info(f"Unknown message type: {message_body}")
            return {
                "action": "unknown_message",
                "message": f"Message logged: {message_body[:50]}"
            }

    finally:
        db.close()


def handle_button_response(from_phone: str, button_id: str, button_title: str) -> dict:
    """
    Handle button click from WhatsApp template.

    Args:
        from_phone: Customer phone number
        button_id: Button identifier (e.g., "renew_now", "mark_paid")
        button_title: Button display text

    Returns:
        dict: Response with action taken
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.phone_e164 == from_phone).first()

        if not customer:
            return {"action": "unknown_customer"}

        logger.info(f"Button clicked by {customer.username}: {button_id} ({button_title})")

        if button_id == "renew_now" or "renew" in button_id.lower():
            return handle_renew_request(db, customer)

        elif button_id == "mark_paid" or "paid" in button_id.lower():
            return handle_payment_confirmation(db, customer)

        else:
            logger.warning(f"Unknown button ID: {button_id}")
            return {"action": "unknown_button", "button_id": button_id}

    finally:
        db.close()


def handle_renew_request(db: Session, customer: Customer) -> dict:
    """
    Process renewal request from customer.

    Calls the ISP portal to renew the customer's account.
    """
    try:
        # Get portal configuration
        conf = db.scalars(select(PortalConfig).where(PortalConfig.active == True)).first()

        if not conf:
            logger.error("No active portal configuration found")
            return {"action": "error", "message": "Portal not configured"}

        if not customer.user_id_numeric:
            logger.error(f"Customer {customer.username} has no user_id_numeric")
            return {"action": "error", "message": "User ID not found"}

        # Login to portal
        sess = session_login_with(conf.base_url, conf.username, conf.password)

        # Call renew function
        logger.info(f"Renewing account for {customer.username} (ID: {customer.user_id_numeric})")
        resp = renew_with(
            sess=sess,
            base=conf.base_url,
            user_id=customer.user_id_numeric,
            username=customer.username
        )

        success = resp.ok and ("success" in resp.text.lower() or resp.status_code == 200)

        # Log portal action
        db.add(PortalAction(
            username=customer.username,
            action="renew",
            user_id_numeric=customer.user_id_numeric,
            result=("ok" if success else f"error:{resp.status_code}")
        ))
        db.commit()

        if success:
            logger.info(f"Successfully renewed {customer.username}")
            return {
                "action": "renewed",
                "customer": customer.username,
                "status": "success"
            }
        else:
            logger.error(f"Renewal failed for {customer.username}: {resp.status_code}")
            return {
                "action": "renew_failed",
                "customer": customer.username,
                "error": resp.text[:200]
            }

    except Exception as e:
        logger.error(f"Error renewing {customer.username}: {e}", exc_info=True)
        return {"action": "error", "message": str(e)}


def handle_payment_confirmation(db: Session, customer: Customer) -> dict:
    """
    Mark customer's outstanding invoice as paid.
    """
    try:
        # Find most recent unpaid invoice
        invoice = db.query(Invoice).filter(
            Invoice.username == customer.username,
            Invoice.paid == False
        ).order_by(Invoice.due_date.desc()).first()

        if not invoice:
            logger.info(f"No unpaid invoices for {customer.username}")
            return {
                "action": "no_invoice",
                "customer": customer.username,
                "message": "No outstanding invoice found"
            }

        # Mark as paid
        invoice.paid = True
        invoice.paid_at = datetime.now()
        db.commit()

        logger.info(f"Marked invoice as paid for {customer.username}: ${invoice.amount_usd_cents/100:.2f}")

        return {
            "action": "marked_paid",
            "customer": customer.username,
            "amount": invoice.amount_usd_cents / 100,
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Error marking payment for {customer.username}: {e}", exc_info=True)
        return {"action": "error", "message": str(e)}


def handle_balance_inquiry(db: Session, customer: Customer) -> dict:
    """
    Return customer's outstanding balance.
    """
    try:
        # Sum all unpaid invoices
        unpaid = db.query(Invoice).filter(
            Invoice.username == customer.username,
            Invoice.paid == False
        ).all()

        total_cents = sum(inv.amount_usd_cents for inv in unpaid)
        total_usd = total_cents / 100

        logger.info(f"Balance inquiry for {customer.username}: ${total_usd:.2f}")

        return {
            "action": "balance_inquiry",
            "customer": customer.username,
            "balance_usd": total_usd,
            "num_invoices": len(unpaid)
        }

    except Exception as e:
        logger.error(f"Error getting balance for {customer.username}: {e}", exc_info=True)
        return {"action": "error", "message": str(e)}
