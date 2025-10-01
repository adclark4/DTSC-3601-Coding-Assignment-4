# 03_load.py — Loader: upsert AJR album streams into Supabase
import os
import json
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
TABLE_NAME   = os.getenv("TABLE_NAME", "ajr_albums_streams")
IN_JSON      = "data/structured.json"

def to_iso(dt_like) -> str:
    ts = pd.to_datetime(dt_like, errors="coerce", utc=True)
    return ts.isoformat()

if __name__ == "__main__":
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise SystemExit("Missing SUPABASE_URL or SUPABASE_ANON_KEY in .env")

    sb = create_client(SUPABASE_URL, SUPABASE_KEY)
    records = json.load(open(IN_JSON, "r", encoding="utf-8"))

    # Normalize extracted_at; add updated_at now
    now_iso = pd.Timestamp.now(tz="UTC").isoformat()
    for r in records:
        r["extracted_at"] = to_iso(r["extracted_at"])
        r["updated_at"] = now_iso

    inserted = 0
    for rec in records:
        res = sb.table(TABLE_NAME).upsert(rec, on_conflict="id").execute()
        inserted += len(res.data or [])
    print(f"Upserted {inserted} rows into {TABLE_NAME}")
