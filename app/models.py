from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy import BigInteger, Boolean
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from app.db import Base

class PortalConfig(Base):
    __tablename__ = "portal_config"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    base_url: Mapped[str] = mapped_column(String, nullable=False)   # e.g., https://185.100.219.67
    username: Mapped[str] = mapped_column(String, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)   # NOTE: stored as plain text in test env
    active:   Mapped[bool] = mapped_column(Boolean, default=True)

class Customer(Base):
    __tablename__ = "customers"
    username: Mapped[str] = mapped_column(String, primary_key=True)
    fullname: Mapped[str | None] = mapped_column(String)
    phone_e164: Mapped[str | None] = mapped_column(String)
    planname: Mapped[str | None] = mapped_column(String)
    plan_price_cents: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime)
    account_type: Mapped[str | None] = mapped_column(String)       # from Service/Plan column
    user_id_numeric: Mapped[int | None] = mapped_column(Integer)   # portal's numeric userId

    # All columns from old script
    available: Mapped[str | None] = mapped_column(String)          # Status: Active, Online, Offline
    uptime: Mapped[str | None] = mapped_column(String)
    building: Mapped[str | None] = mapped_column(String)
    pcaddress: Mapped[str | None] = mapped_column(String)
    quotadaily: Mapped[str | None] = mapped_column(String)
    quotamonthly: Mapped[str | None] = mapped_column(String)
    expirydate: Mapped[str | None] = mapped_column(String)
    infup: Mapped[str | None] = mapped_column(String)
    autorefill: Mapped[str | None] = mapped_column(String)
    speed: Mapped[str | None] = mapped_column(String)
    phonenumber: Mapped[str | None] = mapped_column(String)        # raw phone from portal
    mobilenumber: Mapped[str | None] = mapped_column(String)       # raw mobile from portal
    freequotaenabled: Mapped[str | None] = mapped_column(String)
    notes: Mapped[str | None] = mapped_column(Text)
    sector: Mapped[str | None] = mapped_column(String)
    station: Mapped[str | None] = mapped_column(String)
    cpe_ip: Mapped[str | None] = mapped_column(String)
    radioname: Mapped[str | None] = mapped_column(String)
    rxccq: Mapped[str | None] = mapped_column(String)
    signaltonoise: Mapped[str | None] = mapped_column(String)
    signalstrength: Mapped[str | None] = mapped_column(String)
    routerosversion: Mapped[str | None] = mapped_column(String)
    dateentered: Mapped[str | None] = mapped_column(String)
    lastactivity: Mapped[str | None] = mapped_column(String)
    sellingprice: Mapped[str | None] = mapped_column(String)

    subscriptions = relationship("Subscription", back_populates="customer")

class Subscription(Base):
    __tablename__ = "subscriptions"
    username: Mapped[str] = mapped_column(String, ForeignKey("customers.username"), primary_key=True)
    expiry_date: Mapped[datetime] = mapped_column(Date, primary_key=True)
    status: Mapped[str] = mapped_column(String, default="active")
    customer = relationship("Customer", back_populates="subscriptions")

class Invoice(Base):
    __tablename__ = "invoices"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String, ForeignKey("customers.username"))
    period_start: Mapped[datetime] = mapped_column(Date, nullable=False)
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String, default="USD")
    status: Mapped[str] = mapped_column(String, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("username","period_start", name="uq_invoice_period"),)

class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String, ForeignKey("customers.username"))
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String, default="USD")
    received_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    source: Mapped[str | None] = mapped_column(String)
    reference: Mapped[str | None] = mapped_column(String)

class PaymentApplication(Base):
    __tablename__ = "payment_applications"
    payment_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("payments.id"), primary_key=True)
    invoice_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("invoices.id"), primary_key=True)
    applied_cents: Mapped[int] = mapped_column(Integer, nullable=False)

class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String, ForeignKey("customers.username"))
    template: Mapped[str] = mapped_column(String)
    scheduled_for: Mapped[datetime] = mapped_column(Date)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    wa_message_id: Mapped[str | None] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default="scheduled")
    payload_json: Mapped[str | None] = mapped_column(Text)

class PortalAction(Base):
    __tablename__ = "portal_actions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String)
    action: Mapped[str] = mapped_column(String)  # renew/block/unblock/expire
    user_id_numeric: Mapped[int | None] = mapped_column(Integer)
    result: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)