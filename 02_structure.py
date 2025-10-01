# 02_structure.py — Structurer: CSV (album,streams,daily) → JSON records
import os
import json
import uuid
import datetime as dt
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

IN_CSV   = "data/raw_blob.txt"
OUT_JSON = "data/structured.json"
SOURCE_URL = os.getenv("SOURCE_URL", "https://kworb.net/spotify/artist/6s22t5Y3prQHyaHWUN1R1C_albums.html")

def stable_id(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"ajr_album::{name.strip().lower()}"))

if __name__ == "__main__":
    df = pd.read_csv(IN_CSV, dtype=str).fillna("")
    if df.empty:
        raise SystemExit("Input CSV is empty. Run 01_collect.py first.")

    # Normalize/clean
    df.columns = [c.strip().lower() for c in df.columns]
    if "album" not in df.columns or "streams" not in df.columns:
        raise SystemExit(f"CSV must contain columns 'album' and 'streams'. Found: {list(df.columns)}")

    def to_int(x):
        s = str(x).replace(",", "").strip()
        return int(s) if s.isdigit() else None

    now = dt.datetime.now(dt.timezone.utc).isoformat()
    records = []
    for _, r in df.iterrows():
        album = r.get("album", "").strip()
        if not album:
            continue
        streams = to_int(r.get("streams", ""))
        daily   = to_int(r.get("daily", "")) if "daily" in df.columns else None

        rec = {
            "id": stable_id(album),
            "album": album,
            "streams": streams,
            "daily": daily,
            "source_url": SOURCE_URL,
            "extracted_at": now,
        }
        records.append(rec)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"Wrote {OUT_JSON} with {len(records)} records")
