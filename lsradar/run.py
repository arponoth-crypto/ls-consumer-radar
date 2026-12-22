"""Daily run: collect -> resolve -> triage -> momentum -> enrich -> score -> board.

    python -m lsradar.run            # live run (needs keys in .env or the environment)
    python -m lsradar.run --demo     # fictional sample data, no keys or network
    python -m lsradar.run --no-llm   # live data, rule-based scoring instead of Claude
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import claude_reviews, db, enrich, heuristics, momentum as mom, news, people, reviews, score, site, thesis, triage
from .collectors import apple, exits, filings, funding, launches, play, wide
from .llm import LLM
from .net import Http
from .normalize import upsert_company
from .settings import ROOT, load

log = logging.getLogger("lsradar")


def ist_now() -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M")


def ingest(conn, day: str, sightings: list[dict], source: str) -> int:
    for s in sightings:
        cid = upsert_company(conn, day, s["name"], s.get("developer"), s.get("play_id"), s.get("ios_id"), source=source,
                             website=s.get("website"), description=s.get("description"), category=s.get("category"),
                             released=(s.get("released") or "")[:10] or None)
        for kind, value, url, extra in s.get("signals", []):
            db.add_signal(conn, cid, source, kind, value, day, url, extra)
        for term in s.get("terms", []):
            conn.execute("INSERT OR IGNORE INTO app_terms(company_id, term, first_day) VALUES (?,?,?)", (cid, term, day))
    return len(sightings)


def shortlist_for(conn, day: str, rows: dict, elig: list[int], final: dict, weights: dict, size: int, slots: int) -> list[int]:
    """Who gets reviews read and a full score today. Every candidate gets a quick rule score first, so a
    company is picked for fitting the pattern and the thesis as well as for moving fast."""
    ref = date.fromisoformat(day)
    quick = {}
    for cid in elig:
        facts = score.build_facts(conn, rows[cid], day)
        parts = {"pattern": heuristics.score(facts, ref)["total"], "momentum": final[cid][0],
                 "thesis": thesis.score(facts["tags"], rows[cid]["description"], None)["total"]}
        quick[cid] = sum(weights.get(k, 0) * v for k, v in parts.items())
    # Apps nobody uses yet are listed separately ("just launched"), so they don't take a place here.
    order = sorted((c for c in elig if triage.alive(conn, rows[c])), key=lambda c: (-quick[c], rows[c]["name"]))
    picked = order[: max(size - slots, 0)]
    # Keep a few places for newly funded companies, which have little app data yet.
    funded = [c for c in order if "recent_funding" in final[c][1] and c not in picked][:slots]
    picked += funded
    return picked + [c for c in order if c not in picked][: size - len(picked)]


def step(status: dict, name: str, fn, *args, **kw):
    """Run one step; record ok/failed; never let one source stop the run."""
    try:
        result = fn(*args, **kw)
        status[name] = {"state": "ok", "text": f"{result}" if not isinstance(result, dict) else result.get("text", "ok")}
        return result
    except Exception as e:  # noqa: BLE001
        log.exception("%s failed", name)
        status[name] = {"state": "failed", "text": f"failed ({type(e).__name__})"}
        return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Run the Lightspeed consumer radar")
    p.add_argument("--demo", action="store_true", help="fictional sample data; no keys or network needed")
    p.add_argument("--no-llm", action="store_true", help="rule-based scoring instead of Claude")
    p.add_argument("--date", help="run as if today were YYYY-MM-DD")
    p.add_argument("--out", help="write data/ and docs/ here instead of the repo")
    args = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    out_dir = Path(args.out) if args.out else (ROOT / "demo_out" if args.demo else None)
    settings = load(out_dir=out_dir)
    day = args.date or db.today()
    started = ist_now()
    fx = None
    if args.demo:
        from . import demo

        fx = demo.install(settings, day)
        http = fx.http
    else:
        http = Http()
    if args.demo or args.no_llm:
        settings.anthropic_key = None
    llm = LLM(settings)
    cfg = settings.config
    country, lang = cfg.get("country", "in"), cfg.get("lang", "en")
    conn = db.connect(settings.db_path)
    status: dict[str, dict] = {}
    log.info("run for %s (demo=%s, claude=%s)", day, args.demo, llm.enabled)

    # 1-2. Collect and resolve
    if settings.source("apple").get("enabled"):
        step(status, "App Store", lambda: f"{ingest(conn, day, apple.collect(http, settings.source('apple'), country, settings.source('play').get('search_terms'), pause=0 if fx else 2.6), 'apple')} apps")
    if settings.source("wide").get("enabled") and not fx:
        step(status, "Wide net", lambda: f"{ingest(conn, day, wide.collect(http, settings.source('wide'), day, country), 'apple')} new-company apps")
    if settings.source("play").get("enabled"):
        step(status, "Google Play", lambda: f"{ingest(conn, day, play.discover(settings.source('play'), country, lang, pause=0 if fx else 1.0, search_fn=fx.search if fx else None), 'play')} apps")

    def do_funding():
        items = funding.collect(http, settings.source("funding"))
        events = news.extract(items, settings, llm)
        for item, ev in events:
            cid = upsert_company(conn, day, ev["company"], source="news", description=ev.get("what_it_does"))
            conn.execute("INSERT INTO funding_rounds(company_id, round, amount_usd, day, investors, url, headline) VALUES (?,?,?,?,?,?,?) "
                         "ON CONFLICT(url) DO UPDATE SET round=excluded.round, amount_usd=excluded.amount_usd, investors=excluded.investors",
                         (cid, ev.get("round"), ev.get("amount_usd"), item.get("published") or day,
                          json.dumps(ev.get("investors") or []), item["url"], item["title"]))
        return f"{len(events)} rounds from {len(items)} headlines"

    if settings.source("funding").get("enabled"):
        step(status, "Funding news", do_funding)

    def do_exits():
        found = exits.collect(http, settings.source("exits"))
        if found:  # each run re-reads the whole window, so replace it: groupings get better as more papers report
            conn.execute("DELETE FROM exits WHERE COALESCE(day, found)>=?", (db.days_before(day, settings.source("exits").get("window_days", 30)),))
        for e in found:
            conn.execute("INSERT INTO exits(title, company, publisher, day, url, starting_up, outlets, found) VALUES (?,?,?,?,?,?,?,?) "
                         "ON CONFLICT(title) DO UPDATE SET starting_up=excluded.starting_up, outlets=MAX(outlets, excluded.outlets)",
                         (e["title"], e["company"], e["publisher"], e["day"], e["url"], int(e["starting_up"]), e["outlets"], day))
        return f"{len(found)} departures from {sum(e['outlets'] for e in found)} headlines"

    if settings.source("exits").get("enabled"):
        step(status, "Exit watch", do_exits)

    def do_filings():
        put = "INSERT OR IGNORE INTO filings(id, company, person, role, kind, day, reason, url, found) VALUES (?,?,?,?,?,?,?,?,?)"
        cols = ("id", "company", "person", "role", "kind", "day", "reason", "url")
        conn.executemany(put, [(*(f[c] for c in cols), day) for f in people._read("filings_seed.csv")])  # read by hand on 22 Dec 2026
        if not settings.source("filings").get("fetch"):
            return f"{conn.execute('SELECT COUNT(*) FROM filings').fetchone()[0]} exits, read by hand"
        known = {r["id"].split(":")[0] for r in conn.execute("SELECT id FROM filings")}
        found = filings.collect(http, settings.source("filings"), day, known)
        conn.executemany(put, [(*(f[c] for c in cols), day) for f in found])
        return f"{len(found)} new from {len(settings.source('filings').get('companies', {}))} listed companies"

    if settings.source("filings").get("enabled") and not fx:
        step(status, "Exchange filings", do_filings)
    if settings.source("launches").get("enabled") and not fx:
        step(status, "Launches", lambda: f"{launches.ingest(conn, settings, day)} on file")
    conn.commit()
    if fx:
        fx.seed_history(conn, day)

    # 3. Triage, then Play details for eligible apps, then re-triage anything whose facts changed
    step(status, "Triage", lambda: f"{triage.run(conn, settings, llm, day)} new or changed")
    if settings.source("play").get("enabled"):
        step(status, "Play details", lambda: f"{enrich.refresh_play(conn, settings, enrich.play_queue(conn, day), day, app_fn=fx.app if fx else None, cap=cfg.get("play_details_cap", 1200))} apps")
        triage.run(conn, settings, llm, day)
    conn.commit()

    # 4. Momentum, YouTube for the leaders, momentum again, shortlist
    weights = cfg.get("momentum_weights", {})
    rows = {r["id"]: r for r in conn.execute("SELECT * FROM companies").fetchall()}
    elig = [cid for cid, r in rows.items() if triage.eligible(r, settings)[0]]
    pre = {cid: mom.score(conn, cid, day, weights, rows[cid]["released"]) for cid in elig}
    ranked = sorted(elig, key=lambda c: -pre[c][0])
    if settings.source("youtube").get("enabled") and settings.youtube_key:
        step(status, "YouTube", lambda: f"{enrich.refresh_youtube(conn, settings, http, ranked, day)} brands")
    else:
        status["YouTube"] = {"state": "skipped", "text": "no key"}
    final = {cid: mom.score(conn, cid, day, weights, rows[cid]["released"]) for cid in elig}
    shortlist = shortlist_for(conn, day, rows, elig, final, cfg.get("priority_weights", {"pattern": 1}),
                              cfg.get("shortlist_size", 60), cfg.get("funding_slots", 5))
    for cid in elig:
        if final[cid][1]:
            db.add_signal(conn, cid, "radar", "momentum", final[cid][0], day)
    conn.commit()

    # 5-7. Enrich, reviews, score
    if settings.tavily_key:
        step(status, "Web search", lambda: f"{enrich.web_enrich(conn, settings, http, llm, shortlist, day)} companies")
    else:
        status["Web search"] = {"state": "skipped", "text": "no key"}
    if settings.source("play").get("enabled"):
        step(status, "Reviews", lambda: f"{enrich.fetch_reviews(conn, settings, shortlist, reviews_fn=fx.reviews if fx else None)} apps")
        reviews.run(conn, settings, llm, shortlist, day)
        enrich.review_evidence(conn, shortlist, day)
        conn.execute("DELETE FROM reviews")  # keep the measurements, not other people's words
    conn.commit()
    n_rev = claude_reviews.apply(conn, settings, day)
    if n_rev:
        status["Claude reviews"] = {"state": "ok", "text": f"{n_rev} added"}
    srows = [rows[c] for c in shortlist if not claude_reviews.recent_review(conn, c, day)]
    step(status, "Scoring", lambda: f"{score.score_many(conn, settings, llm, srows, day, final)} scored" + ("" if llm.enabled else " (rules)"))
    conn.commit()

    # 8-9. Board
    finished = ist_now()
    usage = llm.usage_report()
    conn.execute("INSERT INTO runs(day, started_at, finished_at, sources_json, usage_json, demo) VALUES (?,?,?,?,?,?) "
                 "ON CONFLICT(day) DO UPDATE SET started_at=excluded.started_at, finished_at=excluded.finished_at, "
                 "sources_json=excluded.sources_json, usage_json=excluded.usage_json, demo=excluded.demo",
                 (day, started, finished, json.dumps(status), json.dumps(usage), 1 if args.demo else 0))
    conn.commit()
    index = site.build(conn, settings, day, status, final, demo=args.demo, finished=finished[11:])
    conn.execute("VACUUM")
    conn.close()
    print(json.dumps({"day": day, "board": str(index), "sources": status, "cost_usd_estimate": usage["cost_usd_estimate"]}, indent=2))
    collectors = [k for k in ("App Store", "Google Play", "Funding news") if k in status]
    if collectors and all(status[k]["state"] == "failed" for k in collectors):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
