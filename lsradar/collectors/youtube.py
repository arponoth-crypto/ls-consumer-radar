"""YouTube Data API v3: views on recent videos that name a brand.
search.list has its own bucket of 100 calls a day; videos.list costs 1 unit."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from ..normalize import norm_name

log = logging.getLogger(__name__)

SEARCH = "https://www.googleapis.com/youtube/v3/search"
VIDEOS = "https://www.googleapis.com/youtube/v3/videos"


def brand_views(http, key: str, brand: str, window_days: int = 14) -> dict | None:
    """Sum views on videos from the last `window_days` whose title contains the brand name."""
    after = (datetime.now(timezone.utc) - timedelta(days=window_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        found = http.get_json(SEARCH, params={
            "key": key, "part": "snippet", "type": "video", "q": f'"{brand}" app',
            "publishedAfter": after, "regionCode": "IN", "maxResults": 25, "order": "viewCount",
        })
    except Exception as e:  # noqa: BLE001
        log.warning("YouTube search for %r failed: %s", brand, e)
        return None
    want = norm_name(brand)
    ids = []
    for it in found.get("items", []):
        title = it.get("snippet", {}).get("title") or ""
        if want and (want in norm_name(title) or want in title.lower()):
            ids.append(it["id"]["videoId"])
    if not ids:
        return {"views": 0, "videos": 0, "top_url": None}
    try:
        stats = http.get_json(VIDEOS, params={"key": key, "part": "statistics,snippet", "id": ",".join(ids[:50])})
    except Exception as e:  # noqa: BLE001
        log.warning("YouTube video stats failed: %s", e)
        return None
    items = stats.get("items", [])
    views = [int(v["statistics"].get("viewCount", 0)) for v in items]
    top = max(items, key=lambda v: int(v["statistics"].get("viewCount", 0)), default=None)
    return {
        "views": sum(views), "videos": len(items),
        "top_url": f"https://www.youtube.com/watch?v={top['id']}" if top else None,
        "top_title": top["snippet"]["title"] if top else None,
    }
