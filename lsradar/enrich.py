"""Step 5: Play details for eligible apps, then web search and reviews for the shortlist."""
from __future__ import annotations

import json
import logging
from datetime import date

from . import evidence, heuristics
from .collectors import play, tavily, youtube
from .db import add_signal
from .schemas import Enrichment

log = logging.getLogger(__name__)

SYSTEM = """You extract facts about one Indian startup from web search results, for an investor.
Use only what the results say and attach the URL each fact came from. Ignore results about a
different company with a similar name.
Founder types: repeat_exit (co-founded a company that was acquired or listed), scaled_operator
(senior role such as VP, director, head of, chief of staff or CXO at a large Indian consumer
company), investor (worked at a VC fund), domain_creator (domain expert, creator with an audience,
or mid-level role at a scaled consumer app), bigtech (Google, Apple, Microsoft, Amazon and similar),
first_time, unknown.
List funding rounds newest first with dates as YYYY-MM. Traction facts must carry a date or the
article date. Set is_brand if the company mainly sells its own physical products."""


def play_queue(conn, day: str) -> list[int]:
    """Which app pages to read today: every app once, then daily while it is a candidate and
    every two weeks otherwise."""
    rows = conn.execute("SELECT id, details_day, gate_reason, excluded_reason FROM companies WHERE play_id IS NOT NULL").fetchall()
    new, live, stale = [], [], []
    for r in rows:
        if r["excluded_reason"]:
            continue
        if not r["details_day"]:
            new.append(r["id"])
        elif not r["gate_reason"]:
            live.append(r["id"])
        elif (date.fromisoformat(day) - date.fromisoformat(r["details_day"])).days >= 14:
            stale.append(r["id"])
    return new + live + stale


def refresh_play(conn, settings, company_ids: list[int], day: str, app_fn=None, cap: int = 150) -> int:
    """Fetch Play app pages for these companies (installs, ratings, release date, address)."""
    country, lang = settings.config.get("country", "in"), settings.config.get("lang", "en")
    done = 0
    for cid in company_ids[:cap]:
        row = conn.execute("SELECT play_id FROM companies WHERE id=?", (cid,)).fetchone()
        if not row or not row["play_id"]:
            continue
        d = play.details(row["play_id"], country, lang, app_fn=app_fn)
        if not d:
            continue
        url = f"https://play.google.com/store/apps/details?id={row['play_id']}"
        for col in ("website", "developer_address", "released", "category"):
            if d.get(col):
                conn.execute(f"UPDATE companies SET {col}=COALESCE({col}, ?) WHERE id=?", (d[col], cid))
        conn.execute("UPDATE companies SET details_day=? WHERE id=?", (day, cid))
        if d.get("developer"):
            conn.execute("UPDATE companies SET developer=? WHERE id=?", (d["developer"], cid))
        if d.get("description"):
            conn.execute("UPDATE companies SET description=? WHERE id=?", (d["description"], cid))
        if d.get("installs"):
            add_signal(conn, cid, "play", "installs_play", d["installs"], day, url)
        if d.get("install_band"):
            add_signal(conn, cid, "play", "install_band", d["install_band"], day, url)
        if d.get("ratings") is not None:
            add_signal(conn, cid, "play", "rating_count_play", d["ratings"], day, url)
        if d.get("updated"):  # stored as a day number; each new value is a release
            add_signal(conn, cid, "play", "app_updated", date.fromisoformat(d["updated"]).toordinal(), day, url)
        done += 1
    return done


def refresh_youtube(conn, settings, http, company_ids: list[int], day: str) -> int:
    if not settings.youtube_key:
        return 0
    src = settings.source("youtube")
    done = 0
    for cid in company_ids[: src.get("max_searches_per_run", 60)]:
        row = conn.execute("SELECT name FROM companies WHERE id=?", (cid,)).fetchone()
        res = youtube.brand_views(http, settings.youtube_key, row["name"].split(":")[0].split(" - ")[0], src.get("window_days", 14))
        if res is None:
            continue
        add_signal(conn, cid, "youtube", "youtube_views", res["views"], day, res.get("top_url"),
                   {"videos": res["videos"], "top_title": res.get("top_title")})
        done += 1
    return done


