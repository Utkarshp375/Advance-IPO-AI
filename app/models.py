from sqlalchemy import String, Float, Date, DateTime, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base

class IPORecord(Base):
    __tablename__ = "ipo_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    issue_id: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    company_name: Mapped[str] = mapped_column(String(300), index=True)
    board_type: Mapped[str] = mapped_column(String(40), index=True)
    listing_date: Mapped[object] = mapped_column(Date, index=True)
    issue_price_inr: Mapped[float | None] = mapped_column(Float)
    venue: Mapped[str | None] = mapped_column(String(80))
    price_exchange: Mapped[str | None] = mapped_column(String(20))
    listing_open_inr: Mapped[float | None] = mapped_column(Float)
    listing_close_inr: Mapped[float | None] = mapped_column(Float)
    return_pct: Mapped[float | None] = mapped_column(Float)
    nse_symbol: Mapped[str | None] = mapped_column(String(80))
    nse_series: Mapped[str | None] = mapped_column(String(20))
    nse_close: Mapped[float | None] = mapped_column(Float)
    bse_symbol: Mapped[str | None] = mapped_column(String(80))
    bse_series: Mapped[str | None] = mapped_column(String(20))
    bse_close: Mapped[float | None] = mapped_column(Float)
    source_url: Mapped[str] = mapped_column(Text)
    source_sha256: Mapped[str] = mapped_column(String(64))
    verification_status: Mapped[str] = mapped_column(String(40), default="third_party_candidate", index=True)
    source_note: Mapped[str | None] = mapped_column(Text)
    imported_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())

class GMPObservation(Base):
    __tablename__ = "gmp_observations"
    id: Mapped[int] = mapped_column(primary_key=True)
    issue_id: Mapped[str] = mapped_column(String(160), index=True)
    observed_at: Mapped[object] = mapped_column(DateTime(timezone=True), index=True)
    gmp_inr: Mapped[float] = mapped_column(Float)
    source_name: Mapped[str] = mapped_column(String(160))
    source_url: Mapped[str] = mapped_column(Text)
    verification_status: Mapped[str] = mapped_column(String(40), default="unofficial_unverified")

class SubscriptionSnapshot(Base):
    __tablename__ = "subscription_snapshots"
    id: Mapped[int] = mapped_column(primary_key=True)
    issue_id: Mapped[str] = mapped_column(String(160), index=True)
    captured_at: Mapped[object] = mapped_column(DateTime(timezone=True), index=True)
    category: Mapped[str] = mapped_column(String(80))
    times_subscribed: Mapped[float] = mapped_column(Float)
    source_name: Mapped[str] = mapped_column(String(160))
    source_url: Mapped[str] = mapped_column(Text)
    verification_status: Mapped[str] = mapped_column(String(40), default="unverified")
