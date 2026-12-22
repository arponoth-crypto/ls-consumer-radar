"""Rule-based triage and scoring. Used in demo mode, in tests, and as a fallback
when no Anthropic key is set. Cruder than Claude, but it follows the same rubric."""
from __future__ import annotations

import re
from datetime import date

from . import rubric

RULES = 3  # raise this when the rules below change, so every company is sorted again

TIER1 = ["accel", "elevation", "nexus", "peak xv", "sequoia", "matrix", "z47", "lightspeed", "blume",
         "kalaari", "stellaris", "chiratae", "general catalyst", "bessemer", "tiger", "prosus",
         "info edge", "3one4", "prime venture", "bain capital"]

_SEGMENT_WORDS = {
    "savings": ["saving", "deposit", "gullak", "piggy", "digital gold", "gold sip"], "credit": ["credit", "loan", "cibil", "emi"],
    "investing": ["invest", "stock", "trading", "mutual fund", "ipo", "demat"], "fintech": ["upi", "payment", "wallet", "fd", "money"],
    "wealth": ["wealth", "financial advis", "retirement"], "insurance": ["insur"],
    "learning": ["learn", "exam", "course", "class", "padh", "study", "tutor", "english", "neet", "jee", "ielts", "homework"],
    "kids": ["kids", "children", "toddler", "preschool"], "parenting": ["parenting", "pregnan", "baby", "new mom"],
    "jobs": ["job", "naukri", "rozgar", "hiring"], "health": ["health", "doctor", "medicine", "vet", "medical", "diabet", "sugar", "nutrition", "diet"],
    "wellness": ["wellness", "mental", "meditat", "therap", "emotional"], "fitness": ["fitness", "workout", "yoga", "gym", "calorie"],
    "home_services": ["home service", "house help", "cleaning", "repair", "tailor", "maid", "salon at home", "at your doorstep", "home manager"],
    "beauty": ["beauty", "salon", "makeup"], "fashion": ["fashion", "clothing", "outfit", "kurta", "wardrobe", "styl"],
    "quick_commerce": ["in \\d+ min", "\\d+[- ]min(ute)?s? (delivery|fashion|food|grocer)", "instant delivery"],
    "food": ["food", "meal", "restaurant", "tiffin", "cook"], "grocery": ["grocer", "kirana"],
    "content": ["stories", "series", "drama", "news"], "audio": ["audio", "podcast"], "video": ["video", "reels", "shorts"],
    "social": ["friends", "companion", "community", "someone to talk"], "dating": ["dating", "matrimon", "soulmate"],
    "pets": ["pet", "pets", "dog", "dogs"], "astrology": ["astro", "kundli", "horoscope", "vedic", "panchang"], "wedding": ["wedding", "shaadi"],
    "travel": ["travel", "trip", "pilgrim", "yatra"], "gaming": ["game", "games", "puzzle", "trivia"],
}
# Whole words for short terms ("pet" must not match "compete"), word starts for longer ones ("invest" matches "investing").
_SEGMENT_RE = {seg: re.compile("|".join(rf"\b{w}s?\b" if len(w) <= 4 and w.isalpha() else rf"\b{w}" for w in words), re.I)
               for seg, words in _SEGMENT_WORDS.items()}


def segments(name: str, description: str, k: int = 3) -> list[str]:
    """Spaces an app is in, strongest first. The name counts triple; the listing's small print doesn't count."""
    lead = re.sub(r"<[^>]+>", " ", description or "")[:350]
    pts = {seg: 3 * len(rx.findall(name)) + len(rx.findall(lead)) for seg, rx in _SEGMENT_RE.items()}
    return [seg for seg, p in sorted(pts.items(), key=lambda x: -x[1]) if p][:k]


def _months_between(d: str | None, ref: date) -> float | None:
    if not d:
        return None
    m = re.match(r"(\d{4})-(\d{2})(?:-(\d{2}))?", d)
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    return (ref.year - y) * 12 + (ref.month - mo)


_B2B = re.compile(
    r"(semiconductor|\bchips?\b|robotic|humanoid|\bsaas\b|enterprise|\bb2b\b|spacetech|space ?tech|satellite|defen[cs]e|drones?\b|"
    r"manufactur|industrial|supply chain|\bbatter(y|ies)\b|ev charg|climate|deep ?tech|developer tools|\bapis?\b|cyber ?security|"
    r"(for|to|with) (doctors|hospitals|banks|cooperative banks|clinics|lenders|businesses|brands|exporters|sales teams|merchants|nbfcs)|medical equipment|medtech|"
    r"\bnbfc\b|solar|rooftop|payment aggregat|infrastructure|\binfra\b|cooperative banks|doctor-users|clinic management|logistics|freight|agri ?tech|hr ?tech|\bcrm\b|\berp\b|"
    r"data cent(er|re)|sme lend|msme|voice ai agents? for|co-?working|real estate fund|biotech|pharma\b)", re.I)
