"""Forward-looking score: how well a company fits what Lightspeed India says it
wants now (thesis.yaml). Kept separate from the pattern score, which measures
resemblance to past deals. Things we can't check are left out of the total
instead of counted as zero, and the share we could check is shown."""
from __future__ import annotations

import re
from functools import lru_cache

import yaml

from .settings import ROOT

SPACES = {
    "health": "health", "wellness": "health", "fitness": "health", "learning": "learning", "kids": "learning",
    "content": "content", "audio": "content", "video": "content", "credit": "fintech", "savings": "fintech",
    "investing": "fintech", "wealth": "fintech", "insurance": "fintech",
}
_AGENT = re.compile(r"(\bagent\b|on your behalf|for you\b[^.]{0,30}(automatic|done)|we (handle|do|take care)|does it for you|"
                    r"done for you|book (a|an|your|instantly)|at your (door|home)|negotiat|files? (your|the)|"
                    r"(personal|dedicated|your own) (coach|advis|tutor|manager|trainer|nutritionist|dietitian))", re.I)
_GUIDE = re.compile(r"(\bcoach|\btutor|\badvis[oe]r|\bcompanion|personali[sz]ed (plan|coach|guid)|step[- ]by[- ]step|reminder)", re.I)
_VOICE = re.compile(r"(\bvoice\b|\bspeak\b|\btalk to\b|\bbol(o|kar)\b|\bcall\b|whatsapp)", re.I)
_SMALL = re.compile(r"((₹|rs\.? ?|inr ?)([1-9]\d?|1\d\d|2\d\d)\b(?![,\d])|per day|a day\b|/day|daily (saving|plan|pack|sip)|"
                    r"weekly (plan|pack|subscription)|sachet|starting (at|from) (₹|rs))", re.I)
_HORIZONTAL = re.compile(r"(ask (me |it )?anything|all[- ]in[- ]one ai|ai chat ?bot assistant|chat ?gpt|gpt-?\d|super ?app|"
                         r"write essays|image generator)", re.I)


@lru_cache(maxsize=1)
def load() -> dict:
    data = yaml.safe_load((ROOT / "thesis.yaml").read_text(encoding="utf-8"))
    data["by_key"] = {p["key"]: p for p in data["principles"]}
    return data


def _band(pct: int, full: int, mx: int) -> int:
    """0 at 0%, full marks at `full` percent or more."""
    return round(mx * min(pct / full, 1))


def score(tags: dict, description: str, ev: dict | None, checked: dict | None = None) -> dict:
    """tags: triage tags. ev: evidence.measure() output, or None when there aren't enough reviews.
    checked: {key: [points, evidence, source]} facts a review confirmed that the store listing leaves out."""
    text = description or ""
    mx = {p["key"]: p["max"] for p in load()["principles"]}
    rows: dict[str, tuple[int | None, str]] = {}

    ai = (tags or {}).get("ai_role", "none")
    rows["ai_native"] = ({"product": mx["ai_native"], "feature": 10}.get(ai, 0),
                         {"product": "AI is the product", "feature": "AI is one feature"}.get(ai, "no AI in the listing"))
    if not text:
        rows["does_the_job"] = rows["cash_flow"] = (None, "no listing text")
    else:
        rows["does_the_job"] = ((mx["does_the_job"], "acts for the user") if _AGENT.search(text)
                                else (8, "guides the user") if _GUIDE.search(text) else (0, "informs or sells only"))
        rows["cash_flow"] = (mx["cash_flow"], "small or daily pricing in the listing") if _SMALL.search(text) else (0, "no small-ticket pricing mentioned")

    aud = set((tags or {}).get("audience") or [])
    pts, why = 0, []
    if aud & {"bharat", "vernacular"}:
        pts, why = 8, ["listing targets Bharat or Indian languages"]
    if ev and ev["indic_pct"] >= 20:
        pts, why = pts + 5, why + [f"{ev['indic_pct']}% of reviews in Indian languages"]
    if _VOICE.search(text):
        pts, why = pts + 2, why + ["voice or WhatsApp"]
    rows["bharat_native"] = (min(pts, mx["bharat_native"]), "; ".join(why) or "aimed at metro English users")

    hit = sorted({SPACES[s] for s in (tags or {}).get("segments") or [] if s in SPACES})
    rows["space"] = (mx["space"] if hit else 0, ", ".join(hit) or "outside the spaces they write about")

    if ev:
        rows["habit"] = (_band(ev["habit_pct"], 20, mx["habit"]), f"{ev['habit_pct']}% of {ev['sample']} reviews describe regular use")
        rows["outcome"] = (_band(ev["outcome_pct"], 10, mx["outcome"]), f"{ev['outcome_pct']}% of {ev['sample']} reviews name a result")
    else:
        rows["habit"] = rows["outcome"] = (None, "too few reviews to tell")

    for k, v in (checked or {}).items():
        if k in rows:
            rows[k] = (min(int(v[0]), mx[k]), v[1])

    known = {k: v[0] for k, v in rows.items() if v[0] is not None}
    possible = sum(mx[k] for k in known)
    total = round(100 * sum(known.values()) / possible) if possible else 0
    coverage = round(100 * possible / sum(mx.values()))
    warnings = [w for w in load().get("warnings", []) if w["key"] == "horizontal" and not hit and _HORIZONTAL.search(text)]
    return {
        "total": total, "coverage": coverage, "thin": coverage < load().get("min_coverage", 50),
        "rows": [{"key": p["key"], "name": p["name"], "max": p["max"], "points": rows[p["key"]][0],
                  "evidence": rows[p["key"]][1], "source": p["source"], "why": p["why"]} for p in load()["principles"]],
        "warnings": [{"name": w["name"], "why": w["why"], "source": w["source"]} for w in warnings],
    }
