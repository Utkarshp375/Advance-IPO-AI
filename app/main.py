from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .db import Base, engine, get_db
from .models import IPORecord, GMPObservation, SubscriptionSnapshot

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Advanced IPO AI API", version="0.1.0",
              description="Indian Mainboard + SME IPO research and prediction data API")

@app.get("/health")
def health():
    return {"status": "ok", "service": "advanced-ipo-ai"}

@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(IPORecord)) or 0
    main = db.scalar(select(func.count()).select_from(IPORecord).where(IPORecord.board_type.ilike("%main%"))) or 0
    sme = db.scalar(select(func.count()).select_from(IPORecord).where(IPORecord.board_type.ilike("%sme%"))) or 0
    verified = db.scalar(select(func.count()).select_from(IPORecord).where(IPORecord.verification_status == "exchange_verified")) or 0
    return {"total_records": total, "mainboard": main, "sme": sme,
            "exchange_verified": verified, "candidate_or_unverified": total - verified}

@app.get("/ipos")
def list_ipos(board: str | None = None, limit: int = 100, offset: int = 0,
              db: Session = Depends(get_db)):
    limit = max(1, min(limit, 500))
    q = select(IPORecord).order_by(IPORecord.listing_date.desc()).offset(offset).limit(limit)
    if board:
        q = q.where(IPORecord.board_type.ilike(f"%{board}%"))
    rows = db.scalars(q).all()
    return [{"issue_id": r.issue_id, "company_name": r.company_name, "board": r.board_type,
             "listing_date": r.listing_date.isoformat(), "issue_price": r.issue_price_inr,
             "listing_open": r.listing_open_inr, "listing_close": r.listing_close_inr,
             "return_pct": r.return_pct, "verification_status": r.verification_status,
             "source_url": r.source_url} for r in rows]

@app.get("/ipos/{issue_id}")
def ipo_detail(issue_id: str, db: Session = Depends(get_db)):
    r = db.scalar(select(IPORecord).where(IPORecord.issue_id == issue_id))
    if not r:
        return {"error": "IPO not found"}
    gmp = db.scalars(select(GMPObservation).where(GMPObservation.issue_id == issue_id)
                     .order_by(GMPObservation.observed_at.desc())).all()
    subs = db.scalars(select(SubscriptionSnapshot).where(SubscriptionSnapshot.issue_id == issue_id)
                      .order_by(SubscriptionSnapshot.captured_at.desc())).all()
    return {"issue_id": r.issue_id, "company_name": r.company_name, "board": r.board_type,
            "listing_date": r.listing_date.isoformat(), "issue_price": r.issue_price_inr,
            "listing_open": r.listing_open_inr, "listing_close": r.listing_close_inr,
            "verification_status": r.verification_status, "source_url": r.source_url,
            "gmp_observations": [{"date": x.observed_at.isoformat(), "gmp": x.gmp_inr,
                "source": x.source_name, "status": x.verification_status} for x in gmp],
            "subscription_snapshots": [{"date": x.captured_at.isoformat(), "category": x.category,
                "times": x.times_subscribed, "source": x.source_name,
                "status": x.verification_status} for x in subs]}
