import os
from dotenv import load_dotenv
load_dotenv()

class Settings:
    TZ = os.getenv("TZ", "Asia/Beirut")

    PORTAL_BASE = os.getenv("PORTAL_BASE")
    PORTAL_USER = os.getenv("PORTAL_USER")
    PORTAL_PASS = os.getenv("PORTAL_PASS")

    # WhatsApp Provider Selection (twilio or meta)
    WA_PROVIDER = os.getenv("WA_PROVIDER", "twilio")

    # Meta WhatsApp Cloud API settings
    WA_API_BASE = os.getenv("WA_API_BASE", "https://graph.facebook.com/v22.0")
    WA_TOKEN = os.getenv("WA_TOKEN")
    WA_PNID  = os.getenv("WA_PHONE_NUMBER_ID")
    WA_LANG  = os.getenv("WA_LANG", "en_US")

    # Twilio WhatsApp API settings
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")

    # Webhook verification token
    WA_WEBHOOK_VERIFY_TOKEN = os.getenv("WA_WEBHOOK_VERIFY_TOKEN", "wirestorm_webhook_token_2025")

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./wirestorm.sqlite")
    DEFAULT_CC = os.getenv("DEFAULT_COUNTRY_CODE", "+961")

    TPL_DUE_SOON = os.getenv("TPL_DUE_SOON", "wirestorm_due_soon")
    TPL_DUE      = os.getenv("TPL_DUE", "wirestorm_due_today")
    TPL_OVERDUE  = os.getenv("TPL_OVERDUE", "wirestorm_overdue")
    TPL_SUCCESS  = os.getenv("TPL_SUCCESS", "wirestorm_recharge_success")

settings = Settings()