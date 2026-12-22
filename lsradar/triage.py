"""Step 3: decide for each new or changed company whether it is an Indian,
early-stage consumer startup that isn't a brand or an incumbent."""
from __future__ import annotations

import hashlib
import json
import logging
import math

from . import heuristics
from .deals import portfolio_names
from .normalize import exclusion_reason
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


def run(conn, settings, llm, extra_facts: dict[int, dict] | None = None) -> int:
    """Triage companies whose facts changed since last time. Returns how many were triaged."""
    extra_facts = extra_facts or {}
    portfolio = portfolio_names()
    rows = conn.execute("SELECT * FROM companies").fetchall()
    todo = []
    for row in rows:
        reason = exclusion_reason(row["name"], row["developer"], settings.exclude)
        conn.execute("UPDATE companies SET is_ls_portfolio=? WHERE id=?", (1 if row["norm_name"] in portfolio else 0, row["id"]))
        if reason:
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (reason, row["id"]))
            continue
        bucket = install_bucket(conn, row["id"])
        if bucket and bucket >= settings.config.get("established_installs", 10_000_000):
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (f"{bucket:,}+ installs, likely established", row["id"]))
            continue
        ios = conn.execute("SELECT MAX(value) AS v FROM signals WHERE company_id=? AND kind='rating_count_ios'", (row["id"],)).fetchone()
        if ios and ios["v"] and ios["v"] >= settings.config.get("established_ios_ratings", 200_000):
            conn.execute("UPDATE companies SET excluded_reason=? WHERE id=?", (f"{int(ios['v']):,} App Store ratings, likely established", row["id"]))
            continue
        facts = facts_for_triage(row, bucket)
        facts.update(extra_facts.get(row["id"], {}))
        h = _hash(facts)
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


def eligible(row, settings) -> tuple[bool, str]:
    """Is this company a candidate for the board? Returns (ok, reason if not)."""
    if row["excluded_reason"]:
        return False, row["excluded_reason"]
    if not row["triage_json"]:
        return False, "not triaged yet"
    t = json.loads(row["triage_json"])
    if t.get("is_indian") is False:
        return False, "not an Indian company"
    if not t.get("is_consumer", True):
        return False, "not consumer"
    if t.get("kind") in ("d2c_brand", "incumbent", "government", "foreign"):
        return False, t["kind"].replace("_", " ")
    if t.get("stage_guess") not in settings.config.get("eligible_stages", []):
        return False, f"stage: {t.get('stage_guess')}"
    return True, ""
