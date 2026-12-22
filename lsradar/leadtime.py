"""Lead-time test: would the radar have seen Lightspeed's own deals early enough?

    python -m lsradar.leadtime

Announcements flatter any sourcing tool, because investors meet founders long
before. SuperLiving's founder said on Lightspeed's own show that they had been
talking for almost 8 months before the Series A. So the strict test asks whether
the first findable trace came more than 8 months before the round, dated by when
Lightspeed was actually in where a filing shows that, and by the announcement
otherwise. The 8 months comes from one founder's memory of one deal."""
from __future__ import annotations

import csv
import json
from datetime import date

from .settings import ROOT

CONTACT_MONTHS = 8
CONTACT_SOURCE = "https://www.youtube.com/watch?v=B1LDJF7UuUg"
LABELS = {"public_exit": "founder's exit in the news", "app_released": "app release", "earlier_round_news": "earlier round in the news"}


def _d(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


def months(a: date | None, b: date | None) -> float | None:
    return round((b - a).days / 30.44, 1) if a and b else None


def run() -> dict:
    rows = []
    with (ROOT / "data" / "lead_time.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            seen = {k: _d(r[k]) for k in LABELS if r.get(k)}
            first = min(seen, key=seen.get) if seen else None
            ann, inn = _d(r["announced"]), _d(r["lightspeed_in_by"])
            before_ann = months(seen[first], ann) if first else None
            before_in = months(seen[first], inn or ann) if first else None
            rows.append({
                "company": r["company"], "signal": LABELS[first] if first else None, "signal_day": str(seen[first]) if first else None,
                "announced": r["announced"] or None, "in_by": r["lightspeed_in_by"] or None, "in_source": r["lightspeed_in_source"] or None,
                "before_announcement": before_ann, "before_in": before_in,
                "margin": round(before_in - CONTACT_MONTHS, 1) if before_in is not None else None,
            })
    dated = [r for r in rows if r["margin"] is not None]
    return {"rows": sorted(rows, key=lambda r: -(r["margin"] if r["margin"] is not None else -999)),
            "dated": len(dated), "easy": sum(r["before_announcement"] >= 6 for r in dated),
            "strict": sum(r["margin"] > 0 for r in dated), "contact_months": CONTACT_MONTHS, "contact_source": CONTACT_SOURCE}


def main() -> None:
    res = run()
    (ROOT / "data" / "lead_time_results.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    for r in res["rows"]:
        print(f"{r['company']:12} {str(r['signal_day']):11} {str(r['before_announcement']):>6} before news  margin {r['margin']}")
    print(f"6+ months before the announcement: {res['easy']} of {res['dated']}")
    print(f"Before the likely first conversation: {res['strict']} of {res['dated']}")


if __name__ == "__main__":
    main()
