"""Baseline experiment. Intentionally refuses to train on unverified or leaky data."""
from sqlalchemy import select
from app.db import SessionLocal
from app.models import IPORecord

def main():
    with SessionLocal() as db:
        rows = db.scalars(select(IPORecord).where(
            IPORecord.verification_status == "exchange_verified")).all()
    if len(rows) < 100:
        raise SystemExit(f"Training blocked: only {len(rows)} exchange-verified records; need at least 100.")
    # Future feature engineering must use only information available before the prediction timestamp.
    # Listing outcome fields are labels only, never input features.
    raise SystemExit("Exchange-verified cohort available. Add point-in-time features and walk-forward validation before training.")

if __name__ == "__main__":
    main()
