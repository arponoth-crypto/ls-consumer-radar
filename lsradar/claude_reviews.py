"""Reviews written by Claude in chat (using Claude in Chrome), with no API key.

The free daily job scores everything with rules. Claude then reviews the top
companies by hand: it opens Play, YouTube, Instagram, X and LinkedIn in the
browser, scores the rubric properly, and adds an entry to data/claude_reviews.json.
Entries look like:

    {"company": "Pyllar Money", "day": "2026-12-22",
     "criteria": [{"key": "founder", "points": 20, "evidence": "...", "source_url": "..."}, ...],
     "nearest_deal": "Bachatt", "nearest_reason": "daily savings for Bharat users",
     "summary": "One paragraph on why it fits and what worries us",
     "checked": ["Play page", "YouTube", "Instagram"],
     "thesis": {"bharat_native": [12, "Coach speaks Hindi on WhatsApp"]}}   # optional: facts the listing leaves out

A Claude review is shown on the board in place of the rule score for 21 days.
"""
from __future__ import annotations

import json
import logging
from datetime import date

from . import rubric
from .db import days_before
from .normalize import find_company, upsert_company

log = logging.getLogger(__name__)

MODEL_LABEL = "Claude review (in chat, with Chrome)"
VALID_DAYS = 21


def load(settings) -> list[dict]:
    path = settings.root / "data" / "claude_reviews.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        log.error("data/claude_reviews.json is not valid JSON (%s); ignoring it", e)
        return []
    return data if isinstance(data, list) else data.get("reviews", [])


def apply(conn, settings, day: str) -> int:
    """Store each review as a score row (once). Returns how many were added."""
    from .score import finalize

    added = 0
    for r in load(settings):
        name, rday = r.get("company"), r.get("day")
        if not name or not rday or not r.get("criteria"):
            continue
        cid = find_company(conn, name) or upsert_company(conn, rday, name, source="claude review")
        exists = conn.execute("SELECT id FROM scores WHERE company_id=? AND day=? AND model=?", (cid, rday, MODEL_LABEL)).fetchone()
        if exists:  # an edited review replaces its earlier version
            conn.execute("DELETE FROM scores WHERE id=?", (exists["id"],))
        criteria, total = finalize(r["criteria"])
        conn.execute(
            """INSERT INTO scores(company_id, day, rubric_hash, facts_hash, total, verdict, criteria_json, nearest_deal,
               nearest_reason, confidence, model, prompt_hash, momentum) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (cid, rday, rubric.load()["hash"], "claude-review", total, rubric.verdict(total), json.dumps(criteria),
             r.get("nearest_deal"), r.get("nearest_reason"), r.get("confidence", "medium"), MODEL_LABEL,
             json.dumps({"summary": r.get("summary"), "checked": r.get("checked", []), "thesis": r.get("thesis", {})}), None),
        )
        added += 1
    return added


def recent_review(conn, company_id: int, day: str):
    return conn.execute(
        "SELECT * FROM scores WHERE company_id=? AND model=? AND day>? ORDER BY day DESC, id DESC LIMIT 1",
        (company_id, MODEL_LABEL, days_before(day, VALID_DAYS)),
    ).fetchone()


def best_score(conn, company_id: int, day: str):
    """A recent Claude review if there is one, otherwise the latest score."""
    return recent_review(conn, company_id, day) or conn.execute(
        "SELECT * FROM scores WHERE company_id=? ORDER BY day DESC, id DESC LIMIT 1", (company_id,)
    ).fetchone()
