"""Plain checks a company must pass before it is scored: is it Indian, is it young,
and is it a startup rather than a hobby app, a bank or a book.

Written after the first live run, whose top 10 included a British driving-theory
app and Procreate. Each check returns a reason, and the board shows how many
companies each reason removed."""
from __future__ import annotations

import re
from datetime import date

STATES = (r"(andhra|arunachal|assam|bihar|chhattisgarh|\bgoa\b|gujarat|haryana|himachal|jharkhand|karnataka|kerala|madhya pradesh|"
          r"maharashtra|manipur|meghalaya|mizoram|nagaland|odisha|punjab|rajasthan|sikkim|tamil ?nadu|telangana|tripura|"
          r"uttar pradesh|uttarakhand|west bengal|new delhi|\bdelhi\b|bengaluru|bangalore|mumbai|hyderabad|chennai|pune|kolkata|"
          r"gurugram|gurgaon|noida|ahmedabad|jaipur|lucknow|indore|kochi|chandigarh)")
_INDIAN_FIRM = re.compile(r"(\bprivate limited\b|\bpvt\.?\s*(ltd|limited)\b|\bopc\b)", re.I)
_OTHER_PVT = re.compile(r"(\(private\)|\(pvt|smc|pakistan|lanka|bangladesh|nepal)", re.I)
_STRONG = re.compile(r"(₹|\binr\b|\brs\.? ?\d|aadhaar|\bupi\b|\brbi\b|\bsebi\b|\bamfi\b|\birdai\b|\+91|made in india|\bbharat\b|"
                     r"(across|in|for|of) india\b|india['’]s|indian (users|families|women|parents|students|kids|food|market))", re.I)
_NOT_OWN_SITE = re.compile(r"(github\.(io|com)|sites\.google|docs\.google|drive\.google|blogspot|wordpress\.com|wixsite|weebly|facebook\.com|"
                           r"instagram\.com|linktr\.ee|play\.google|youtube\.com|t\.me|notion\.(so|site)|privacypolic|termsfeed|"
                           r"netlify\.app|vercel\.app|web\.app|firebaseapp|carrd\.co|medium\.com|twitter\.com|x\.com/|flycricket|"
                           r"appspot|herokuapp|000webhost)", re.I)
_FIRM = re.compile(r"(\bpvt\b|private limited|\bltd\b|\bllp\b|\blimited\b|\binc\b|technolog|\blabs?\b|ventures|solutions|"
                   r"services|studios?|\bopc\b|innovations|health|fintech|edtech|retail|foods?\b|wellness)", re.I)
_UTILITY = re.compile(
    r"(calculator|\bcalc\b|stickers?\b|wallpaper|ringtone|keyboard|launcher|\bpdf\b|\bquiz\b|\bmcq|\bgk\b|grammar|offline|status saver|"
    r"\bvpn\b|video player|downloader|\bradio\b|dictionary|translator|\bbooks?\b|question (bank|paper)|previous year|\bpyq\b|syllabus|"
    r"chalisa|\baarti\b|\bbhajan|\bmantra\b|\bgita\b|panchang|calendar|\bbible\b|quran|\bnotes?\b|\bncert\b|\btabla\b|flashcards?|"
    r"\blyrics\b|\bshayari\b|\bquotes\b|\bjokes\b|photo editor|collage|\bcoloring\b|colouring|puzzle|\bvrat\b|\bkatha\b|\bstotra|"
    r"\brecipes?\b|\btips\b|\bguide\b|simulator|theory test)", re.I)
_INSTITUTION = re.compile(
    r"(\bbank\b|(life|general|health) insurance (co|limited|ltd|company)|insurance (company|limited)|\bministry\b|\bauthority\b|"
    r"\buniversity\b|\bgovernment\b|\bgovt\b|corporation|\bnic\b|\biit\b|iitkanpur|\bfoundation\b|\btrust\b|\bmunicipal|\bpolice\b|"
    r"national health|department of)", re.I)


