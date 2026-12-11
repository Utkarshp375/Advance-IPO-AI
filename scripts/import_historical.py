import os, io, hashlib, requests
import pandas as pd
from datetime import datetime
from sqlalchemy import select
from app.db import Base, engine, SessionLocal
from app.models import IPORecord

URL = os.getenv("DATASET_URL",
 "https://raw.githubusercontent.com/bebhuvan/ipo-performance-verification/main/data/verified/ipo_cohort_verified.csv")

def val(row, key):
    x = row.get(key)
    if pd.isna(x) or x == "":
        return None
    return x

def main():
    Base.metadata.create_all(bind=engine)
    response = requests.get(URL, timeout=90, headers={"User-Agent": "AdvancedIPOAI/0.1"})
    response.raise_for_status()
    raw = response.content
    digest = hashlib.sha256(raw).hexdigest()
    df = pd.read_csv(io.BytesIO(raw))
    required = {"issue_id","company_name","board_type","listing_date","issue_price_inr",
                "listing_open_inr","listing_close_inr"}
    missing = required - set(df.columns)
    if missing:
        raise SystemExit(f"Dataset schema changed; missing columns: {sorted(missing)}")
    inserted = updated = 0
    with SessionLocal() as db:
        for _, row in df.iterrows():
            issue_id = str(row["issue_id"])
            rec = db.scalar(select(IPORecord).where(IPORecord.issue_id == issue_id))
            if rec is None:
                rec = IPORecord(issue_id=issue_id, company_name=str(row["company_name"]),
                    board_type=str(row["board_type"]), listing_date=pd.to_datetime(row["listing_date"]).date(),
                    source_url=URL, source_sha256=digest,
                    verification_status="third_party_candidate")
                db.add(rec); inserted += 1
            else:
                updated += 1
                rec.company_name = str(row["company_name"])
                rec.board_type = str(row["board_type"])
                rec.listing_date = pd.to_datetime(row["listing_date"]).date()
                rec.source_url = URL
                rec.source_sha256 = digest
                # Preserve exchange_verified status; do not downgrade a manually verified record.
            for field in ["issue_price_inr","venue","price_exchange","listing_open_inr",
                          "listing_close_inr","return_pct","nse_symbol","nse_series","nse_close",
                          "bse_symbol","bse_series","bse_close","note"]:
                mapped = "source_note" if field == "note" else field
                if hasattr(rec, mapped):
                    setattr(rec, mapped, val(row, field))
        db.commit()
    print(f"Rows in source: {len(df)} | inserted: {inserted} | updated: {updated}")
    print(f"SHA256: {digest}")
    print("Status: third_party_candidate. Run official NSE/BSE verification before model training.")

if __name__ == "__main__":
    main()
