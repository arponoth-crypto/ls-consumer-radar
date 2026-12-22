"""Indian funding news: Inc42 and Entrackr feeds, plus Google News searches for
small first rounds and for deals by small first-cheque funds. Free, no key."""
from __future__ import annotations

import html
import logging
import re
from datetime import datetime, timezone
from urllib.parse import quote_plus

log = logging.getLogger(__name__)

# Google News also returns foreign startups, so only publishers that cover India count.
INDIAN_PRESS = re.compile(
    r"(inc42|entrackr|yourstory|vccircle|economic ?times|^et |ettech|et ?retail|et ?health|moneycontrol|mint\b|livemint|business ?line|business standard|"
    r"business today|financial express|indian ?startup|startup ?talky|startup story|viestories|techcircle|bw |businessworld|"
    r"medianama|storyboard18|outlook|fortune india|forbes india|the hindu|times of india|indian retailer|entrepreneur india|"
    r"express ?healthcare|cxotoday|the ?tech ?panda|startup ?news|the ?kredible|bisinfotech|ani news|theprint|ndtv|dealstreetasia|"
    r"sugermint|ibs intelligence|apn news|devdiscourse|startup ?pedia|^the arc$|the ?captable|hindustan times|deccan)", re.I)


def _clean(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _published(e) -> str | None:
    if e.get("published_parsed"):
        return datetime(*e.published_parsed[:6], tzinfo=timezone.utc).date().isoformat()
    return None


def _queries(cfg: dict) -> list[str]:
    days = cfg.get("news_window_days", 60)
    out = [f"{q} when:{days}d" for q in cfg.get("news_searches", [])]
    funds, size = cfg.get("feeder_funds", []), 5
    for i in range(0, len(funds) if cfg.get("news_searches") else 0, size):
        names = " OR ".join(f'"{f}"' for f in funds[i:i + size])
        out.append(f"({names}) raises when:{days}d")
    return out


def collect(http, source_cfg: dict) -> list[dict]:
    import feedparser

    keywords = [k.lower() for k in source_cfg.get("keywords", [])]
    items, seen = [], set()

    def add(title: str, url: str, published: str | None, summary: str, feed: str) -> None:
        key = re.sub(r"\W+", " ", title.lower()).strip()
        if key and key not in seen and any(k in title.lower() for k in keywords):
            seen.add(key)
            items.append({"title": title, "url": url.strip(), "published": published, "summary": summary, "feed": feed})

    for url in source_cfg.get("feeds", []):
        try:
            text = http.get_text(url)
        except Exception as e:  # noqa: BLE001
            log.warning("feed %s failed: %s", url, e)
            continue
        for e in feedparser.parse(text).entries:
            add(_clean(e.get("title", "")), e.get("link") or "", _published(e), _clean(e.get("summary", ""))[:800], url)
    for q in _queries(source_cfg):
        url = f"https://news.google.com/rss/search?q={quote_plus(q)}&hl=en-IN&gl=IN&ceid=IN:en"
        try:
            text = http.get_text(url)
        except Exception as e:  # noqa: BLE001
            log.warning("news search failed: %s", e)
            continue
        for e in feedparser.parse(text).entries:
            title, _, publisher = _clean(e.get("title", "")).rpartition(" - ")
            if title and INDIAN_PRESS.search(publisher):
                add(title, e.get("link") or "", _published(e), "", publisher)
    return items