_JEWELLER = re.compile(r"(jewell?er|jewell?ery|jewels?\b|showroom)", re.I)
MIN_INSTALLS, MIN_IOS_RATINGS, GRACE_MONTHS = 5_000, 10, 6


def origin(name: str, developer: str | None, website: str | None, address: str | None, text: str | None) -> tuple[bool | None, str]:
    """(True/False/None, why). None means we found no proof either way."""
    addr = " ".join((address or "").split())
    if addr:
        tail = addr.lower().rstrip(" .,")
        if tail.endswith("india") or re.search(r"\bindia\b", tail[-40:]):
            return True, "developer address in India"
        if re.search(STATES, tail) and not re.search(r"(pakistan|bangladesh)", tail):
            return True, "developer address in India"
        return False, "developer address outside India"
    dev = developer or ""
    if _OTHER_PVT.search(dev):
        return None, "company type used outside India"
    if _INDIAN_FIRM.search(dev):
        return True, "registered as an Indian private company"
    if re.search(r"\.in(/|$)", (website or "").split("?")[0].rstrip("/") + "/"):
        return True, "Indian web address"
    if _STRONG.search(f"{name} {text or ''}"):
        return True, "listing is about India"
    return None, "no proof it is Indian"


def age_months(released: str | None, day: str) -> float | None:
    m = re.match(r"(\d{4})-(\d{2})", released or "")
    if not m:
        return None
    d = date.fromisoformat(day)
    return (d.year - int(m.group(1))) * 12 + d.month - int(m.group(2))


def own_site(website: str | None) -> bool:
    return bool(website) and not _NOT_OWN_SITE.search(website)


def not_a_startup(name: str, developer: str | None, website: str | None, category: str | None, text: str | None = None) -> str | None:
    """A reason to skip this app, or None."""
    if (category or "").lower().startswith("game") or (category or "").lower() in ("games", "action", "arcade", "casual", "puzzle"):
        return "game"
    if _INSTITUTION.search(developer or "") or re.search(r"\bbank\b", name, re.I):
        return "bank, insurer, government or institution"
    if re.search(r"(girlfriend|boyfriend|\bsexy?\b|\bhot chat|strip chat|18\+)", name, re.I):
        return "adult app"
    if _UTILITY.search(name):
        return "book, tool or single-purpose app"
    if re.search(r"(gold|savings?|scheme)", name, re.I) and _JEWELLER.search(f"{name} {developer or ''} {text or ''}"):
        return "a jeweller's own savings scheme"
    if not own_site(website) and not _FIRM.search(developer or ""):
        return "looks like a hobby app (no company site or firm name)"
    return None


def check(row, day: str, max_age_months: int, funded_early: bool = False, installs: float | None = None,
          ios_ratings: float | None = None) -> tuple[bool, str]:
    """row: a companies row. funded_early: a pre-seed to Series A round is on record."""
    ok, why = origin(row["name"], row["developer"], row["website"], row["developer_address"], row["description"])
    store = bool(row["play_id"] or row["ios_id"])
    if ok is False:
        return False, "not an Indian company"
    if not store:  # found in the news or added by hand; there is no app listing to inspect
        return True, ""
    if row["play_id"] and not row["details_day"] and not row["released"]:
        return False, "app page not read yet"
    if ok is None:
        return False, "no proof it is Indian"
    bad = not_a_startup(row["name"], row["developer"], row["website"], row["category"], row["description"])
    if bad:
        return False, bad
    age = age_months(row["released"], day)
    if age is not None and age > max_age_months and not funded_early:
        return False, f"app older than {max_age_months // 12} years"
    if age is not None and age >= GRACE_MONTHS and not funded_early and (installs is not None or ios_ratings is not None):
        if (installs or 0) < MIN_INSTALLS and (ios_ratings or 0) < MIN_IOS_RATINGS:
            return False, "little use after 6 months"
    return True, ""
