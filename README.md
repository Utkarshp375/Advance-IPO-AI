<<<<<<< HEAD
# Advance-IPO-AI
=======
# Advanced IPO AI — Real-data foundation

This repository is a real-data ingestion/API foundation for Indian Mainboard and SME IPO research. It does **not** ship fabricated IPO rows, GMP values, subscription values, model predictions, or accuracy claims.

## Data currently wired

The importer fetches the public CSV `data/verified/ipo_cohort_verified.csv` from:
`https://github.com/bebhuvan/ipo-performance-verification`

That upstream repository describes 1,515 listings from 2020-01-01 through 2026-10-06 (463 Main Board, 1,052 SME). Its README explicitly says the IPO universe is not certified complete. Treat imported rows as `third_party_candidate`, not as independently verified records. Its methodology says listing prices were checked against official NSE/BSE bhavcopies, but this project has not yet rerun that full verification. Inspect the upstream repository's README and AGENTS.md before relying on it.

Official source directory: SEBI Curation Links for Securities Market Data:
https://www.sebi.gov.in/Curation_Links_for_Securities_Market_Data.html

## Local setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/import_historical.py
python scripts/data_quality.py
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

For PostgreSQL, set `DATABASE_URL` in `.env`, e.g.
`postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME`

## API

- `GET /health`
- `GET /stats`
- `GET /ipos?board=SME&limit=100`
- `GET /ipos/{issue_id}`

## Verification policy

- Imported historical rows remain `third_party_candidate`.
- Do not mark rows `exchange_verified` until official NSE/BSE files have been independently fetched and matched by exchange identity (ISIN/symbol/scrip code), date, issue price and listing-day OHLC.
- Preserve both NSE and BSE values when they differ; do not silently choose a value.
- GMP is unofficial. Every observation must have timestamp, named source and URL. No GMP scraper or fake default is included.
- Missing values stay NULL, never zero.
- Training is blocked until there is a sufficient exchange-verified cohort. Do not use listing outcome fields as prediction inputs.
- Before production use, add point-in-time subscription snapshots, prospectus financials, market regime features, source licensing review, rate limiting, secrets management, backups and monitoring.

## Important limitations

The upstream historical dataset starts in 2020. It does not solve 2012–2019 coverage, complete subscription history, GMP history or current IPO collection. Those require additional official-source ingestion and separate validation. Do not claim full coverage or a prediction accuracy until measured with walk-forward testing.

## Deploy

1. Create a private GitHub repository named `Advanced-IPO-AI`.
2. Upload this folder's contents to the repository root.
3. In Render, create a PostgreSQL database and a Web Service from that repository.
4. Add `DATABASE_URL` as a secret in GitHub Actions for scheduled imports.
5. Deploy the API on Render. Keep the database URL private.
>>>>>>> 8833b42 (Advance-IPO-AI)
