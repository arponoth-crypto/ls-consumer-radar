"""Steps 8 and 9: build the static board in docs/ (served by GitHub Pages)."""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import claude_reviews, conflicts, gates, heat, leadtime, ledger, newco, people, registry, rubric, thesis
from .db import days_before, signal_history
from .heuristics import dedupe_rounds
from .news import feeders_in
from .settings import ROOT
from .triage import alive, eligible

env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"), autoescape=select_autoescape(["html"]))


def _verdict_css(v: str | None) -> str:
    return {"Strong match": "strong", "Match": "match"}.get(v or "", "")


_UNKNOWN = ("not public", "no round found", "not scored", "founder unknown")


def upside(criteria: list[dict]) -> int:
    """Points a company could still gain if the facts we couldn't find turned out well.
    Missing facts are not evidence against a company, so the board shows the range."""
    return sum(c["max"] - c["points"] for c in criteria if any(u in (c.get("evidence") or "") for u in _UNKNOWN))


LABELS = {
    "installs_play": "Google Play installs", "install_band": "Google Play install band", "rating_count_play": "Google Play ratings",
    "rating_count_ios": "App Store ratings", "chart_rank": "App Store category rank", "review_pace": "Reviews a day",
    "app_updated": "App updated on", "momentum": "Momentum score", "youtube_views": "YouTube views",
    "install_speed": "Install speed", "chart_place": "App Store category place", "chart_rank_gain": "App Store rank gained",
    "rating_growth": "Rating growth", "install_growth": "Install growth", "shipping_speed": "Shipping speed", "recent_funding": "Recent round",
}


def signal_row(s: dict) -> dict:
    """A stored signal in words, for the company page."""
    v = s["value"]
    if s["kind"] == "app_updated" and v:
        shown = date.fromordinal(int(v)).isoformat()
    else:
        shown = "" if v is None else (f"{v:.1f}" if s["kind"] == "review_pace" else f"{v:,.0f}")
    return {**s, "label": LABELS.get(s["kind"], s["kind"]), "shown": shown}


def short_name(name: str) -> str:
    """'KNOT: 60 Mins Fashion Delivery' -> 'KNOT'. Store names carry a tagline."""
    s = re.split(r"\s*[:|]\s*|\s+[-–—]\s+", name.strip())[0].strip()
    return s if len(s) >= 3 else name


def space(tags: dict, kind: str) -> str:
    segs = tags.get("segments") or []
    return "astrology" if "astrology" in segs else (segs[0] if segs else kind or "other")


def spread(ranked: list[dict], size: int, per_space: int) -> list[dict]:
    """The top `size`, with at most `per_space` from one space, so ten astrology apps can't fill the page."""
    out, count = [], Counter()
    for c in ranked:
        if count[c["space"]] < per_space:
            out.append(c)
            count[c["space"]] += 1
        if len(out) == size:
            return out
    return out


def priority(view: dict, weights: dict) -> float:
    parts = {"pattern": view.get("total") or 0, "thesis": view.get("thesis_total") or 0, "momentum": view.get("momentum_value") or 0}
    return round(sum(weights.get(k, 0) * v for k, v in parts.items()) / (sum(weights.values()) or 1), 1)


