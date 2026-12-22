"""Company registry: the one step every founder has to take in public.

An Indian startup can't issue shares to a fund until it is a registered company, and the
register lists its directors by name. So instead of waiting for someone to announce an exit,
watch a list of names and flag the day one of them becomes a director of a brand-new company.

The lookup is done by hand in a browser: the free directories that carry the register allow
personal reading, not republishing. Nothing from them is copied here except the date and the
outcome for founders whose startups are already public. New companies nobody has reported
stay in private/, out of the repo and off the page."""
from __future__ import annotations

import csv
import statistics
from datetime import date

from .settings import ROOT

NEW_COMPANY_DAYS = 45  # joined within this many days of registration: a founder, not a later board seat
EARLY_DAYS = 120  # some founders register the company while still serving notice


def _read(name: str) -> list[dict]:
    path = ROOT / "data" / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def same_name(watched: str, listed: str) -> bool:
    """Every word of the watched name appears in the listed one, with at most two extra (middle or family names)."""
    a, b = watched.lower().split(), listed.lower().replace("-", " ").split()
    return len(a) > 1 and set(a) <= set(b) and len(b) <= len(a) + 2


def flags(people: list[dict], appointments: list[dict]) -> list[dict]:
    """People on the watch list who became directors of a brand-new company around or after leaving.

    people: name, left_day. appointments: name, company, registered, appointed.
    A board seat at an older company is dropped, and so is anything well before they left."""
    out = []
    for p in people:
        for a in appointments:
            if not same_name(p["name"], a["name"]):
                continue
            if not 0 <= _days(a["registered"], a["appointed"]) <= NEW_COMPANY_DAYS:
                continue
            if _days(p["left_day"], a["appointed"]) < -EARLY_DAYS:
                continue
            out.append({**p, "company": a["company"], "registered": a["registered"],
                        "weeks_after_leaving": round(_days(p["left_day"], a["appointed"]) / 7)})
    return sorted(out, key=lambda r: r["registered"], reverse=True)


def cases() -> list[dict]:
    """Founders whose startups are already public: when they registered, and when the press caught up."""
    out = []
    for r in _read("registry_cases.csv"):
        r["weeks"] = round(_days(r["registered"], r["news_day"]) / 7)
        out.append(r)
    return sorted(out, key=lambda r: -date.fromisoformat(r["registered"]).toordinal())


def against_deals() -> dict:
    """How early the register would have been on Lightspeed's recent consumer deals. From data/lead_time.csv."""
    gaps, before_app, apps = {}, 0, 0
    for r in _read("lead_time.csv"):
        if not (r["registered"] and r["announced"]):
            continue
        first_news = min(x for x in (r["announced"], r["earlier_round_news"]) if x)
        gaps[r["company"]] = round(_days(r["registered"], first_news) / 7)
        if r["app_released"]:
            apps += 1
            before_app += r["registered"] < r["app_released"]
    exits = sum(bool(r["public_exit"]) for r in _read("lead_time.csv") if r["registered"] and r["announced"])
    return {"gaps": sorted(gaps.items(), key=lambda x: x[1]), "n": len(gaps), "early": sum(v > 0 for v in gaps.values()),
            "median": statistics.median(gaps.values()) if gaps else None, "apps": apps, "before_app": before_app, "exits": exits}
