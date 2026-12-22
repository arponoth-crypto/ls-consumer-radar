"""Google Play: keyword search for discovery, app pages for installs and ratings,
and the newest reviews. Uses the google-play-scraper library at a slow pace.
There is no official API; if Play changes its pages this collector may break,
and the run carries on without it."""
from __future__ import annotations

import html
import logging
import re
import time
from datetime import datetime, timezone

log = logging.getLogger(__name__)


def parse_installs(s) -> int:
    """'1,000,000+' -> 1000000."""
    if isinstance(s, (int, float)):
        return int(s)
    digits = re.sub(r"[^\d]", "", s or "")
    return int(digits) if digits else 0


def clean(s: str | None) -> str:
    """Store listings carry HTML tags; keep the words."""
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", html.unescape(s or ""))).strip()


def _day(ts) -> str | None:
    """Unix seconds -> YYYY-MM-DD."""
    try:
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).date().isoformat() if ts else None
    except (TypeError, ValueError, OSError):
        return None


def discover(source_cfg: dict, country: str, lang: str, pause: float = 1.0, search_fn=None) -> list[dict]:
    if search_fn is None:
        from google_play_scraper import search as search_fn
    apps: dict[str, dict] = {}
    for term in source_cfg.get("search_terms", []):
        try:
            results = search_fn(term, n_hits=source_cfg.get("hits_per_term", 30), lang=lang, country=country)
        except Exception as e:  # noqa: BLE001
            log.warning("Play search %r failed: %s", term, e)
            continue
        for r in results or []:
            app_id = r.get("appId")
            if not app_id:
                continue
            a = apps.setdefault(app_id, {
                "source": "play", "name": r.get("title") or app_id, "developer": r.get("developer"),
                "play_id": app_id, "url": f"https://play.google.com/store/apps/details?id={app_id}",
                "description": clean(r.get("description"))[:2000], "category": r.get("genre"),
                "installs": parse_installs(r.get("installs")), "terms": [],
            })
            a["terms"].append(term)
        time.sleep(pause)
    for a in apps.values():
        a["signals"] = [("install_band", a["installs"], a["url"], None)] if a["installs"] else []
    return list(apps.values())


def details(app_id: str, country: str, lang: str, app_fn=None) -> dict | None:
    if app_fn is None:
        from google_play_scraper import app as app_fn
    try:
        d = app_fn(app_id, lang=lang, country=country)
    except Exception as e:  # noqa: BLE001
        log.warning("Play details for %s failed: %s", app_id, e)
        return None
    released = d.get("released")
    try:
        released = datetime.strptime(released, "%b %d, %Y").date().isoformat() if released else None
    except ValueError:
        pass
    return {
        "name": d.get("title"), "developer": d.get("developer"), "website": d.get("developerWebsite"),
        "developer_address": d.get("developerAddress"), "description": clean(d.get("description"))[:3000],
        "category": d.get("genre"), "released": released,
        "installs": d.get("realInstalls") or parse_installs(d.get("installs")),
        "install_band": d.get("minInstalls") or parse_installs(d.get("installs")),
        "ratings": d.get("ratings"), "score": d.get("score"),
        "updated": _day(d.get("updated")),
    }


def latest_reviews(app_id: str, country: str, lang: str, count: int = 100, reviews_fn=None) -> list[dict]:
    if reviews_fn is None:
        from google_play_scraper import Sort, reviews as reviews_fn

        kwargs = {"sort": Sort.NEWEST}
    else:
        kwargs = {}
    try:
        result, _ = reviews_fn(app_id, lang=lang, country=country, count=count, **kwargs)
    except Exception as e:  # noqa: BLE001
        log.warning("Play reviews for %s failed: %s", app_id, e)
        return []
    out = []
    for r in result:
        at = r.get("at")
        out.append({
            "review_id": r.get("reviewId"), "score": r.get("score"), "content": (r.get("content") or "")[:600],
            "at": at.isoformat() if hasattr(at, "isoformat") else at,
        })
    return out
