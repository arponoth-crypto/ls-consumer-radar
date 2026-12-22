"""Tavily web search, used to enrich the shortlist (founders, rounds, community posts).
Free plan: 1,000 credits a month; a basic search costs 1 credit."""
from __future__ import annotations

import logging

log = logging.getLogger(__name__)

URL = "https://api.tavily.com/search"

NEWS_DOMAINS = ["inc42.com", "entrackr.com", "yourstory.com", "economictimes.indiatimes.com",
                "techcrunch.com", "entrepreneur.com", "moneycontrol.com", "livemint.com", "vccircle.com"]


def search(http, key: str, query: str, max_results: int = 5, include_domains: list[str] | None = None) -> list[dict]:
    body = {"query": query, "max_results": max_results, "search_depth": "basic"}
    if include_domains:
        body["include_domains"] = include_domains
    try:
        data = http.post_json(URL, json=body, headers={"Authorization": f"Bearer {key}"})
    except Exception as e:  # noqa: BLE001
        log.warning("Tavily search %r failed: %s", query, e)
        return []
    return [{"title": r.get("title"), "url": r.get("url"), "content": (r.get("content") or "")[:700]}
            for r in data.get("results", [])]


def company_queries(name: str, n: int = 3) -> list[tuple[str, list[str] | None]]:
    qs = [
        (f'"{name}" founder co-founder startup India', None),
        (f'"{name}" raises funding round investors', NEWS_DOMAINS),
        (f'"{name}" app review', ["reddit.com"]),
    ]
    return qs[:n]
