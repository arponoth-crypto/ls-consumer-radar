"""India App Store charts (Apple's public JSON feed) plus app details from the
iTunes Lookup API. No key needed."""
from __future__ import annotations

import logging

log = logging.getLogger(__name__)

FEED = "https://rss.marketingtools.apple.com/api/v2/{country}/apps/{chart}/{limit}/apps.json"
LOOKUP = "https://itunes.apple.com/lookup"


def collect(http, source_cfg: dict, country: str = "in") -> list[dict]:
    """Return one sighting per app: name, developer, ios_id, best chart rank, rating count."""
    apps: dict[str, dict] = {}
    for chart in source_cfg.get("charts", ["top-free"]):
        url = FEED.format(country=country, chart=chart, limit=source_cfg.get("limit", 100))
        try:
            data = http.get_json(url)
        except Exception as e:  # noqa: BLE001
            log.warning("Apple %s chart failed: %s", chart, e)
            continue
        for rank, r in enumerate(data.get("feed", {}).get("results", []), start=1):
            a = apps.setdefault(str(r["id"]), {
                "source": "apple", "name": r.get("name", ""), "developer": r.get("artistName"),
                "ios_id": str(r["id"]), "url": r.get("url"), "released": r.get("releaseDate"),
                "best_rank": rank, "charts": [],
            })
            a["best_rank"] = min(a["best_rank"], rank)
            a["charts"].append(f"{chart} #{rank}")
    ids = list(apps)
    for i in range(0, len(ids), 100):
        chunk = ids[i:i + 100]
        try:
            data = http.get_json(LOOKUP, params={"id": ",".join(chunk), "country": country})
        except Exception as e:  # noqa: BLE001
            log.warning("iTunes lookup failed: %s", e)
            continue
        for r in data.get("results", []):
            a = apps.get(str(r.get("trackId")))
            if not a:
                continue
            a["description"] = (r.get("description") or "")[:2000]
            a["category"] = r.get("primaryGenreName")
            a["website"] = r.get("sellerUrl")
            if r.get("userRatingCount") is not None:
                a["rating_count"] = r["userRatingCount"]
    for a in apps.values():
        a["signals"] = [("chart_rank", a["best_rank"], a["url"], {"charts": a["charts"]})]
        if a.get("rating_count") is not None:
            a["signals"].append(("rating_count_ios", a["rating_count"], a["url"], None))
    return list(apps.values())
