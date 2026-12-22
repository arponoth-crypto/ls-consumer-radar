"""SQLite storage. One file, committed to the repo after every run."""
from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

VERSION = 2

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    norm_name TEXT NOT NULL,
    developer TEXT,
    website TEXT,
    play_id TEXT UNIQUE,
    ios_id TEXT UNIQUE,
    description TEXT,
    category TEXT,
    released TEXT,
    developer_address TEXT,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    triage_json TEXT,
    triage_hash TEXT,
    excluded_reason TEXT,
    is_ls_portfolio INTEGER DEFAULT 0,
    details_day TEXT,
    gate_reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_companies_norm ON companies(norm_name);
CREATE TABLE IF NOT EXISTS aliases (
    company_id INTEGER NOT NULL,
    alias TEXT NOT NULL,
    source TEXT,
    UNIQUE(company_id, alias)
);
CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    source TEXT NOT NULL,
    kind TEXT NOT NULL,
    value REAL,
    day TEXT NOT NULL,
    url TEXT,
    extra TEXT,
    UNIQUE(company_id, source, kind, day)
);
CREATE INDEX IF NOT EXISTS idx_signals_company ON signals(company_id, kind, day);
CREATE TABLE IF NOT EXISTS funding_rounds (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    round TEXT,
    amount_usd REAL,
    day TEXT,
    investors TEXT,
    url TEXT UNIQUE,
    headline TEXT
);
CREATE TABLE IF NOT EXISTS enrichment (
    company_id INTEGER PRIMARY KEY,
    facts_json TEXT NOT NULL,
    sources_json TEXT,
    day TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    company_id INTEGER NOT NULL,
    review_id TEXT NOT NULL,
    score INTEGER,
    content TEXT,
    at TEXT,
    UNIQUE(company_id, review_id)
);
CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY,
    company_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    rubric_hash TEXT NOT NULL,
    facts_hash TEXT NOT NULL,
    total INTEGER NOT NULL,
    verdict TEXT NOT NULL,
    criteria_json TEXT NOT NULL,
    nearest_deal TEXT,
    nearest_reason TEXT,
    confidence TEXT,
    model TEXT,
    prompt_hash TEXT,
    momentum REAL
);
CREATE INDEX IF NOT EXISTS idx_scores_company ON scores(company_id, day);
CREATE TABLE IF NOT EXISTS review_notes (
    company_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    note_json TEXT NOT NULL,
    UNIQUE(company_id, day)
);
CREATE TABLE IF NOT EXISTS app_terms (
    company_id INTEGER NOT NULL,
    term TEXT NOT NULL,
    first_day TEXT NOT NULL,
    UNIQUE(company_id, term)
);
CREATE TABLE IF NOT EXISTS exits (
    title TEXT PRIMARY KEY,
    company TEXT NOT NULL,
    publisher TEXT,
    day TEXT,
    url TEXT,
    starting_up INTEGER DEFAULT 0,
    outlets INTEGER DEFAULT 1,
    found TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS filings (
    id TEXT PRIMARY KEY,
    company TEXT NOT NULL,
    person TEXT NOT NULL,
    role TEXT,
    kind TEXT,
    day TEXT NOT NULL,
    reason TEXT,
    url TEXT,
    found TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS review_evidence (
    company_id INTEGER PRIMARY KEY,
    day TEXT NOT NULL,
    evidence_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    day TEXT PRIMARY KEY,
    started_at TEXT,
    finished_at TEXT,
    sources_json TEXT,
    usage_json TEXT,
    demo INTEGER DEFAULT 0
);
"""


def today() -> str:
    """Today's date in India, as YYYY-MM-DD."""
    return (datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)).date().isoformat()


def days_before(day: str, n: int) -> str:
    return (date.fromisoformat(day) - timedelta(days=n)).isoformat()


def connect(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    # The first live run (22 Dec 2026) had no gates and stored misread rounds. Its one day of data is
    # thrown away once, rather than patched; the old file stays in git history.
    if conn.execute("PRAGMA user_version").fetchone()[0] < VERSION:
        for t in [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]:
            conn.execute(f'DROP TABLE "{t}"')
        conn.execute(f"PRAGMA user_version={VERSION}")
        conn.commit()
    conn.executescript(SCHEMA)
    return conn


def add_signal(conn, company_id: int, source: str, kind: str, value, day: str,
               url: str | None = None, extra: dict | None = None) -> None:
    conn.execute(
        """INSERT INTO signals(company_id, source, kind, value, day, url, extra)
           VALUES (?,?,?,?,?,?,?)
           ON CONFLICT(company_id, source, kind, day) DO UPDATE SET
             value=excluded.value, url=excluded.url, extra=excluded.extra""",
        (company_id, source, kind, value, day, url, json.dumps(extra) if extra else None),
    )


def signal_on_or_before(conn, company_id: int, kind: str, day: str, source: str | None = None):
    """Latest value of a signal on or before `day`, or None."""
    q = "SELECT value, day FROM signals WHERE company_id=? AND kind=? AND day<=?"
    args: list = [company_id, kind, day]
    if source:
        q += " AND source=?"
        args.append(source)
    q += " ORDER BY day DESC LIMIT 1"
    row = conn.execute(q, args).fetchone()
    return (row["value"], row["day"]) if row else None


def signal_history(conn, company_id: int, days: int, day: str) -> list[dict]:
    rows = conn.execute(
        "SELECT source, kind, value, day, url FROM signals WHERE company_id=? AND day>? AND day<=? ORDER BY day",
        (company_id, days_before(day, days), day),
    ).fetchall()
    return [dict(r) for r in rows]


def latest_score(conn, company_id: int):
    return conn.execute(
        "SELECT * FROM scores WHERE company_id=? ORDER BY day DESC, id DESC LIMIT 1", (company_id,)
    ).fetchone()
