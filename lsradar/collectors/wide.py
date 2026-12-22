"""Wide net: a few hundred everyday consumer searches on the App Store, a slice each day.

The core searches in config.yaml aim at Lightspeed's thesis and keep everything they return.
This one casts far wider, so it only keeps what could be a new Indian startup: an app released
in the last two years whose seller is an Indian private company. The seller name on the App
Store is the legal name, which is what makes it possible to look the company up in the register."""
from __future__ import annotations

import re
from datetime import date

from ..settings import ROOT
from . import apple

COMPANY = re.compile(r"\b(private limited|private ltd|pvt\.? ?ltd|pvt\.? limited|opc)\b", re.I)


def terms(path=None) -> list[str]:
    path = path or ROOT / "wide_terms.txt"
    if not path.exists():
        return []
    lines = (x.strip() for x in path.read_text(encoding="utf-8").splitlines())
    return list(dict.fromkeys(x for x in lines if x and not x.startswith("#")))


def todays(all_terms: list[str], day: str, per_day: int) -> list[str]:
    """The same day always gets the same slice, and every term comes round before any repeats."""
    if not all_terms or per_day <= 0:
        return []
    slices = -(-len(all_terms) // per_day)
    return all_terms[date.fromisoformat(day).toordinal() % slices::slices]


def is_new_company_app(app: dict, day: str, max_age_days: int) -> bool:
    released = (app.get("released") or "")[:10]
    if not released or not COMPANY.search(app.get("developer") or ""):
        return False
    return (date.fromisoformat(day) - date.fromisoformat(released)).days <= max_age_days


def collect(http, cfg: dict, day: str, country: str = "in", pause: float = 3.1) -> list[dict]:
    apps: dict[str, dict] = {}
    apple.search(http, {"search_limit": cfg.get("search_limit", 200)}, todays(terms(), day, cfg.get("terms_per_day", 130)),
                 country, apps, pause)
    keep = [a for a in apps.values() if a["name"] and is_new_company_app(a, day, cfg.get("max_age_days", 730))]
    for a in keep:
        a["signals"] = [("rating_count_ios", a["rating_count"], a["url"], None)] if a.get("rating_count") is not None else []
    return keep
