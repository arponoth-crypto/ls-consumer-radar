"""India App Store: category charts (Apple's public JSON feeds) and keyword search
(iTunes Search API). No key needed.

Category charts, not the overall one: the overall top 100 is all giants, and the
paid chart is mostly old foreign tools. A two-person health startup can reach the
Health top 100 long before anyone writes about it."""
from __future__ import annotations

import logging
import time

log = logging.getLogger(__name__)

CHART = "https://itunes.apple.com/{country}/rss/topfreeapplications/limit={limit}/genre={genre}/json"
LOOKUP = "https://itunes.apple.com/lookup"
SEARCH = "https://itunes.apple.com/search"


def _label(e: dict, key: str) -> str | None:
    v = e.get(key)
    return v.get("label") if isinstance(v, dict) else None


def _fill(a: dict, r: dict) -> None:
    """Copy facts from a lookup or search result."""
    a["description"] = (r.get("description") or "")[:2000]
    a["category"] = r.get("primaryGenreName") or a.get("category")
    a["website"] = r.get("sellerUrl")
    a["developer"] = r.get("sellerName") or r.get("artistName") or a.get("developer")
    a["released"] = r.get("releaseDate") or a.get("released")
    if r.get("userRatingCount") is not None:
        a["rating_count"] = r["userRatingCount"]


def charts(http, cfg: dict, country: str) -> dict[str, dict]:
    apps: dict[str, dict] = {}
    failures = 0
    genres = cfg.get("genres", {})
    for genre, gid in genres.items():
        try:
            data = http.get_json(CHART.format(country=country, limit=cfg.get("limit", 100), genre=gid))
            entries = data.get("feed", {}).get("entry", []) or []
        except Exception as e:  # noqa: BLE001
            failures += 1
            log.warning("Apple %s chart failed: %s", genre, e)
            continue
        for rank, e in enumerate([entries] if isinstance(entries, dict) else entries, start=1):
            ident = ((e.get("id") or {}).get("attributes") or {}).get("im:id")
            if not ident:
                continue
            a = apps.setdefault(str(ident), {
                "source": "apple", "name": _label(e, "im:name") or "", "developer": _label(e, "im:artist"), "ios_id": str(ident),
                "url": f"https://apps.apple.com/{country}/app/id{ident}", "released": _label(e, "im:releaseDate"),
                "category": genre, "best_rank": rank, "charts": [], "terms": [],
            })
            a["best_rank"] = min(a["best_rank"], rank)
            a["charts"].append(f"{genre} #{rank}")
    if genres and failures == len(genres):
        raise RuntimeError("every App Store chart failed")
    ids = list(apps)
    for i in range(0, len(ids), 100):
        try:
            data = http.get_json(LOOKUP, params={"id": ",".join(ids[i:i + 100]), "country": country})
        except Exception as e:  # noqa: BLE001
            log.warning("iTunes lookup failed: %s", e)
            continue
        for r in data.get("results", []):
            a = apps.get(str(r.get("trackId")))
            if a:
                _fill(a, r)
    return apps


def search(http, cfg: dict, terms: list[str], country: str, apps: dict[str, dict], pause: float) -> None:
    """Add keyword-search results to `apps`. Apple allows about 20 calls a minute."""
    for term in terms:
        try:
            data = http.get_json(SEARCH, params={"term": term, "country": country, "entity": "software", "limit": cfg.get("search_limit", 30)})
        except Exception as e:  # noqa: BLE001
            log.warning("App Store search %r failed: %s", term, e)
            continue
        for r in data.get("results", []):
            ident = str(r.get("trackId") or "")
            if not ident:
                continue
            a = apps.setdefault(ident, {
                "source": "apple", "name": r.get("trackName") or "", "ios_id": ident, "charts": [], "terms": [],
                "url": f"https://apps.apple.com/{country}/app/id{ident}",
            })
            _fill(a, r)
            a["terms"].append(term)
        time.sleep(pause)


def collect(http, source_cfg: dict, country: str = "in", terms: list[str] | None = None, pause: float = 2.6) -> list[dict]:
    """One sighting per app: name, developer, ios_id, best category rank, rating count, release date."""
    apps = charts(http, source_cfg, country)
    if terms and source_cfg.get("search", True):
        search(http, source_cfg, terms, country, apps, pause)
    for a in apps.values():
        a["signals"] = []
        if a.get("best_rank"):
            a["signals"].append(("chart_rank", a["best_rank"], a["url"], {"charts": a["charts"]}))
        if a.get("rating_count") is not None:
            a["signals"].append(("rating_count_ios", a["rating_count"], a["url"], None))
    return [a for a in apps.values() if a["name"]]
