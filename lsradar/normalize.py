"""Name normalisation and entity resolution: decides whether a new sighting is a
company already in the database or a new one."""
from __future__ import annotations

import re
import sqlite3

from rapidfuzz import fuzz

_SUFFIXES = {
    "app", "apps", "india", "pvt", "private", "ltd", "limited", "llp", "inc", "llc",
    "technologies", "technology", "tech", "solutions", "services", "the", "co", "company",
    "official", "online",
}


def norm_name(name: str) -> str:
    """'Rapido: Bike-Taxi, Auto & Cabs' -> 'rapido'; 'Stable Money - FD App' -> 'stable money'."""
    if not name:
        return ""
    s = name.lower()
    s = re.split(r"\s[-|:–—]\s|:\s|\s\|\s", s)[0]  # drop store taglines after ':' or ' - '
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    words = [w for w in s.split() if w not in _SUFFIXES]
    return " ".join(words).strip()


def norm_developer(dev: str | None) -> str:
    return norm_name(dev or "")


def _excluded_dev(dev_norm: str, patterns: list[str]) -> bool:
    for p in patterns:
        if re.search(rf"\b{re.escape(p.lower())}\b", dev_norm):
            return True
    return False


def exclusion_reason(name: str, developer: str | None, exclude: dict) -> str | None:
    n = norm_name(name)
    names = {x.lower() for x in exclude.get("names", [])}
    if n in names:
        return f"on the exclude list ({n})"
    by = re.search(r"\bby ([a-z0-9 ]+)$", re.split(r"\s[-|–—]\s|:\s", name.lower())[0].strip())
    if by and norm_name(by.group(1)) in names:
        return f"on the exclude list (sub-brand of {by.group(1)})"
    if norm_name(developer or "") in names:
        return f"developer on the exclude list ({developer})"
    dev = (developer or "").lower()
    if dev and _excluded_dev(dev, exclude.get("developers", [])):
        return f"developer on the exclude list ({developer})"
    return None


def find_company(conn: sqlite3.Connection, name: str, developer: str | None = None,
                 play_id: str | None = None, ios_id: str | None = None,
                 threshold: int = 92) -> int | None:
    """Return the id of a matching company, or None.

    Order: store ids, exact normalised name, then a fuzzy name match that also
    agrees on developer when both developers are known."""
    if play_id:
        row = conn.execute("SELECT id FROM companies WHERE play_id=?", (play_id,)).fetchone()
        if row:
            return row["id"]
    if ios_id:
        row = conn.execute("SELECT id FROM companies WHERE ios_id=?", (ios_id,)).fetchone()
        if row:
            return row["id"]
    n = norm_name(name)
    if not n:
        return None
    rows = conn.execute("SELECT id, norm_name, developer FROM companies").fetchall()
    dev_n = norm_developer(developer)
    best_id, best = None, 0
    for r in rows:
        if r["norm_name"] == n:
            if not dev_n or not r["developer"] or fuzz.token_set_ratio(dev_n, norm_developer(r["developer"])) >= 80:
                return r["id"]
        score = fuzz.token_sort_ratio(n, r["norm_name"])
        if score >= threshold and score > best:
            if dev_n and r["developer"] and fuzz.token_set_ratio(dev_n, norm_developer(r["developer"])) < 80:
                continue
            best_id, best = r["id"], score
    if best_id:
        return best_id
    alias = conn.execute("SELECT company_id FROM aliases WHERE alias=?", (n,)).fetchone()
    return alias["company_id"] if alias else None


def upsert_company(conn: sqlite3.Connection, day: str, name: str, developer: str | None = None,
                   play_id: str | None = None, ios_id: str | None = None, source: str = "",
                   **fields) -> int:
    """Insert or update a company and return its id. Empty fields never overwrite filled ones."""
    cid = find_company(conn, name, developer, play_id, ios_id)
    n = norm_name(name)
    if cid is None:
        cur = conn.execute(
            "INSERT INTO companies(name, norm_name, developer, play_id, ios_id, first_seen, last_seen) VALUES (?,?,?,?,?,?,?)",
            (name, n, developer, play_id, ios_id, day, day),
        )
        cid = cur.lastrowid
    else:
        conn.execute("UPDATE companies SET last_seen=? WHERE id=?", (day, cid))
        if play_id:
            conn.execute("UPDATE companies SET play_id=COALESCE(play_id, ?) WHERE id=?", (play_id, cid))
        if ios_id:
            conn.execute("UPDATE companies SET ios_id=COALESCE(ios_id, ?) WHERE id=?", (ios_id, cid))
        if developer:
            conn.execute("UPDATE companies SET developer=COALESCE(developer, ?) WHERE id=?", (developer, cid))
    allowed = {"website", "description", "category", "released", "developer_address"}
    for key, value in fields.items():
        if key in allowed and value:
            conn.execute(f"UPDATE companies SET {key}=? WHERE id=? AND ({key} IS NULL OR {key}='' OR ?=1)",
                         (value, cid, 1 if key == "description" else 0))
    if n:
        conn.execute("INSERT OR IGNORE INTO aliases(company_id, alias, source) VALUES (?,?,?)", (cid, n, source))
    return cid
