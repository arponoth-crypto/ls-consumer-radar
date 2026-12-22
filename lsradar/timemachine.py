"""The time-machine test: would the radar have picked Lightspeed's deals before they happened?

The Wayback Machine keeps old copies of Google Play pages. For each past deal with
a copy from before the round, this runs today's rules on what the page said that
day (installs shown, release date, wording) and asks where it would have ranked
among the apps the radar considers now.

    python -m lsradar.timemachine

Fair to the field: everyone is scored on listing text and install speed only, since
that is all an old page shows. No founder facts, reviews or charts for anyone.
Listing text is kept in private/ (it belongs to the app makers); the results and
the archive links are public, so each row can be checked by hand."""
from __future__ import annotations

import csv
import json
import math
from datetime import date

from . import db, gates, heuristics, thesis, triage
from .settings import ROOT, load

SRC, TEXT, OUT = ROOT / "data" / "timemachine.csv", ROOT / "private" / "timemachine_text.json", ROOT / "data" / "timemachine_results.json"


def speed(installs: float, released: str | None, day: str) -> float:
    """0 to 100, the same scale as the momentum signal: 10 installs a day to 10,000 a day."""
    if not installs or not released:
        return 0.0
    days = max((date.fromisoformat(day) - date.fromisoformat(released[:10])).days, 30)
    return 100 * max(0.0, min(1.0, (math.log10(max(installs / days, 1e-9)) - 1) / 3))


def quick(facts: dict, day: str, weights: dict) -> dict:
    """Pattern, thesis and speed from a listing alone."""
    tri = heuristics.triage(facts)
    pattern = heuristics.score({**facts, "one_line": tri["one_line"], "kind": tri["kind"], "tags": tri["tags"], "founders": [], "rounds": []},
                               date.fromisoformat(day))["total"]
    fit = thesis.score(tri["tags"], facts.get("description") or "", None)["total"]
    s = speed(facts.get("installs") or 0, facts.get("released"), day)
    return {"pattern": pattern, "thesis": fit, "speed": round(s), "score": weights["pattern"] * pattern + weights["thesis"] * fit + weights["momentum"] * s,
            "score_no_thesis": (weights["pattern"] * pattern + weights["momentum"] * s) / (weights["pattern"] + weights["momentum"])}


def field(conn, settings, weights: dict, day: str) -> list[dict]:
    """Every app the radar would consider today, scored the same limited way."""
    out = []
    for r in conn.execute("SELECT * FROM companies WHERE play_id IS NOT NULL").fetchall():
        if not triage.eligible(r, settings)[0] or not triage.alive(conn, r):
            continue
        n = conn.execute("SELECT value FROM signals WHERE company_id=? AND kind='install_band' ORDER BY day DESC LIMIT 1", (r["id"],)).fetchone()
        facts = {"name": r["name"], "description": (r["description"] or "")[:600], "category": r["category"], "released": r["released"],
                 "developer_address": r["developer_address"], "installs": int(n["value"]) if n else 0}
        out.append(quick(facts, day, weights))
    return out


def run() -> dict:
    settings = load()
    weights = settings.config["priority_weights"]
    texts = json.loads(TEXT.read_text(encoding="utf-8"))
    conn = db.connect(settings.db_path)
    today = conn.execute("SELECT MAX(day) FROM runs").fetchone()[0]
    pool = field(conn, settings, weights, today)
    rows = []
    for r in csv.DictReader(SRC.open(encoding="utf-8")):
        name, text = texts[f"{r['company']} {r['snapshot']}"]
        n = int(r["installs_shown"])
        row = {"name": name, "developer": r["developer"], "website": None, "developer_address": "India", "description": text, "category": "App",
               "released": r["released"], "play_id": "x", "ios_id": None, "details_day": r["snapshot"]}
        ok, why = gates.check({**row, "website": "https://own.site"}, r["snapshot"], settings.config.get("max_age_months", 48), False, n, None)
        if ok and n >= settings.config.get("established_installs", 10_000_000):
            ok, why = False, "already large"
        q = quick({**row, "installs": n}, r["snapshot"], weights)
        before = (date.fromisoformat(r["announced"]) - date.fromisoformat(r["snapshot"])).days / 30.44
        rows.append({"company": r["company"], "snapshot": r["snapshot"], "months_before": round(before, 1), "installs": n, "passes": ok, "why_not": why,
                     "pattern": q["pattern"], "thesis": q["thesis"], "speed": q["speed"],
                     "rank": 1 + sum(p["score"] > q["score"] for p in pool), "rank_no_thesis": 1 + sum(p["score_no_thesis"] > q["score_no_thesis"] for p in pool),
                     "field": len(pool), "note": r["note"], "archive": r["archive"]})
    res = {"day": today, "field": len(pool), "rows": rows}
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    out = run()
    print(f"Field: {out['field']} apps the radar would consider on {out['day']}")
    for r in out["rows"]:
        print(f"{r['company']:<12}{r['snapshot']}  {r['months_before']:>5} months before  {r['installs']:>10,}+  "
              f"{'passes' if r['passes'] else 'OUT: ' + r['why_not']:<26} pattern {r['pattern']}, fit {r['thesis']}, speed {r['speed']}, "
              f"rank {r['rank']} of {r['field']} ({r['rank_no_thesis']} without the thesis score)")