def web_enrich(conn, settings, http, llm, company_ids: list[int], day: str) -> int:
    """Search the web for founders, rounds and community posts; cache for enrich_cache_days."""
    if not settings.tavily_key:
        return 0
    cfg = settings.config
    cache_days = cfg.get("enrich_cache_days", 14)
    max_new = cfg.get("tavily", {}).get("max_new_companies_per_day", 10)
    n_q = cfg.get("tavily", {}).get("searches_per_company", 3)
    done = 0
    for cid in company_ids:
        if done >= max_new:
            break
        prev = conn.execute("SELECT day FROM enrichment WHERE company_id=?", (cid,)).fetchone()
        if prev and (date.fromisoformat(day) - date.fromisoformat(prev["day"])).days < cache_days:
            continue
        row = conn.execute("SELECT name, website, triage_json FROM companies WHERE id=?", (cid,)).fetchone()
        name = row["name"].split(":")[0].split(" - ")[0].strip()
        results = []
        for q, domains in tavily.company_queries(name, n_q):
            results += tavily.search(http, settings.tavily_key, q, include_domains=domains)
        if not results:
            continue
        one_line = json.loads(row["triage_json"] or "{}").get("one_line")
        user = json.dumps({"company": name, "what_it_does": one_line, "website": row["website"], "search_results": results})
        facts = llm.call(cfg["models"]["cheap"], SYSTEM, user, Enrichment, max_tokens=1500) if llm.enabled else None
        data = facts.model_dump() if facts else heuristics.enrich(results)
        conn.execute(
            "INSERT INTO enrichment(company_id, facts_json, sources_json, day) VALUES (?,?,?,?) "
            "ON CONFLICT(company_id) DO UPDATE SET facts_json=excluded.facts_json, sources_json=excluded.sources_json, day=excluded.day",
            (cid, json.dumps(data), json.dumps([r["url"] for r in results]), day),
        )
        done += 1
    return done


def review_evidence(conn, company_ids: list[int], day: str) -> int:
    """Measure habit, outcomes, language and pace from the reviews just fetched."""
    done = 0
    for cid in company_ids:
        rows = conn.execute("SELECT score, content, at FROM reviews WHERE company_id=? ORDER BY at DESC LIMIT 100", (cid,)).fetchall()
        ev = evidence.measure([dict(r) for r in rows])
        if not ev:
            continue
        conn.execute("INSERT INTO review_evidence(company_id, day, evidence_json) VALUES (?,?,?) ON CONFLICT(company_id) "
                     "DO UPDATE SET day=excluded.day, evidence_json=excluded.evidence_json", (cid, day, json.dumps(ev)))
        if ev["reviews_per_day"]:
            add_signal(conn, cid, "play", "review_pace", ev["reviews_per_day"], day)
        done += 1
    return done


def fetch_reviews(conn, settings, company_ids: list[int], reviews_fn=None) -> int:
    country, lang = settings.config.get("country", "in"), settings.config.get("lang", "en")
    n = settings.source("play").get("reviews_per_app", 100)
    done = 0
    for cid in company_ids:
        row = conn.execute("SELECT play_id FROM companies WHERE id=?", (cid,)).fetchone()
        if not row or not row["play_id"]:
            continue
        for r in play.latest_reviews(row["play_id"], country, lang, n, reviews_fn=reviews_fn):
            conn.execute("INSERT OR IGNORE INTO reviews(company_id, review_id, score, content, at) VALUES (?,?,?,?,?)",
                         (cid, r["review_id"], r["score"], r["content"], r["at"]))
        done += 1
    return done
