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
_VERB = r"(?:raises|raised|bags|secures|nets|gets|closes|picks up|lands|scores|receives|garners)"
_ROUND = re.compile(r"(pre-?\s?seed|pre-?\s?series [a-c]|\bseed\b|series [a-h]\b|\bbridge\b|\bangel\b)", re.I)
_MONEY_WORDS = re.compile(r"\b(funding|round|investment|capital)\b", re.I)
_LEAD_IN = re.compile(r"^([\[{(]?(exclusive|update|updated|breaking|funding alert|scoop)[\]})]?\s*[:|-]?\s*)+", re.I)
_PLACE = re.compile(r"^[A-Z][A-Za-z ]{2,20}[- ](based|headquartered)\s+", re.I)
# Words that end the description part of a headline: "Healthcare startup | Zoomedo".
_MARKERS = (" startup ", " platform ", " app ", " brand ", " company ", " firm ", " marketplace ", " fintech ", " edtech ",
            " healthtech ", " maker ", " venture ", " provider ", " player ", " insurtech ", " wealthtech ", " agritech ", " chain ")


def parse_amount(text: str) -> float | None:
    t = text.replace(",", "")
    m = re.search(r"(?:\$|\busd\s?|us\$)\s?([\d.]+)\s?(mn|million|m|k|bn|billion)?\b", t, re.I)
    if m:
        v = float(m.group(1).rstrip("."))
        unit = (m.group(2) or "").lower()
        return v * {"mn": 1e6, "million": 1e6, "m": 1e6, "k": 1e3, "bn": 1e9, "billion": 1e9}.get(unit, 1)
    m = re.search(r"(?:rs\.?|inr|₹)\s?([\d.]+)\s?(cr|crore|lakh|l)\b", t, re.I)
    if m:
        v = float(m.group(1).rstrip("."))
        return v * CR_TO_USD if m.group(2).lower().startswith("cr") else v * CR_TO_USD / 100
    return None


def investors_in(after: str) -> list[str]:
    """'led by A, B and C to expand' -> [A, B, C]."""
    m = re.search(r"\b(?:led by|backed by|from|co-led by)\s+(.+)$", after)
    if not m:
        return []
    s = re.split(r"\s+(?:to|for|at|in|amid|as|with|via|on|ahead|after|plans?|valuing)\s+|;|\||\(", m.group(1))[0]
    names = [n.strip(" .,'’") for n in re.split(r",\s*|\s+(?:and|&)\s+", s)]
    return [n for n in names if n and n[0].isupper() or n[:1].isdigit() and not n.lower().startswith("other")][:4]


def heuristic_extract(item: dict) -> dict:
    title = _LEAD_IN.sub("", item["title"].strip())
    m = re.match(rf"^(?P<before>.+?)\s{_VERB}\b(?P<after>.*)$", title, re.I)
    if not m:
        return {"is_funding_round": False}
    before, after = m.group("before").strip(), m.group("after")
    rm, amount = _ROUND.search(after), parse_amount(after)
    # "BharatPe secures RBI approval" is not a round: ask for an amount, a named round or the word funding.
    if amount is None and not rm and not _MONEY_WORDS.search(after):
        return {"is_funding_round": False}
    what = None
    before = _PLACE.sub("", before)
    low = f" {before.lower()} "
    cut = max((low.rfind(k) + len(k) for k in _MARKERS if k in low), default=0)
    if cut:
        name = f" {before} "[cut:].strip()
        if name:
            what, before = f" {before} "[:cut].strip(), name
    before = re.sub(r"^(ai|the)\s+(?=[A-Z])", "", before, flags=re.I).strip(" ,'’\"")
    if not before or len(before.split()) > 5 or re.search(r"\b(startups|founders?|funds?|investors?|week|these|how|why)\b", before, re.I):
        return {"is_funding_round": False}
    inv = investors_in(after)
    rnd = re.sub(r"\s+", " ", rm.group(1)) if rm else None
    if rnd:
        rnd = re.sub(r"(?i)^pre\s?-?\s?", "pre-", rnd) if rnd.lower().startswith("pre") else rnd
    return {
        "is_funding_round": True, "company": before, "what_it_does": what or (item.get("summary") or "")[:240] or None,
        "round": rnd, "amount_usd": amount, "investors": inv, "is_indian_consumer": None,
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
