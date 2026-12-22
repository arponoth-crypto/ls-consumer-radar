"""Hand-added public launches (data/launches.csv): companies without an app, or too
new for the stores to surface. The usual source is a "comes out of stealth" post.

Only companies that announced themselves go here, and only the company: no founder
names. People still in stealth stay in private/, which is never published."""
from __future__ import annotations

import csv

from ..normalize import upsert_company


def ingest(conn, settings, day: str) -> int:
    path = settings.root / "data" / "launches.csv"
    if not path.exists():
        return 0
    n = 0
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if not r.get("name"):
                continue
            upsert_company(conn, r.get("day") or day, r["name"], source="launch", website=r.get("website"),
                           description=r.get("what"), category=r.get("category") or "Launch")
            n += 1
    return n
