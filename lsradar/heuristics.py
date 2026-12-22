"""Rule-based triage and scoring. Used in demo mode, in tests, and as a fallback
when no Anthropic key is set. Cruder than Claude, but it follows the same rubric."""
from __future__ import annotations

import re
from datetime import date

from . import rubric

TIER1 = ["accel", "elevation", "nexus", "peak xv", "sequoia", "matrix", "z47", "lightspeed", "blume",
         "kalaari", "stellaris", "chiratae", "general catalyst", "bessemer", "tiger", "prosus",
         "info edge", "3one4", "prime venture", "bain capital"]

_SEGMENT_WORDS = {
    "savings": ["saving", "deposit", "gullak", "piggy"], "credit": ["credit", "loan", "cibil"],
    "investing": ["invest", "stock", "trading", "mutual fund"], "fintech": ["upi", "payment", "wallet", "fd "],
    "learning": ["learn", "exam", "course", "class", "padh", "study"], "kids": ["kids", "children", "child"],
    "jobs": ["job", "naukri", "rozgar", "hiring"], "health": ["health", "doctor", "medicine", "vet"],
    "wellness": ["wellness", "mental", "meditat", "companion"], "fitness": ["fitness", "workout", "yoga"],
    "home_services": ["at home", "home service", "cleaning", "repair", "tailor"], "beauty": ["beauty", "salon", "makeup"],
    "fashion": ["fashion", "clothing", "wear", "kurta"], "quick_commerce": ["minutes", "10 min", "instant delivery"],
    "grocery": ["grocery", "kirana"], "content": ["stories", "series", "drama", "news"], "audio": ["audio", "podcast"],
    "video": ["video", "reels", "shorts"], "social": ["friends", "chat", "community"], "pets": ["pet", "dog", "cat"],
    "astrology": ["astro", "kundli", "horoscope"], "wedding": ["wedding", "shaadi"], "gaming": ["game", "play to"],
}


def _months_between(d: str | None, ref: date) -> float | None:
    if not d:
        return None
    m = re.match(r"(\d{4})-(\d{2})(?:-(\d{2}))?", d)
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    return (ref.year - y) * 12 + (ref.month - mo)


def triage(item: dict) -> dict:
    text = f"{item.get('name', '')} {item.get('description', '')}".lower()
    addr = (item.get("developer_address") or "").lower()
    is_indian = True if ("india" in addr or re.search(r"\b(hindi|bharat|indian|₹|rs\.?\s?\d)", text)) else None
    if addr and "india" not in addr and any(c in addr for c in ["singapore", "usa", "united states", "china", "hong kong", "united kingdom"]):
        is_indian = False
    installs = item.get("installs") or 0
    if re.search(r"\b(brand|apparel|skincare|cosmetic|snack|our collection|handcrafted)\b", text):
        kind = "d2c_brand"
    elif "game" in (item.get("category") or "").lower():
        kind = "game"
    elif re.search(r"\b(loan|credit|saving|invest|deposit|upi|insurance|mutual fund|gold)\b", text):
        kind = "fintech"
    elif re.search(r"(deliver|at home|in \d+ min|book a|doorstep|service)", text):
        kind = "service"
    elif re.search(r"\b(marketplace|sellers|discover)\b", text):
        kind = "marketplace"
    else:
        kind = "app_platform"
    if is_indian is False:
        kind = "foreign"
    if installs >= 50_000_000:
        kind, stage = "incumbent", "later"
    else:
        stage = "unknown"
    segs = [s for s, words in _SEGMENT_WORDS.items() if any(w in text for w in words)][:3]
    aud = []
    if re.search(r"(hindi|tamil|telugu|bengali|marathi|odia|vernacular|tier|bharat|small town|regional|bhojpuri|non-metro|"
                 r"first-time internet|self-employed|shopkeeper|kirana|gig worker|blue-collar|grey-collar|indian languages)", text):
        aud += ["bharat", "vernacular"]
    if re.search(r"(gen z|students|college)", text):
        aud.append("genz")
    if not aud:
        aud = ["metro"]
    if re.search(r"\bai[ -](\w+ )?(companion|coach|agent|tutor|assistant|doctor|astrologer|teacher|trainer|nutritionist|advis[oe]r|mentor|"
                 r"stylist|therapist|friend|dost|expert)|ai[- ]powered|ai[- ]native|\bai app\b", text):
        ai = "product"
    elif re.search(r"\bai\b", text):
        ai = "feature"
    else:
        ai = "none"
    model_type = {"fintech": "fintech", "service": "ops_service", "marketplace": "marketplace",
                  "d2c_brand": "brand"}.get(kind, "platform")
    return {
        "is_indian": is_indian, "is_consumer": True, "kind": kind, "stage_guess": stage,
        "one_line": (item.get("description") or item.get("name") or "")[:90].split(".")[0],
        "tags": {"segments": segs, "model_type": model_type, "audience": aud[:3], "ai_role": ai},
        "reason": "rule-based triage (no Claude key)",
    }


