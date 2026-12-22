"""Private founder watch. Not part of the daily job, never published.

    python -m lsradar.founders            # reads private/founders.csv

People who have just left a job or gone into stealth have often told nobody but
their LinkedIn page. Listing them on a public site would be unfair to them, so
this reads and writes only in private/, which git ignores.

The score orders a reading list. It can't judge a founder. No points for college:
in published tests on founder profiles, education prestige misled more than it helped."""
from __future__ import annotations

import csv
import re
import sys
from datetime import date

from .db import today
from .heuristics import _SCALED, _SENIOR
from .settings import ROOT

_FOUNDER = re.compile(r"\b(ex-?)?(co-?)?founder\b|\bfounded\b", re.I)
_EXIT = re.compile(r"(acquired|sold to|exit(ed)?\b|\bipo\b|listed)", re.I)
_CONSUMER = re.compile(r"(consumer|marketplace|commerce|delivery|content|edtech|health|fintech|growth|user|app\b|brand)", re.I)


def score(row: dict, ref: date) -> tuple[int, list[str]]:
    bg = " ".join(filter(None, [row.get("background"), row.get("left_company")]))
    building = row.get("building") or ""
    pts, why = 0, []

    def add(n: int, reason: str) -> None:
        nonlocal pts
        pts += n
        why.append(f"+{n} {reason}")

    senior, scaled = re.search(_SENIOR, bg, re.I), re.search(_SCALED, bg, re.I)
    if senior and scaled:
        add(35, "senior at a scaled consumer company")
    elif scaled:
        add(18, "worked at a scaled consumer company")
    elif senior:
        add(12, "senior role elsewhere")
    if _FOUNDER.search(bg):
        add(20, "has founded before")
        if _EXIT.search(bg):
            add(10, "with an exit")
    if _CONSUMER.search(building):
        add(20, "building something consumer")
    elif _CONSUMER.search(bg):
        add(10, "consumer experience")
    try:
        age = (ref - date.fromisoformat(row.get("day") or "")).days
        if 0 <= age <= 45:
            add(15, "moved in the last 45 days")
        elif age <= 120:
            add(8, "moved in the last 4 months")
    except ValueError:
        pass
    return min(pts, 100), why


def main() -> int:
    src = ROOT / "private" / "founders.csv"
    if not src.exists():
        print("No private/founders.csv yet. Copy private/founders.example.csv and fill it in.")
        return 1
    ref = date.fromisoformat(today())
    with src.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["score"], why = score(r, ref)
        r["why"] = "; ".join(why)
    rows.sort(key=lambda r: -r["score"])
    out = ROOT / "private" / "founders_ranked.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["name"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['score']:>3}  {r['name']}: {r['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
