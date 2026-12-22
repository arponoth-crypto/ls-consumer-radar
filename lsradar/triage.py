"""Step 3: decide for each new or changed company whether it is an Indian,
early-stage consumer startup that isn't a brand or an incumbent."""
from __future__ import annotations

import hashlib
import json
import logging
import math

from . import gates, heuristics
from .deals import portfolio_names
from .normalize import exclusion_reason, norm_name
from .schemas import Triage

log = logging.getLogger(__name__)

SYSTEM = """You sort apps and startups for an investor screening Indian consumer startups.
For each company, decide from the facts given:
- is_indian: founded and run from India (true), clearly not (false), or unclear (null).
- is_consumer: sells mainly to consumers, including B2B2C.
- kind: app_platform, marketplace, fintech, service (operations-heavy, people do the work),
  d2c_brand (sells its own physical products), incumbent (large, long-established or a subsidiary
  of a big group), government, foreign, game, or other.
- stage_guess: unfunded, pre_seed, seed, series_a, later or unknown. 'installs' is Play installs rounded
  down to a power of ten. 10M+ installs or a well-known company usually means 'later'. Use 'unknown' rather than guessing.
- tags from the fixed lists in the schema only.
Use only the facts given. Do not invent founders, funding or numbers."""


def install_bucket(conn, company_id: int) -> int | None:
    """Play installs rounded down to a power of ten, so triage reruns only when the scale changes."""
    row = conn.execute("SELECT MAX(value) AS v FROM signals WHERE company_id=? AND kind IN ('installs_play','install_band') "
                       "AND day=(SELECT MAX(day) FROM signals WHERE company_id=? AND kind IN ('installs_play','install_band'))",
                       (company_id, company_id)).fetchone()
    if not row or not row["v"]:
        return None
    return int(10 ** math.floor(math.log10(row["v"])))


def facts_for_triage(row, installs: int | None = None) -> dict:
    return {
        "name": row["name"], "developer": row["developer"], "category": row["category"],
        "description": (row["description"] or "")[:1500], "developer_address": row["developer_address"],
        "released": row["released"], "website": row["website"], "installs": installs,
    }


def _hash(d: dict) -> str:
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:10]


def _latest(conn, company_id: int, kind: str) -> float | None:
    r = conn.execute("SELECT value FROM signals WHERE company_id=? AND kind=? ORDER BY day DESC LIMIT 1", (company_id, kind)).fetchone()
    return r["value"] if r else None


def latest_round(conn, company_id: int) -> dict:
    """The newest reported round, as triage facts. Read from the database so it survives to the next day's run."""
    r = conn.execute("SELECT round, amount_usd, headline FROM funding_rounds WHERE company_id=? ORDER BY day DESC, amount_usd DESC LIMIT 1",
                     (company_id,)).fetchone()
    return {"funding_round": r["round"], "funding_usd": r["amount_usd"], "funding_news": r["headline"]} if r else {}


def run(conn, settings, llm, day: str) -> int:
    """Triage companies whose facts changed since last time. Returns how many were triaged."""
    portfolio = portfolio_names()
    rows = conn.execute("SELECT * FROM companies").fetchall()
    todo = []
    for row in rows:
        reason = exclusion_reason(row["name"], row["developer"], settings.exclude)
        conn.execute("UPDATE companies SET is_ls_portfolio=?, excluded_reason=NULL WHERE id=?",
                     (1 if row["norm_name"] in portfolio else 0, row["id"]))
        funding = latest_round(conn, row["id"])
        early = bool(funding) and heuristics.stage_from_round(funding) in ("pre_seed", "seed", "series_a")
        ios_n = _latest(conn, row["id"], "rating_count_ios")
        ok, why = gates.check(row, day, settings.config.get("max_age_months", 48), early, _latest(conn, row["id"], "installs_play"), ios_n)
        conn.execute("UPDATE companies SET gate_reason=? WHERE id=?", (None if ok else why, row["id"]))
        if not reason and row["norm_name"] not in portfolio and norm_name(row["developer"] or "") in portfolio:
            reason = "second app from a Lightspeed portfolio company"
        if reason:
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (reason, row["id"]))
            continue
        bucket = install_bucket(conn, row["id"])
        size = max(_latest(conn, row["id"], "installs_play") or 0, _latest(conn, row["id"], "install_band") or 0)
        if size >= settings.config.get("established_installs", 10_000_000):
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (f"already large ({int(size):,}+ installs)", row["id"]))
            continue
        if ios_n and ios_n >= settings.config.get("established_ios_ratings", 50_000):
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (f"already large ({int(ios_n):,} App Store ratings)", row["id"]))
            continue
        facts = facts_for_triage(row, bucket)
        facts.update(funding)
        h = _hash({**facts, "rules": heuristics.RULES})
        if row["triage_hash"] == h:
            continue
        todo.append((row["id"], facts, h))
    if not todo:
        return 0
    model = settings.config["models"]["cheap"]
    results = {}
    if llm.enabled:
        reqs = [{"custom_id": f"t{cid}", "model": model, "system": SYSTEM,
                 "user": json.dumps(f, default=str), "schema": Triage, "max_tokens": 600} for cid, f, _ in todo]
        results = llm.many(reqs, fallback_limit=len(reqs))
    for cid, facts, h in todo:
        res = results.get(f"t{cid}")
        tri = res.model_dump() if res is not None else heuristics.triage(facts)
        conn.execute("UPDATE companies SET triage_json=?, triage_hash=? WHERE id=?", (json.dumps(tri), h, cid))
    log.info("triaged %s companies (%s with Claude)", len(todo), len(results))
    return len(todo)


def alive(conn, row) -> bool:
    """Is there any outside sign of life yet: users, a chart place, a reported round or a public launch?"""
    cid = row["id"]
    return bool(
        not (row["play_id"] or row["ios_id"])
        or (_latest(conn, cid, "installs_play") or 0) >= 5_000
        or (_latest(conn, cid, "rating_count_ios") or 0) >= 10
        or _latest(conn, cid, "chart_rank")
        or conn.execute("SELECT 1 FROM funding_rounds WHERE company_id=? LIMIT 1", (cid,)).fetchone())


def eligible(row, settings) -> tuple[bool, str]:
    """Is this company a candidate for the board? Returns (ok, reason if not)."""
    if row["excluded_reason"]:
        return False, row["excluded_reason"]
    if row["gate_reason"]:
        return False, row["gate_reason"]
    if not row["triage_json"]:
        return False, "not triaged yet"
    t = json.loads(row["triage_json"])
    if t.get("is_indian") is False:
        return False, "not an Indian company"
    if not t.get("is_consumer"):
        return False, "not consumer" if t.get("is_consumer") is False else "can't tell if it sells to consumers"
    if t.get("kind") in ("d2c_brand", "incumbent", "government", "foreign"):
        return False, t["kind"].replace("_", " ")
    if t.get("stage_guess") not in settings.config.get("eligible_stages", []):
        return False, "past the early stage"
    return True, ""