_SENIOR = r"(\bvp\b|vice president|\bhead\b|director|chief|\bcxo\b|\bceo\b|\bcoo\b|\bcbo\b|\bcto\b|\bcpo\b|founding team|general manager|\bpartner\b|product leader|business officer)"
_SCALED = r"(large indian|scaled|flipkart|swiggy|zomato|meesho|zepto|ola\b|oyo|paytm|phonepe|cred\b|myntra|unacademy|urban company|pocket fm|sharechat|amazon india)"
_ROUND = re.compile(
    r"raised\s+((?:rs\.?\s?|inr\s?|₹\s?)?\$?\s?[\d.,]+\s?(?:mn|m|million|k|cr|crore)?)\s+in (?:a |its )?"
    r"(pre-seed|seed|series [a-c]|pre-series a)\b([^.]*?)\s+in "
    r"(january|february|march|april|may|june|july|august|september|october|november|december) (\d{4})", re.I)
_MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                        "september", "october", "november", "december"], start=1)}


def founder_type(background: str) -> str:
    b = background.lower()
    if re.search(r"(co-?founded|founded|previous startup|own startup)[^.;]*(sold|acquired|exit|listed)", b):
        return "repeat_exit"
    if re.search(_SENIOR, b) and re.search(_SCALED, b):
        return "scaled_operator"
    if re.search(r"(investor|venture|vc fund|principal at)", b):
        return "investor"
    if re.search(r"(google|microsoft|apple|meta|amazon)", b):
        return "bigtech"
    if re.search(r"(ex-|former|previously|worked at|creator|expert)", b):
        return "domain_creator"
    if re.search(r"(first-time|first time|college|student)", b):
        return "first_time"
    return "unknown"


def dedupe_rounds(rounds: list[dict]) -> list[dict]:
    """One entry per (round, month); newest first."""
    seen, out = set(), []
    for r in sorted(rounds, key=lambda x: x.get("date") or "", reverse=True):
        key = ((r.get("round") or "").lower(), (r.get("date") or "")[:7])
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def enrich(results: list[dict]) -> dict:
    """Pull founders and rounds out of search snippets with regexes (fallback when there's no Claude key)."""
    from .news import parse_amount

    founders, rounds, traction = {}, [], []
    for r in results:
        text = r.get("content") or ""
        for m in re.finditer(r"(?i:founded by|co-founder|founder)\s+([A-Z][a-z]+ [A-Z][a-z]+),?\s*([^.;]*)", text):
            name, bg = m.group(1), m.group(2).strip()
            if name not in founders:
                founders[name] = {"name": name, "background": bg or "background not public",
                                  "founder_type": founder_type(bg), "source_url": r.get("url")}
        rm = _ROUND.search(text)
        if rm:
            month = _MONTHS.get(rm.group(4).lower())
            lead = re.search(r"led by (.+)$", rm.group(3).strip())
            rounds.append({"round": rm.group(2), "amount_usd": parse_amount(rm.group(1)),
                           "date": f"{rm.group(5)}-{month:02d}" if month else rm.group(5),
                           "lead": lead.group(1).strip() if lead else None, "investors": [], "source_url": r.get("url")})
        for m in re.finditer(r"([\d.]+\s?(?:million|lakh|M|k)\+?\s+(?:users|installs|downloads|paying users|orders))", text):
            traction.append({"fact": m.group(1), "source_url": r.get("url")})
    rounds = dedupe_rounds(rounds)
    return {"founders": list(founders.values()), "rounds": rounds, "traction_facts": traction[:3],
            "is_brand": False, "community_note": None}


