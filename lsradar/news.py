"""Turns funding headlines into structured rounds (company, round, amount, investors)."""
from __future__ import annotations

import json
import logging
import re

from .schemas import FundingEvent

log = logging.getLogger(__name__)

SYSTEM = """You read Indian startup news headlines and summaries. For each item, say whether it
reports a startup raising money, and if so extract the company name exactly as written, what it
does, the round, the amount in USD (convert Rs crore at 1 Cr = $115,000 when only rupees are
given), and the investors named. Say whether it is an Indian startup selling mainly to consumers.
Use only the text given; leave fields null when the text doesn't say."""

CR_TO_USD = 115_000
_VERB = r"(?:raises|raised|bags|secures|nets|gets|closes|picks up)"


def parse_amount(text: str) -> float | None:
    t = text.replace(",", "")
    m = re.search(r"\$\s?([\d.]+)\s?(mn|million|m|k|bn)?\b", t, re.I)
    if m:
        v = float(m.group(1))
        unit = (m.group(2) or "").lower()
        return v * {"mn": 1e6, "million": 1e6, "m": 1e6, "k": 1e3, "bn": 1e9}.get(unit, 1)
    m = re.search(r"(?:rs\.?|inr|₹)\s?([\d.]+)\s?(cr|crore|lakh)", t, re.I)
    if m:
        v = float(m.group(1))
        return v * CR_TO_USD if m.group(2).lower().startswith("cr") else v * CR_TO_USD / 100
    return None


def heuristic_extract(item: dict) -> dict:
    title = item["title"]
    m = re.match(rf"^(?P<before>.+?)\s{_VERB}\b", title, re.I)
    if not m:
        return {"is_funding_round": False}
    before = m.group("before").strip()
    before = re.sub(r"^(exclusive|breaking)\s*:\s*", "", before, flags=re.I)
    for marker in (" startup ", " platform ", " app ", " brand ", " company "):
        if marker in f" {before.lower()} ":
            idx = f" {before.lower()} ".rfind(marker)
            before = f" {before} "[idx + len(marker):].strip()
    rnd = None
    rm = re.search(r"(pre-seed|pre-series [a-c]|seed|series [a-e]|bridge|angel)", title, re.I)
    if rm:
        rnd = rm.group(1)
    inv = re.search(r"led by ([^,;]+)", title, re.I)
    return {
        "is_funding_round": True, "company": before, "what_it_does": None, "round": rnd,
        "amount_usd": parse_amount(title), "investors": [inv.group(1).strip()] if inv else [],
        "is_indian_consumer": True,
    }


def feeders_in(text: str, feeders: list[str]) -> list[str]:
    """Small funds named in a headline or summary. Their deals are the pool larger funds pick from next."""
    return [f for f in feeders if re.search(rf"\b{re.escape(f)}\b", text, re.I)]


def extract(items: list[dict], settings, llm) -> list[tuple[dict, dict]]:
    """Return (item, event) pairs for items that report a round."""
    results = {}
    if llm.enabled and items:
        model = settings.config["models"]["cheap"]
        reqs = [{"custom_id": f"n{i}", "model": model, "system": SYSTEM,
                 "user": json.dumps({"headline": it["title"], "summary": it["summary"]}), "schema": FundingEvent,
                 "max_tokens": 400} for i, it in enumerate(items)]
        results = llm.many(reqs, fallback_limit=len(reqs))
    out = []
    for i, it in enumerate(items):
        res = results.get(f"n{i}")
        ev = res.model_dump() if res is not None else heuristic_extract(it)
        if ev.get("is_funding_round") and ev.get("company"):
            found = feeders_in(f"{it['title']} {it.get('summary', '')}", settings.source("funding").get("feeder_funds", []))
            ev["investors"] = list(dict.fromkeys((ev.get("investors") or []) + found))
            out.append((it, ev))
    return out
