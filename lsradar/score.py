"""Step 6: score a company against the Lightspeed-pattern rubric and name the
past deal it most resembles. Totals are always computed in code."""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import date

from . import heuristics, rubric, similarity
from .deals import deals_as_text
from .llm import LLM
from .schemas import Score

log = logging.getLogger(__name__)


def system_prompt(include_deals: bool = True) -> str:
    deals = ("\n\nPast Lightspeed India consumer deals (what was known when Lightspeed invested):\n" + deals_as_text()) if include_deals else ""
    return f"""You score Indian consumer startups against the pattern in Lightspeed India's past consumer deals.
This is a test of resemblance to that pattern, not a prediction of success.

Rubric. Score every criterion with exactly one of its listed point levels:
{rubric.as_text()}

Rules:
- Use only the facts given. Never invent founders, rounds, users or numbers.
- If a criterion's fact is missing, use the level for missing data: founder 5 ("background not public"),
  traction 8 ("traction not public"), round timing 10 if the founder scores 15 or more, otherwise 5.
- "Scaled Indian consumer company" means companies such as Flipkart, Swiggy, Zomato, Meesho, Zepto,
  Ola, OYO, Paytm, PhonePe, CRED, Myntra, Unacademy, Urban Company, Pocket FM, ShareChat or Amazon India.
- For each criterion give one line of evidence quoting the fact used, and its source URL if the facts have one.
- Pick nearest_deal from the past deals below. Prefer the candidates suggested by tag overlap unless
  another deal clearly fits better, and say why in under 20 words.
- confidence: high only if founders, a round and traction are all sourced; low if most are missing.{deals}"""


def build_facts(conn, row, day: str, momentum: float | None = None, comps: dict | None = None) -> dict:
    tri = json.loads(row["triage_json"] or "{}")
    enr_row = conn.execute("SELECT facts_json FROM enrichment WHERE company_id=?", (row["id"],)).fetchone()
    enr = json.loads(enr_row["facts_json"]) if enr_row else {}
    rounds = enr.get("rounds") or []
    news = conn.execute("SELECT round, amount_usd, day, investors, url FROM funding_rounds WHERE company_id=? ORDER BY day DESC",
                        (row["id"],)).fetchall()
    for n in news:  # rounds seen in funding news, if search didn't find them
        if not any((r.get("source_url") == n["url"]) for r in rounds):
            rounds.append({"round": n["round"], "amount_usd": n["amount_usd"], "date": n["day"],
                           "lead": None, "investors": json.loads(n["investors"] or "[]"), "source_url": n["url"]})
    rounds = heuristics.dedupe_rounds(rounds)
    installs = conn.execute("SELECT value FROM signals WHERE company_id=? AND kind='installs_play' ORDER BY day DESC LIMIT 1",
                            (row["id"],)).fetchone()
    ios = conn.execute("SELECT value FROM signals WHERE company_id=? AND kind='rating_count_ios' ORDER BY day DESC LIMIT 1", (row["id"],)).fetchone()
    founders = enr.get("founders") or []
    tags = dict(tri.get("tags") or {})
    if founders:
        order = ["repeat_exit", "scaled_operator", "investor", "domain_creator", "bigtech", "first_time", "unknown"]
        tags["founder_type"] = sorted((f.get("founder_type", "unknown") for f in founders), key=order.index)[0]
    return {
        "name": row["name"], "one_line": tri.get("one_line"), "kind": tri.get("kind"), "stage_guess": tri.get("stage_guess"),
        "tags": tags, "description": (row["description"] or "")[:1200], "website": row["website"],
        "released": row["released"], "installs": int(installs["value"]) if installs else None,
        "ios_ratings": int(ios["value"]) if ios else None,
        "founders": founders, "rounds": rounds[:4], "traction_facts": enr.get("traction_facts") or [],
        "is_brand": enr.get("is_brand", False), "community_note": enr.get("community_note"),
        "momentum": momentum, "momentum_parts": comps or {}, "today": day,
    }