def score(facts: dict, ref: date | None = None) -> dict:
    """Score facts against the rubric with simple rules. Returns criteria + total."""
    ref = ref or date.today()
    pts: dict[str, int] = {}
    ev: dict[str, str] = {}

    ftype_points = {"repeat_exit": 25, "scaled_operator": 20, "investor": 15, "domain_creator": 12,
                    "bigtech": 12, "first_time": 5, "unknown": 5}
    founders = facts.get("founders") or []
    if founders:
        best = max(founders, key=lambda f: ftype_points.get(f.get("founder_type", "unknown"), 5))
        pts["founder"] = ftype_points.get(best.get("founder_type", "unknown"), 5)
        ev["founder"] = best.get("background") or "founder background"
    else:
        pts["founder"], ev["founder"] = 5, "founder background not public"

    rounds = facts.get("rounds") or []
    latest = rounds[0] if rounds else None
    if latest:
        months = _months_between(latest.get("date"), ref)
        amount = latest.get("amount_usd") or 0
        lead = (latest.get("lead") or " ".join(latest.get("investors") or [])).lower()
        if months is not None and 2 <= months <= 9 and 0 < amount <= 3_000_000:
            pts["round_timing"], ev["round_timing"] = 15, f"small round {months:.0f} months ago"
        elif any(t in lead for t in TIER1):
            pts["round_timing"], ev["round_timing"] = 12, f"earlier round led by {latest.get('lead') or 'a tier-1 fund'}"
        else:
            pts["round_timing"], ev["round_timing"] = (10, "strong founder, no qualifying round") if pts["founder"] >= 15 else (5, "round timing outside the pattern")
    else:
        pts["round_timing"], ev["round_timing"] = (10, "no outside round, strong founder") if pts["founder"] >= 15 else (5, "no round found, founder unknown")

    aud = set((facts.get("tags") or {}).get("audience") or [])
    if aud & {"bharat", "vernacular"}:
        pts["who"], ev["who"] = 15, "serves Bharat or vernacular users"
    elif aud & {"genz", "global"}:
        pts["who"], ev["who"] = 10, "Gen Z or global users"
    else:
        pts["who"], ev["who"] = 6, "metro mass market"

    installs = facts.get("installs") or 0
    age = _months_between(facts.get("released"), ref)
    traction_text = " ".join(f.get("fact", "") for f in facts.get("traction_facts") or []).lower()
    if (installs >= 1_000_000 and (age is None or age <= 20)) or re.search(r"(\d+(\.\d+)?\s?m\b|million)\s+(users|installs|downloads)|100k\+? paying", traction_text):
        pts["traction"], ev["traction"] = 20, f"{installs:,} installs" if installs else "1M+ users reported"
    elif re.search(r"(pre-launch|prelaunch|beta|waitlist|pilot)", traction_text):
        pts["traction"], ev["traction"] = 4, "pre-launch or beta"
    elif installs >= 50_000 or traction_text:
        pts["traction"], ev["traction"] = 12, f"{installs:,} installs" if installs else "live with early traction"
    else:
        pts["traction"], ev["traction"] = 8, "traction not public"

    one_line = (facts.get("one_line") or "").lower()
    pts["new_category"], ev["new_category"] = (10, "positions as a first in its category") if "first" in one_line else (5, "better version of an existing product")

    model_pts = {"app_platform": 10, "marketplace": 10, "fintech": 10, "service": 8, "d2c_brand": 0}
    type_pts = {"ops_service": 8, "owned_retail": 4, "brand": 0}
    kind = facts.get("kind") or "app_platform"
    mtype = (facts.get("tags") or {}).get("model_type")
    if mtype in type_pts:
        pts["model"], ev["model"] = type_pts[mtype], mtype.replace("_", " ")
    else:
        pts["model"], ev["model"] = model_pts.get(kind, 10), kind.replace("_", " ")

    ai = (facts.get("tags") or {}).get("ai_role", "none")
    pts["ai"], ev["ai"] = {"product": 5, "feature": 2}.get(ai, 0), f"AI: {ai}"

    criteria = [{"key": k, "points": rubric.clamp(k, pts[k]), "evidence": ev[k], "source_url": None}
                for k in rubric.load()["by_key"]]
    total = sum(c["points"] for c in criteria)
    return {"criteria": criteria, "total": total, "verdict": rubric.verdict(total)}
