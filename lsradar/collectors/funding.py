"""Indian funding news from Inc42 and Entrackr RSS feeds."""
from __future__ import annotations

import html
import logging
import re
from datetime import datetime, timezone

log = logging.getLogger(__name__)


def _clean(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def collect(http, source_cfg: dict) -> list[dict]:
    import feedparser

    keywords = [k.lower() for k in source_cfg.get("keywords", [])]
    items = []
    for url in source_cfg.get("feeds", []):
        try:
            text = http.get_text(url)
        except Exception as e:  # noqa: BLE001
            log.warning("feed %s failed: %s", url, e)
            continue
        feed = feedparser.parse(text)
        for e in feed.entries:
            title = _clean(e.get("title", ""))
            if not any(k in title.lower() for k in keywords):
                continue
            published = None
            if e.get("published_parsed"):
                published = datetime(*e.published_parsed[:6], tzinfo=timezone.utc).date().isoformat()
            items.append({
                "title": title, "url": (e.get("link") or "").strip(), "published": published,
                "summary": _clean(e.get("summary", ""))[:800], "feed": url,
            })
    return items
