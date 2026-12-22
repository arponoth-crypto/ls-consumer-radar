"""Exit watch: press headlines about senior people leaving big Indian consumer
companies to start something. Uses Google News search feeds (free, no key).
Only the headline, link, publisher and date are kept."""
from __future__ import annotations

import html
import logging
import re
from datetime import datetime, timezone
from urllib.parse import quote_plus

log = logging.getLogger(__name__)

_VERBS = (r"(quits?|steps? down|step(ping)? down|resign(s|ed)?|leaves?|leaving|exits?|moves? on|moving on|departs?|to leave|"
          r"calls it quits|parts? ways)")
_LEFT = re.compile(rf"\b{_VERBS}\b", re.I)
_START = re.compile(r"(own (venture|company|startup|start-up|firm|thing)|new (venture|startup|start-up|company)|start(ing)?[ -]?up\b|"
                    r"entrepreneur|to (start|launch|build|found)|stealth|turns? founder|\bventure\b)", re.I)
_SENIOR = re.compile(r"\b(ceo|coo|cto|cpo|cmo|cbo|cxo|cfo|chief|vp|svp|president|head|director|co-?founder|founding|"
                     r"general manager|top (exec|deck)|senior (exec|leader))", re.I)
_NOT = re.compile(r"(venture (capital|partner|debt)|joint venture|fund(ing)? round|\braises\b|\bipo filing\b|\bjoins?\b|\bto join\b|"
                  r"independent director|board (seat|member)|talent tracker|\bdigest\b|\bshares?\b|\bstock\b|city exits|editor.s picks|top (stories|news)|round-?up|weekly)", re.I)


def classify(title: str, companies: list[str]) -> tuple[str, bool] | None:
    """(company, says_starting_up) for a headline about someone senior leaving, else None.

    Half of the best leads don't say why the person left: "Unacademy COO Vivek Sinha
    resigns" came two months before Lightspeed backed his company. So a senior exit
    with no stated next step is kept too, and marked as such."""
    if not _LEFT.search(title) or _NOT.search(title):
        return None
    for c in companies:
        if not re.search(rf"(?<![A-Za-z]){re.escape(c)}(?![A-Za-z])", title, 0 if c.isupper() else re.I):
            continue
        if re.search(rf"{re.escape(c)}\s+(to\s+)?{_VERBS}\b", title, re.I):
            return None  # the company itself is leaving something ("Zepto exits cafe business")
        if _START.search(title):
            return c, True
        if _SENIOR.search(title):
            return c, False
        return None
    return None


_ROLES = [("ceo", r"\b(ceo|chief executive|new boss|managing director|(india|group|global) chief|chief [A-Z][a-z]+ [A-Z])"), ("cto", r"\b(cto|technology officer|tech chief)\b"),
          ("cfo", r"\b(cfo|finance (chief|officer))\b"), ("coo", r"\b(coo|operating officer)\b"), ("cmo", r"\b(cmo|marketing)\b"),
          ("cpo", r"\b(cpo|product (head|officer|chief))\b"), ("ai", r"\bai (head|chief)\b"), ("cbo", r"\b(cbo|business officer)\b"),
          ("cofounder", r"\bco-?founder\b")]
_NAME = re.compile(r"\b([A-Z][a-z]+ [A-Z][a-z]+)\b")


def group(found: list[dict]) -> list[dict]:
    """One entry per departure. Forty papers covering one resignation is one signal, not forty.
    Headlines are joined when they name the same company and the same job."""
    groups: dict[tuple, list[dict]] = {}
    for f in found:
        role = next((r for r, rx in _ROLES if re.search(rx, f["title"], re.I)), None)
        if role is None:
            names = [n for n in _NAME.findall(f["title"]) if n.split()[0].lower() not in f["company"].lower().split()]
            role = names[0] if names else f["title"]
        groups.setdefault((f["company"], role), []).append(f)
    for key in [k for k in groups if k[1] not in dict(_ROLES)]:  # "Kalyan Krishnamurthy exits Flipkart" has no job title
        home = next((k for k in groups if k[0] == key[0] and k != key and k[1] in dict(_ROLES)
                     and any(key[1] in x["title"] for x in groups[k])), None)
        if home:
            groups[home] += groups.pop(key)
    out = []
    for items in groups.values():
        items.sort(key=lambda x: (not x["starting_up"], not _NAME.search(x["title"]), len(x["title"])))
        best = dict(items[0], outlets=len(items), day=min((i["day"] for i in items if i.get("day")), default=None))
        best["starting_up"] = any(i["starting_up"] for i in items)
        out.append(best)
    return sorted(out, key=lambda x: (not x["starting_up"], -(date_key(x.get("day")))))


def date_key(day: str | None) -> int:
    return int((day or "0").replace("-", "") or 0)


def collect(http, cfg: dict) -> list[dict]:
    import feedparser

    companies = cfg.get("companies", [])
    size = cfg.get("companies_per_query", 8)
    seen, out, failures = set(), [], 0
    batches = [companies[i:i + size] for i in range(0, len(companies), size)]
    for batch in batches:
        names = " OR ".join(f'"{c}"' if " " in c else c for c in batch)
        q = f'({names}) (quits OR "steps down" OR resigns OR "moves on" OR exits) when:{cfg.get("window_days", 30)}d'
        url = f"https://news.google.com/rss/search?q={quote_plus(q)}&hl=en-IN&gl=IN&ceid=IN:en"
        try:
            feed = feedparser.parse(http.get_text(url))
        except Exception as e:  # noqa: BLE001
            failures += 1
            log.warning("exit search failed: %s", e)
            continue
        for e in feed.entries:
            raw = html.unescape(e.get("title", "")).strip()
            title, _, publisher = raw.rpartition(" - ")
            title, publisher = (title, publisher) if title else (raw, "")
            hit = classify(title, companies)
            key = re.sub(r"\W+", " ", title.lower()).strip()
            if not hit or key in seen:
                continue
            seen.add(key)
            day = None
            if e.get("published_parsed"):
                day = datetime(*e.published_parsed[:6], tzinfo=timezone.utc).date().isoformat()
            out.append({"title": title, "company": hit[0], "starting_up": hit[1], "publisher": publisher, "day": day, "url": e.get("link", "")})
    if batches and failures == len(batches):
        raise RuntimeError("every exit search failed")
    return group(out)
