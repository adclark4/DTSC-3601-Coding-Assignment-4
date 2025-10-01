# 01_collect.py — Collector: AJR album totals from Kworb → CSV (album,streams,daily)
import os
import pathlib
import re
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter, Retry
from dotenv import load_dotenv

load_dotenv()

URL = os.getenv(
    "SOURCE_URL",
    "https://kworb.net/spotify/artist/6s22t5Y3prQHyaHWUN1R1C_albums.html",
)
OUT_PATH = pathlib.Path("data/raw_blob.txt")
DEBUG_HTML = pathlib.Path("data/last_kworb_albums.html")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# ---------- HTTP session with retries ----------
def make_session() -> requests.Session:
    s = requests.Session()
    retries = Retry(
        total=5, connect=5, read=5, backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=10)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    s.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    })
    return s

SESSION = make_session()

def fetch(url: str, timeout: int = 60) -> str:
    r = SESSION.get(url, timeout=timeout)
    r.raise_for_status()
    return r.text

def to_jina_proxy(url: str) -> str:
    parts = urlsplit(url)
    return f"https://r.jina.ai/http://{parts.netloc}{parts.path}"

# ---------- Parsing helpers ----------
NON_DIGITS = re.compile(r"[^\d]")

def clean_int(text: str) -> int | None:
    s = NON_DIGITS.sub("", text or "")
    return int(s) if s.isdigit() else None

def cell_text(td) -> str:
    a = td.find("a")
    if a and a.get_text(strip=True):
        return a.get_text(" ", strip=True)
    return td.get_text(" ", strip=True)

def find_albums_table(html: str):
    soup = BeautifulSoup(html, "html.parser")
    for table in soup.find_all("table"):
        # Get header cells (th). If none, try first row tds as headers fallback.
        header_cells = table.find_all("th")
        headers = [h.get_text(" ", strip=True).lower() for h in header_cells]
        if not headers and table.find("tr"):
            first_tr = table.find("tr")
            headers = [td.get_text(" ", strip=True).lower() for td in first_tr.find_all("td")]

        if not headers:
            continue

        has_streams = any("stream" in h for h in headers)
        has_album = any(h in ("album", "album title", "title") or "album" in h for h in headers)
        if not (has_streams and has_album):
            continue

        # Build index map
        def idx_for(*cands):
            for i, h in enumerate(headers):
                for c in cands:
                    if c in h:
                        return i
            return None

        album_idx = idx_for("album title", "album", "title")
        streams_idx = idx_for("streams", "total")
        daily_idx = idx_for("daily")

        if streams_idx is None or album_idx is None:
            continue

        # Determine data rows (skip header row if th used)
        rows = []
        trs = table.find_all("tr")
        for tr in trs:
            cells = tr.find_all("td")
            if not cells:
                continue
            # guard for short rows
            max_needed = max(x for x in [album_idx, streams_idx, daily_idx] if x is not None)
            if len(cells) <= max_needed:
                continue

            album = cell_text(cells[album_idx]).strip()
            streams = clean_int(cell_text(cells[streams_idx]))
            daily = clean_int(cell_text(cells[daily_idx])) if daily_idx is not None else None

            if album and streams is not None:
                rows.append((album, streams, daily))

        if rows:
            return rows

    return []

if __name__ == "__main__":
    print(f"[Collector] Fetching Albums table from {URL}")

    html = None
    for candidate in (URL, to_jina_proxy(URL)):
        try:
            print("[Collector] Attempt:", candidate)
            html = fetch(candidate)
            break
        except Exception as e:
            print("[Collector] Attempt failed:", repr(e))

    if html is None:
        raise SystemExit("Unable to fetch page via all strategies.")

    DEBUG_HTML.write_text(html, encoding="utf-8")

    rows = find_albums_table(html)
    if not rows:
        raise SystemExit("Could not locate/normalize Albums table. Open data/last_kworb_albums.html to inspect.")

    # Write simple CSV blob expected by 02_structure.py
    OUT_PATH.write_text(
        "album,streams,daily\n" +
        "\n".join(f"{a},{s},{'' if d is None else d}" for a, s, d in rows),
        encoding="utf-8"
    )
    print(f"[Collector] Wrote {OUT_PATH} with {len(rows)} rows")