def _company_view(conn, row, score_row) -> dict:
    tri = json.loads(row["triage_json"] or "{}")
    tags = tri.get("tags") or {}
    view = {
        "id": row["id"], "name": row["name"], "short": short_name(row["name"]), "space": space(tags, tri.get("kind")), "one_line": tri.get("one_line") or "", "ai": tags.get("ai_role") == "product",
        "website": row["website"], "first_seen": row["first_seen"], "released": row["released"],
        "play_url": f"https://play.google.com/store/apps/details?id={row['play_id']}" if row["play_id"] else None,
        "ios_url": f"https://apps.apple.com/in/app/id{row['ios_id']}" if row["ios_id"] else None,
        "total": None, "verdict": None, "verdict_css": "", "momentum": "-", "nearest": None, "nearest_reason": "",
    }
    view["conflict"] = conflicts.find(row["name"], tri.get("one_line"))
    ev = conn.execute("SELECT evidence_json FROM review_evidence WHERE company_id=?", (row["id"],)).fetchone()
    view["evidence"] = json.loads(ev["evidence_json"]) if ev else None
    extra = json.loads(score_row["prompt_hash"] or "{}") if score_row is not None and score_row["model"] == claude_reviews.MODEL_LABEL else {}
    view["thesis"] = thesis.score(tags, row["description"], view["evidence"], extra.get("thesis"))
    view["thesis_total"] = view["thesis"]["total"]
    if score_row is not None:
        crit = json.loads(score_row["criteria_json"])
        by_key = rubric.load()["by_key"]
        for c in crit:
            c["max"] = by_key[c["key"]]["max"]
        view["upside"] = min(100, score_row["total"] + upside(crit))
        view.update({
            "total": score_row["total"], "verdict": score_row["verdict"], "verdict_css": _verdict_css(score_row["verdict"]),
            "momentum": f"{score_row['momentum']:.0f}" if score_row["momentum"] is not None else "-",
            "momentum_value": score_row["momentum"] or 0,
            "nearest": score_row["nearest_deal"], "nearest_reason": score_row["nearest_reason"] or "",
            "criteria": crit, "confidence": score_row["confidence"], "model": score_row["model"],
            "rubric_hash": score_row["rubric_hash"], "prompt_hash": score_row["prompt_hash"], "scored_day": score_row["day"],
            "by_claude": score_row["model"] == claude_reviews.MODEL_LABEL,
        })
        if view["by_claude"]:
            view["prompt_hash"] = None
            view["claude_summary"], view["claude_checked"] = extra.get("summary"), extra.get("checked", [])
    return view