_CONSUMER = re.compile(
    r"(consumer|\bapp\b|users|parents|students|patients|families|women|shoppers|marketplace|quick commerce|fashion|grocer|"
    r"home services|astrolog|dating|wellness|fitness|health ?tech|healthcare startup|ed ?tech|fintech|wealth ?tech|insur ?tech|travel ?tech|"
    r"pet ?care|baby|kids|learning|savings|personal finance|content|short video|micro ?drama|entertainment|gaming|social|"
    r"\bcompanion|\bcoach|tutor|food delivery|salon|beauty|diagnostic|mental health|nutrition)", re.I)
_BRAND = re.compile(r"(\bbrands?\b|\bd2c\b|\bfoods?\b|snack|beverage|skincare|jeweller|apparel|footwear|plant-based|pet (food|nutrition)|\bmaker\b|cosmetic)", re.I)
_WORK_APP = re.compile(r"\b(partner|driver|vendor|merchant|seller|rider|captain|pos|crm|erp|hrms|employee|for business|business app|"
                       r"distributor|retailer app|dealer|advisor app|agent app)\b", re.I)


def stage_from_round(funding: dict) -> str | None:
    """Stage from the newest reported round, or None if nothing useful was reported."""
    rnd, usd = (funding.get("funding_round") or "").lower(), funding.get("funding_usd") or 0
    if re.search(r"series [b-z]", rnd) and "pre-series b" not in rnd or usd >= 20_000_000:
        return "later"
    if "pre-seed" in rnd or "angel" in rnd:
        return "pre_seed"
    if "seed" in rnd:
        return "seed"
    if "series a" in rnd or "pre-series" in rnd or "bridge" in rnd:
        return "series_a"
    return "seed" if 0 < usd <= 3_000_000 else ("series_a" if usd else None)


def first_line(text: str, limit: int = 130) -> str:
    """The first real sentence of a store listing, cut at a word."""
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip(" -–|*•✨🚀")
    s = re.split(r"(?<=[a-z0-9)])[.!?](?=\s|$)", t)[0]
    if len(s) <= limit:
        return s
    return s[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"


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
    stage = "unknown"
    if installs >= 50_000_000:
        kind, stage = "incumbent", "later"
    news = item.get("funding_news")
    if news:
        stage = stage_from_round(item) or "unknown"
    consumer = not _WORK_APP.search(item.get("name") or "")
    if news and not (item.get("category") or "").strip():  # known only from the news: no listing, so judge by the words
        words = f"{news} {item.get('description') or ''}"
        consumer = False if _B2B.search(words) else (True if _CONSUMER.search(words) else None)
        if _BRAND.search(words):
            kind = "d2c_brand"
    segs = segments(item.get("name") or "", f"{item.get('funding_news') or ''} {item.get('description') or ''}")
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
    if re.search(r"(learn|seekho|sikho|master|course on|courses? in|about) (the )?(ai\b|artificial intelligence)|\bai (seekho|sikho|course|classes|tools|news|se kamai)|earn with ai", text):
        ai = "none"  # teaches about AI rather than being built on it
    model_type = {"fintech": "fintech", "service": "ops_service", "marketplace": "marketplace",
                  "d2c_brand": "brand"}.get(kind, "platform")
    return {
        "is_indian": is_indian, "is_consumer": consumer, "kind": kind, "stage_guess": stage,
        "one_line": first_line(item.get("description") or item.get("name") or ""),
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
    elif installs >= 50_000 or traction_text or (not installs and (facts.get("ios_ratings") or 0) >= 500):
        pts["traction"], ev["traction"] = 12, (f"{installs:,} installs" if installs else
                                               f"{facts['ios_ratings']:,} App Store ratings" if facts.get("ios_ratings") else "live with early traction")
    elif installs >= 5_000:
        pts["traction"], ev["traction"] = 8, f"early: {installs:,} installs"
    elif not installs and facts.get("ios_ratings") is not None:
        n = facts["ios_ratings"]
        pts["traction"], ev["traction"] = (8, f"early: {n:,} App Store ratings") if n >= 10 else (4, f"just starting: {n:,} App Store ratings")
    elif installs:  # known and tiny is different from unknown
        pts["traction"], ev["traction"] = 4, f"just starting: {installs:,} installs"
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
