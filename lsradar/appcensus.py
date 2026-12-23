"""Every app, not a search. Reads the lists of apps Apple publishes for search engines, keeps the ones
sold in India and created since January 2025, asks Apple's public lookup who sells each one, and keeps
the Indian private companies.

    python -m lsradar.appcensus                 # the full count, about two hours
    python -m lsradar.appcensus --files 20      # a small sample

Searching the App Store with 380 everyday words found roughly a quarter of what this finds. The output is
data/app_census.csv.gz; matching its sellers to the company register says which companies are new."""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import date

import httpx

from .collectors.wide import COMPANY
from .settings import ROOT

INDEXES = ("https://apps.apple.com/sitemaps_apps_index_app_1.xml", "https://apps.apple.com/sitemaps_apps_index_new-app_1.xml")
LOOKUP = "https://itunes.apple.com/lookup"
FIRST_ID_2025 = 6_739_000_000  # app numbers go up with time; Rally, out on 24 January 2025, is 6740267164
UA = {"User-Agent": "ls-consumer-radar (independent student project; github.com/arponoth-crypto/ls-consumer-radar)"}
_LOC = re.compile(r"<loc>([^<]+)</loc>")
_INDIA = re.compile(rb'apple\.com/in/app/[^"<]*?id(\d{6,12})')
_ELSEWHERE = re.compile(r"(\(private\)|\(pvt|\bsmc\b|pakistan|lanka|bangladesh|nepal)", re.I)
FIELDS = ["id", "name", "seller", "released", "genre", "ratings", "stars", "languages", "website", "description"]


def india_ids(xml: bytes, first: int = FIRST_ID_2025) -> set[int]:
    return {i for i in map(int, _INDIA.findall(xml)) if i >= first}


def _read(url: str) -> tuple[set[int], bool]:
    for wait in (2, 10, 30):
        try:
            r = httpx.get(url, headers=UA, timeout=60, follow_redirects=True)
            if r.status_code == 200:
                body = r.content
                return india_ids(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body), True
        except (httpx.HTTPError, OSError):
            pass
        time.sleep(wait)
    return set(), False


def is_indian_company(seller: str | None) -> bool:
    return bool(COMPANY.search(seller or "")) and not _ELSEWHERE.search(seller or "")


def row(app: dict) -> dict:
    return {"id": app.get("trackId"), "name": app.get("trackName"), "seller": app.get("sellerName"), "released": (app.get("releaseDate") or "")[:10],
            "genre": app.get("primaryGenreName"), "ratings": app.get("userRatingCount") or 0, "stars": round(app.get("averageUserRating") or 0, 1),
            "languages": " ".join(app.get("languageCodesISO2A") or []), "website": app.get("sellerUrl") or "",
            "description": " ".join((app.get("description") or "").split())[:400]}


def lookup(ids: list[int], country: str = "in", pause: float = 3.1, budget: float = 4 * 3600) -> tuple[list[dict], int, int]:
    """(Indian company apps, apps Apple returned, app numbers asked about). Apple allows about 20 calls a minute."""
    kept, returned, asked, start = [], 0, 0, time.time()
    for i in range(0, len(ids), 200):
        if time.time() - start > budget:
            break
        batch = ids[i:i + 200]
        for wait in (30, 60, 120, 0):
            try:
                r = httpx.get(LOOKUP, params={"country": country, "id": ",".join(map(str, batch))}, headers=UA, timeout=60)
                if r.status_code == 200:
                    found = [a for a in r.json().get("results", []) if a.get("trackId")]
                    returned += len(found)
                    asked += len(batch)
                    kept += [row(a) for a in found if is_indian_company(a.get("sellerName"))]
                    break
            except (httpx.HTTPError, ValueError):
                pass
            time.sleep(wait)
        if (i // 200) % 50 == 0:
            print(f"looked up {asked:,} of {len(ids):,}: {len(kept):,} from Indian companies", flush=True)
        time.sleep(pause)
    return kept, returned, asked


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Count every app sold in India by a new Indian company")
    p.add_argument("--files", type=int, default=0, help="only read this many of Apple's list files (0 = all)")
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args(argv)
    urls = [u for index in INDEXES for u in _LOC.findall(httpx.get(index, headers=UA, timeout=60, follow_redirects=True).text)]
    if args.files:
        urls = urls[:: max(len(urls) // args.files, 1)][: args.files]
    ids, failed = set(), 0
    with ProcessPoolExecutor(args.workers) as pool:
        for n, (found, ok) in enumerate(pool.map(_read, urls, chunksize=4), 1):
            ids |= found
            failed += not ok
            if n % 200 == 0:
                print(f"read {n} of {len(urls)} list files: {len(ids):,} apps", flush=True)
    kept, returned, asked = lookup(sorted(ids))
    kept = sorted({r["id"]: r for r in kept}.values(), key=lambda r: r["released"], reverse=True)
    with gzip.open(ROOT / "data" / "app_census.csv.gz", "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(kept)
    summary = {"day": date.today().isoformat(), "list_files": len(urls), "files_failed": failed, "apps_in_india_since_2025": len(ids),
               "looked_up": asked, "returned": returned, "indian_company_apps": len(kept), "sellers": len({r["seller"] for r in kept})}
    (ROOT / "data" / "app_census.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
