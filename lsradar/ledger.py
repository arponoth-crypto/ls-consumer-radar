"""The prediction ledger: the only honest test of a sourcing tool.

The first day a company reaches the top 10 it is written to data/ledger.csv with
its scores, and git history proves the date. If a funding round is reported
later, the ledger records it. After 6 to 12 months this shows how often the radar
was early, and against what base rate."""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

FIELDS = ["company", "first_top10", "pattern", "thesis", "momentum", "round_reported", "months_later", "headline"]


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def update(conn, path: Path, day: str, top: list[dict]) -> list[dict]:
    rows = read(path)
    known = {r["company"] for r in rows}
    for c in top:
        if c["name"] not in known:
            rows.append({"company": c["name"], "first_top10": day, "pattern": c.get("total"), "thesis": c.get("thesis_total"),
                         "momentum": c.get("momentum"), "round_reported": "", "months_later": "", "headline": ""})
    for r in rows:
        if r["round_reported"]:
            continue
        hit = conn.execute(
            "SELECT f.day, f.headline FROM funding_rounds f JOIN companies c ON c.id=f.company_id "
            "WHERE c.name=? AND f.day>? ORDER BY f.day LIMIT 1", (r["company"], r["first_top10"])).fetchone()
        if hit:
            months = (date.fromisoformat(hit["day"][:10]) - date.fromisoformat(r["first_top10"])).days / 30.44
            r.update(round_reported=hit["day"], months_later=f"{months:.1f}", headline=hit["headline"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return rows
