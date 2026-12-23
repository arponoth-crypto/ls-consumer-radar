"""The Google Play side of the count. Google publishes about 90,000 list files for search engines; between them
they name every app. The lists don't say who makes an app or when it came out, so this only collects the
app names (packages such as com.snabbit.customer). Matching those to company names comes after, and the
details of the few that match are read one by one.

    python -m lsradar.playlist packages            # read the lists, write play_packages.txt.gz
    python -m lsradar.playlist details names.txt   # look up the matched apps, write data/play_census.csv.gz"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import httpx

from .appcensus import UA
from .settings import ROOT

INDEXES = ("https://play.google.com/sitemaps/sitemaps-index-0.xml", "https://play.google.com/sitemaps/sitemaps-index-1.xml")
_LOC = re.compile(r"<loc>([^<]+)</loc>")
_APP = re.compile(rb"store/apps/details\?id=([A-Za-z0-9_.]+)")
FIELDS = ["package", "name", "developer", "address", "released", "installs", "ratings", "stars", "genre", "website", "updated", "description"]


def packages(xml: bytes) -> set[bytes]:
    return set(_APP.findall(xml))


def _get(client: httpx.Client, url: str) -> bytes | None:
    for wait in (1, 5, 20):
        try:
            r = client.get(url)
            if r.status_code == 200:
                return r.content
        except (httpx.HTTPError, OSError):
            pass
        time.sleep(wait)
    return None


def _chunk(urls: list[str]) -> tuple[set[bytes], int]:
    """One process: a few downloads at a time, unpacked as they arrive."""
    found, failed = set(), 0
    with httpx.Client(headers=UA, timeout=60, follow_redirects=True) as client, ThreadPoolExecutor(6) as pool:
        for body in pool.map(lambda u: _get(client, u), urls):
            if body is None:
                failed += 1
                continue
            found |= packages(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)
    return found, failed


def collect(limit: int = 0, workers: int = 4) -> tuple[set[bytes], int, int]:
    urls = [u for index in INDEXES for u in _LOC.findall(httpx.get(index, headers=UA, timeout=120, follow_redirects=True).text)]
    if limit:
        urls = urls[:: max(len(urls) // limit, 1)][:limit]
    chunks = [urls[i:i + 200] for i in range(0, len(urls), 200)]
    found, failed = set(), 0
    with ProcessPoolExecutor(workers) as pool:
        for n, (some, bad) in enumerate(pool.map(_chunk, chunks), 1):
            found |= some
            failed += bad
            if n % 20 == 0:
                print(f"{n * 200:,} of {len(urls):,} list files: {len(found):,} apps", flush=True)
    return found, failed, len(urls)


def details(names: list[str], pause: float = 0.6, budget: float = 5 * 3600) -> list[dict]:
    from google_play_scraper import app
    from google_play_scraper.exceptions import NotFoundError

    out, start, streak = [], time.time(), 0
    for n, name in enumerate(names, 1):
        if time.time() - start > budget or streak >= 25:
            break
        try:
            a = app(name, lang="en", country="in")
            streak = 0
            out.append({"package": name, "name": a.get("title"), "developer": a.get("developer"), "address": " ".join((a.get("developerAddress") or "").split()),
                        "released": a.get("released"), "installs": a.get("realInstalls") or a.get("minInstalls") or 0, "ratings": a.get("ratings") or 0,
                        "stars": round(a.get("score") or 0, 1), "genre": a.get("genre"), "website": a.get("developerWebsite") or "", "updated": a.get("updated"),
                        "description": " ".join((a.get("description") or "").split())[:400]})
        except NotFoundError:  # not sold in India, or taken down
            streak = 0
        except Exception as e:  # noqa: BLE001 - one odd page shouldn't stop the count, but a run of refusals should
            streak += 1
            print(f"{name}: {type(e).__name__}", flush=True)
            time.sleep(10)
        if n % 500 == 0:
            print(f"{n:,} of {len(names):,} read, {len(out):,} kept", flush=True)
        time.sleep(pause)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Collect Google Play app names, then read the ones that match new companies")
    p.add_argument("step", choices=["packages", "details"])
    p.add_argument("names", nargs="?", type=Path, default=ROOT / "data" / "play_candidates.txt")
    p.add_argument("--files", type=int, default=0)
    p.add_argument("--out", type=Path, default=ROOT / "play_packages.txt.gz")
    p.add_argument("--part", type=int, default=0, help="which share of the names to read, from 0")
    p.add_argument("--parts", type=int, default=1)
    args = p.parse_args(argv)
    if args.step == "packages":
        found, failed, total = collect(args.files)
        with gzip.open(args.out, "wb") as f:
            f.write(b"\n".join(sorted(found)))
        print(json.dumps({"list_files": total, "failed": failed, "apps": len(found)}))
        return 0
    names = [x.strip() for x in args.names.read_text().splitlines() if x.strip()][args.part::args.parts]
    rows = details(names)
    batch = args.names.stem.removeprefix("play_candidates")  # a second list of names gets its own files
    out = ROOT / "data" / (f"play_census{batch}_{args.part}.csv.gz" if args.parts > 1 else f"play_census{batch}.csv.gz")
    with gzip.open(out, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows):,} apps written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