def build(conn, settings, day: str, run_status: dict, momentum: dict, demo: bool = False, finished: str | None = None) -> Path:
    docs = settings.docs_dir
    (docs / "c").mkdir(parents=True, exist_ok=True)
    (docs / "digest").mkdir(parents=True, exist_ok=True)
    (docs / ".nojekyll").write_text("")
    for old in (docs / "c").glob("*.html"):  # cards are rebuilt below; drop ones for companies no longer kept
        old.unlink()

    rows = conn.execute("SELECT * FROM companies").fetchall()
    excluded = Counter()
    candidates, portfolio, newborn, scored_today = [], [], [], 0
    for row in rows:
        ok, reason = eligible(row, settings)
        last = claude_reviews.best_score(conn, row["id"], day)
        if last is not None and last["day"] == day:
            scored_today += 1
        if row["is_ls_portfolio"]:
            v = _company_view(conn, row, last)
            v["momentum"] = f"{momentum.get(row['id'], (0, {}))[0]:.0f}" if row["id"] in momentum else v["momentum"]
            portfolio.append(v)
            continue
        if not ok:
            excluded[reason.split(" (")[0]] += 1
            continue
        if not alive(conn, row):
            months = gates.age_months(row["released"], day)
            if months is not None and months <= 4:
                newborn.append(_company_view(conn, row, None))
        elif last is not None:
            candidates.append(_company_view(conn, row, last))
    for c in candidates:  # Claude reviews carry no momentum of their own
        if c.get("by_claude") and c["id"] in momentum:
            c["momentum_value"] = momentum[c["id"]][0]
            c["momentum"] = f"{momentum[c['id']][0]:.0f}"
    weights = settings.config.get("priority_weights", {"pattern": 1})
    for c in candidates:
        c["priority"] = priority(c, weights)
    candidates.sort(key=lambda c: (-c["priority"], -(c["total"] or 0)))
    # Direct rivals of a Lightspeed company fit the pattern best and can be backed least, so they get their own list.
    rivals = [c for c in candidates if c["conflict"]]
    open_ = [c for c in candidates if not c["conflict"]]
    top = spread(open_, settings.config.get("board_size", 10), settings.config.get("max_per_space", 2))
    held = [c for c in open_[: len(top)] if c not in top]
    on_board = {c["id"] for c in top}
    # Worth a manual look: weak score only because the founder or round couldn't be found.
    queue = sorted((c for c in candidates if c["id"] not in on_board and not c["conflict"] and not c.get("by_claude") and c.get("upside", 0) >= 70),
                   key=lambda c: (-c["upside"], -c["priority"]))
    queue = spread(queue, 10, settings.config.get("max_per_space", 2))
    book = [] if demo else ledger.update(conn, settings.data_dir / "ledger.csv", day, top)
    exits = [dict(r) for r in conn.execute("SELECT * FROM exits WHERE COALESCE(day, found)>=? ORDER BY starting_up DESC, COALESCE(day, found) DESC LIMIT 12",
                                           (days_before(day, 90),))]
    pool, pooled = [], set()
    newborn = sorted((c for c in newborn if c["ai"] and not c["conflict"]), key=lambda c: (-c["thesis_total"], c["name"]))
    names = {r["id"]: r for r in rows}
    for r in conn.execute("SELECT * FROM funding_rounds WHERE day>=? AND (amount_usd IS NULL OR amount_usd<=3000000) ORDER BY day DESC, amount_usd DESC, round DESC", (days_before(day, 270),)):
        c = names.get(r["company_id"])
        t = json.loads(c["triage_json"] or "{}") if c is not None else {}
        if (c is not None and r["company_id"] not in pooled and not c["excluded_reason"] and not c["gate_reason"] and not c["is_ls_portfolio"]
                and t.get("is_consumer") is not False and t.get("kind") != "d2c_brand" and t.get("stage_guess") != "later"):
            pooled.add(r["company_id"])
            inv = ", ".join(json.loads(r["investors"] or "[]"))
            pool.append({"feeder": bool(feeders_in(f"{inv} {r['headline']}", settings.source("funding").get("feeder_funds", []))),
                         "unclear": t.get("is_consumer") is None, "headline": r["headline"], "name": c["name"], "round": r["round"], "amount": r["amount_usd"], "day": r["day"], "url": r["url"],
                         "investors": inv})
    pool.sort(key=lambda p: (p["unclear"], not p["feeder"]))  # stable: newest first inside each group

    sources = []
    for name, st in run_status.items():
        css = {"ok": "ok", "failed": "fail"}.get(st.get("state"), "skip")
        sources.append({"name": name, "css": css, "text": st.get("text", st.get("state", ""))})

    common = {"demo": demo, "day": day}
    open_now = [] if demo else people.open_founders(day)
    listed = {f["person"] for f in open_now}
    study = people.study()
    (docs / "people.html").write_text(env.get_template("people.html").render(
        root="", founders=open_now, study=study, cases=[] if demo else registry.cases(), deals=registry.against_deals(), finder=people.finder_links(), counts=people.letter_counts(conn),
        letters=[] if demo else [x for x in people.letters(conn, day) if not any(p in x["person"] or x["person"] in p for p in listed)],
        **common), encoding="utf-8")
    fresh = [] if demo else newco.load()
    (docs / "new.html").write_text(env.get_template("new.html").render(
        root="", groups={k: [c for c in fresh if c["call"] == k] for k in newco.ORDER}, checked=max((c["checked"] for c in fresh), default=day),
        funnel={} if demo else newco.funnel(), recall={} if demo else newco.recall(), **common), encoding="utf-8")
    (docs / "index.html").write_text(env.get_template("index.html").render(
        root="", fresh=[c for c in fresh if c["call"] == "meet"], founders=open_now, study=study, top=top, portfolio=portfolio, sources=sources, excluded=excluded.most_common(8),
        n_tracked=len(rows), n_eligible=sum(1 for r in rows if eligible(r, settings)[0]), n_scored=scored_today, held=held, rivals=rivals[:10], newborn=spread(newborn, 10, 3), n_newborn=len(newborn),
        finished=finished, queue=queue, exits=exits, pool=pool[:16], heat=heat.table(conn, day)[:10], ledger_n=len(book),
        ledger_hits=sum(1 for b in book if b["round_reported"]), **common), encoding="utf-8")

    # A card for every scored company (board, portfolio and the rest), so links never break.
    for row in rows:
        last = claude_reviews.best_score(conn, row["id"], day)
        if last is None:
            continue
        v = _company_view(conn, row, last)
        m = momentum.get(row["id"])
        v["momentum_parts"] = sorted((m[1] if m else {}).items(), key=lambda x: -x[1])
        v["momentum_parts"] = [(LABELS.get(k, k), x) for k, x in v["momentum_parts"]]
        if m:
            v["momentum"] = f"{m[0]:.0f}"
        v["history"] = [signal_row(s) for s in reversed(signal_history(conn, row["id"], 30, day)) if s["kind"] != "momentum"][:40]
        note = conn.execute("SELECT note_json FROM review_notes WHERE company_id=? ORDER BY day DESC LIMIT 1", (row["id"],)).fetchone()
        v["review_note"] = json.loads(note["note_json"]) if note else None
        enr = conn.execute("SELECT facts_json FROM enrichment WHERE company_id=?", (row["id"],)).fetchone()
        facts = json.loads(enr["facts_json"]) if enr else {}
        v["founders"], v["rounds"], v["community_note"] = facts.get("founders", []), dedupe_rounds(facts.get("rounds", [])), facts.get("community_note")
        if not v["rounds"]:
            v["rounds"] = [{"round": r["round"], "amount_usd": r["amount_usd"], "date": r["day"], "lead": None, "source_url": r["url"]}
                           for r in conn.execute("SELECT * FROM funding_rounds WHERE company_id=? ORDER BY day DESC", (row["id"],))]
        (docs / "c" / f"{row['id']}.html").write_text(env.get_template("company.html").render(root="../", c=v, **common), encoding="utf-8")

    tm_path = ROOT / "data" / "timemachine_results.json"
    machine = json.loads(tm_path.read_text()) if tm_path.exists() else None
    bt_path = settings.data_dir / "backtest_results.json"
    backtest = json.loads(bt_path.read_text()) if bt_path.exists() else None
    (docs / "method.html").write_text(env.get_template("method.html").render(study=study, recall=newco.recall(), deals=registry.against_deals(),
        root="", criteria=rubric.load()["criteria"], rubric_hash=rubric.load()["hash"], backtest=backtest,
        shortlist=settings.config.get("shortlist_size", 25), lead=leadtime.run(), thesis=thesis.load(), machine=machine,
        weights=weights, **common), encoding="utf-8")

    if date.fromisoformat(day).weekday() == 0 or not any((docs / "digest").glob("*.md")):
        write_digest(docs / "digest" / f"{day}.md", day, top)
    digests = sorted((p.stem for p in (docs / "digest").glob("*.md")), reverse=True)
    (docs / "digest" / "index.html").write_text(env.get_template("digests.html").render(root="../", digests=digests, **common), encoding="utf-8")

    (docs / "data").mkdir(exist_ok=True)
    (docs / "data" / "latest.json").write_text(json.dumps({
        "day": day, "demo": demo, "sources": run_status,
        "top": [{k: c.get(k) for k in ("name", "one_line", "priority", "total", "upside", "thesis_total", "verdict", "momentum", "nearest", "nearest_reason")} for c in top],
        "rivals": [{"name": c["name"], "priority": c["priority"], "competes_with": c["conflict"]["company"]} for c in rivals[:10]],
    }, indent=2), encoding="utf-8")
    return docs / "index.html"


def write_digest(path: Path, day: str, top: list[dict]) -> None:
    lines = [f"# Consumer radar: week of {day}", "",
             "The companies that most resemble Lightspeed India's past consumer deals this week.", ""]
    for i, c in enumerate(top, 1):
        lines.append(f"{i}. **{c['name']}** ({c['total']}, {c['verdict']}; momentum {c['momentum']}): {c['one_line']}. "
                     f"Looks like {c['nearest'] or 'no single past deal'}{': ' + c['nearest_reason'] if c['nearest_reason'] else ''}.")
    if not top:
        lines.append("No scored companies this week.")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
