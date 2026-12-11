from sqlalchemy import select, func
from app.db import SessionLocal
from app.models import IPORecord

def main():
    with SessionLocal() as db:
        rows = db.scalars(select(IPORecord)).all()
    checks = {
      "records": len(rows),
      "missing_company_name": sum(not r.company_name for r in rows),
      "missing_listing_date": sum(not r.listing_date for r in rows),
      "missing_issue_price": sum(r.issue_price_inr is None for r in rows),
      "missing_listing_close": sum(r.listing_close_inr is None for r in rows),
      "candidate_records": sum(r.verification_status != "exchange_verified" for r in rows),
      "exchange_verified_records": sum(r.verification_status == "exchange_verified" for r in rows),
    }
    print(checks)
    print("No missing value is converted to zero. Candidate records are not training-certified.")

if __name__ == "__main__":
    main()
