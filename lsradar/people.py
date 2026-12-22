"""Founders first: senior people who have just left to start something.

Three public sources, each read differently:
- resignation letters filed with the stock exchange (collectors/filings.py, daily)
- press reports of exits (collectors/exits.py, daily)
- data/open_founders.csv: people who have said publicly that they are starting up,
  checked by hand, with no funding round found on the day they were checked

Only public statements are listed. Someone who has quietly changed a LinkedIn
title is never put on the page; finder_links() lets a reader search their own network."""
from __future__ import annotations

import csv
import statistics
from datetime import date
from urllib.parse import quote

from .settings import ROOT

ALMA = ["Swiggy", "Zepto", "Flipkart", "Meesho", "Zomato", "Blinkit", "CRED", "PhonePe", "Razorpay", "Myntra", "Urban Company", "Ola", "Dream11", "Paytm", "Groww"]
INDIA = "102713980"  # LinkedIn's id for India


def _read(name: str) -> list[dict]:
    path = ROOT / "data" / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def open_founders(day: str) -> list[dict]:
    ref, out = date.fromisoformat(day), []
    for r in _read("open_founders.csv"):
        ago = (ref - date.fromisoformat(r["public_day"])).days
        if ago < 0:
            continue
        r["days"] = ago
        r["weeks"] = round(ago / 7)
        r["still_there"] = bool(r["last_day"]) and r["last_day"] > day
        r["until"] = f"{date.fromisoformat(r['last_day']):%B %Y}" if r["still_there"] else ""
        r["about"] = r["public_day"].endswith("-01")  # only the month is known
        r["filed"] = "bseindia.com" in r["source"]
        out.append(r)
    return sorted(out, key=lambda r: r["days"])


def study() -> dict:
    """What 142 past exits say about who goes on to start a company. Counted from data/exits_study.csv."""
    rows = _read("exits_study.csv")
    old = [r for r in rows if not r["left"].startswith("2026")]  # this year's leavers haven't had time

    def line(label, group):
        return {"label": label, "n": len(group), "founded": sum(r["founded"] == "yes" for r in group)}

    gaps = {}
    for r in old:
        # one gap per startup, from the founder whose exit came first; people who joined after the round don't count
        if r["founded"] == "yes" and len(r["left"]) >= 7 and len(r["first_round"]) >= 7:
            a, b = r["left"][:7], r["first_round"][:7]
            m = (int(b[:4]) - int(a[:4])) * 12 + int(b[5:]) - int(a[5:])
            if m > 0:
                gaps[r["startup"]] = max(m, gaps.get(r["startup"], 0))
    return {"total": len(rows), "old": len(old), "all": line("Everyone", old),
            "said": [line("Said they were starting up", [r for r in old if r["said"] == "starting up"]),
                     line("Gave another reason", [r for r in old if r["said"] == "another reason"]),
                     line("No reason found", [r for r in old if r["said"] == "not found"])],
            "who": [line("Co-founders", [r for r in old if r["group"] == "co-founder"]),
                    line("Business, product, tech, marketing", [r for r in old if r["group"] == "operator"]),
                    line("Finance, HR, legal", [r for r in old if r["group"] == "support"])],
            "gaps": sorted(gaps.values()), "median_gap": statistics.median(gaps.values()) if gaps else None}


def finder_links() -> list[dict]:
    """LinkedIn searches the reader opens with their own login. Nothing is fetched or stored here."""
    base = "https://www.linkedin.com/search/results/people/?keywords={q}&geoUrn=%5B%22" + INDIA + "%22%5D&origin=FACETED_SEARCH"
    return [{"company": c, "url": base.format(q=quote(f"stealth founder ex-{c}"))} for c in ALMA]


def letters(conn, day: str, days: int = 200) -> list[dict]:
    """Recent filings where the reason points towards starting something. The rest aren't worth naming people for."""
    from .db import days_before

    return [dict(r) for r in conn.execute(
        "SELECT * FROM filings WHERE day>=? AND person!='' AND kind!='support' AND reason IN ('starting up','own pursuits') ORDER BY reason='starting up' DESC, day DESC LIMIT 15",
        (days_before(day, days),))]


def letter_counts(conn) -> dict:
    rows = conn.execute("SELECT reason, COUNT(*) n FROM filings GROUP BY reason ORDER BY n DESC").fetchall()
    return {"total": sum(r["n"] for r in rows), "by": [(r["reason"], r["n"]) for r in rows]}
