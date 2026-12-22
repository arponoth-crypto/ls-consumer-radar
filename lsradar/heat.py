"""Category heat: which search terms are filling up with new apps.

Compares apps released in the last 6 months with the 6 months before, using
Play release dates. It works from the first run because it doesn't need history.
Play search returns a limited list per term, so read it as a direction, not a count."""
from __future__ import annotations

from .db import days_before


def table(conn, day: str, min_new: int = 3) -> list[dict]:
    cut, prev = days_before(day, 182), days_before(day, 364)
    out = []
    for t in conn.execute("SELECT DISTINCT term FROM app_terms ORDER BY term").fetchall():
        rows = conn.execute(
            "SELECT c.name, c.released FROM app_terms a JOIN companies c ON c.id=a.company_id "
            "WHERE a.term=? AND c.released IS NOT NULL", (t["term"],)).fetchall()
        new = sorted((r for r in rows if r["released"] > cut), key=lambda r: r["released"], reverse=True)
        old = sum(1 for r in rows if prev < r["released"] <= cut)
        if len(new) >= min_new:
            out.append({"term": t["term"], "new": len(new), "before": old, "change": len(new) - old,
                        "examples": [r["name"] for r in new[:3]]})
    return sorted(out, key=lambda x: (-x["change"], -x["new"]))