def facts_hash(facts: dict) -> str:
    stable = {k: v for k, v in facts.items() if k not in ("momentum", "momentum_parts", "today")}
    return hashlib.sha256(json.dumps(stable, sort_keys=True, default=str).encode()).hexdigest()[:10]


def finalize(raw_criteria: list[dict]) -> tuple[list[dict], int]:
    """Clamp to allowed levels, fill any missing criterion, compute the total."""
    lookup = {}
    for key, crit in rubric.load()["by_key"].items():
        lookup[key] = key
        lookup[crit["name"].lower()] = key
    by_key = {}
    for c in raw_criteria:
        k = lookup.get(str(c.get("key", "")).strip().lower()) or lookup.get(str(c.get("key", "")).strip())
        if k and k not in by_key:
            by_key[k] = c
    out = []
    for key, crit in rubric.load()["by_key"].items():
        c = by_key.get(key)
        if c is None:
            out.append({"key": key, "name": crit["name"], "points": min(rubric.levels(key)), "evidence": "not scored", "source_url": None})
        else:
            out.append({"key": key, "name": crit["name"], "points": rubric.clamp(key, c.get("points")),
                        "evidence": c.get("evidence", ""), "source_url": c.get("source_url")})
    return out, sum(c["points"] for c in out)


def score_many(conn, settings, llm: LLM, rows: list, day: str, momentum: dict[int, tuple[float, dict]],
               force: bool = False) -> int:
    """Score the given company rows; skip ones whose facts haven't changed recently."""
    model = settings.config["models"]["scorer"]
    system = system_prompt()
    phash = LLM.prompt_hash(system, Score)
    rhash = rubric.load()["hash"]
    todo = []
    for row in rows:
        m, comps = momentum.get(row["id"], (None, {}))
        facts = build_facts(conn, row, day, m, comps)
        fh = facts_hash(facts)
        last = conn.execute("SELECT * FROM scores WHERE company_id=? ORDER BY day DESC, id DESC LIMIT 1", (row["id"],)).fetchone()
        if (not force and last and last["facts_hash"] == fh and last["rubric_hash"] == rhash
                and (date.fromisoformat(day) - date.fromisoformat(last["day"])).days < settings.config.get("rescore_after_days", 7)):
            conn.execute("UPDATE scores SET momentum=? WHERE id=?", (m, last["id"]))
            continue
        near = similarity.nearest(facts["tags"], 3)
        todo.append((row, facts, fh, near))
    results = {}
    if llm.enabled and todo:
        reqs = []
        for row, facts, _, near in todo:
            hint = ", ".join(f"{d['company']} ({s:.2f})" for s, d in near)
            user = json.dumps({k: v for k, v in facts.items() if k not in ("momentum_parts",)}, default=str)
            reqs.append({"custom_id": f"s{row['id']}", "model": model, "system": system,
                         "user": f"Company facts:\n{user}\n\nClosest past deals by tag overlap: {hint}",
                         "schema": Score, "max_tokens": 1500})
        results = llm.many(reqs, fallback_limit=10)
    for row, facts, fh, near in todo:
        res = results.get(f"s{row['id']}")
        if res is not None:
            criteria, total = finalize([c.model_dump() for c in res.criteria])
            nearest, reason, conf, used = res.nearest_deal, res.nearest_reason, res.confidence, model
        else:
            h = heuristics.score(facts, date.fromisoformat(day))
            criteria, total = finalize(h["criteria"])
            top = near[0][1] if near and similarity.shares_space(facts["tags"], near[0][1]) else None
            nearest = top["company"] if top else None
            reason = similarity.explain(facts["tags"], top) if top else ""
            conf, used = "low", "rules"
        conn.execute(
            """INSERT INTO scores(company_id, day, rubric_hash, facts_hash, total, verdict, criteria_json, nearest_deal,
               nearest_reason, confidence, model, prompt_hash, momentum) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (row["id"], day, rubric.load()["hash"], fh, total, rubric.verdict(total), json.dumps(criteria), nearest,
             reason, conf, used, phash if used != "rules" else None, facts.get("momentum")),
        )
    log.info("scored %s companies (%s with Claude)", len(todo), len(results))
    return len(todo)
