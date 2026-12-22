"""Step 4: a 0-100 momentum score from stored signals. A missing signal counts as zero, except
that week-on-week signals are left out until the radar has a week of history."""
from __future__ import annotations

import math
from datetime import date

from .db import days_before, signal_on_or_before


NEEDS_HISTORY = {"chart_rank_gain": 7, "rating_growth": 7, "install_growth": 14}  # days on file before the signal means anything


def _clip(x: float) -> float:
    return max(0.0, min(1.0, x))


def components(conn, company_id: int, day: str, released: str | None = None) -> dict[str, float]:
    week_ago = days_before(day, 7)
    out: dict[str, float] = {}

    # Best App Store category rank today, and the rank gained over 7 days. A new entrant counts as coming
    # from rank 101, but only once a week of charts is on file: on day one every app looks "new".
    now = signal_on_or_before(conn, company_id, "chart_rank", day)
    if now and now[1] == day:
        out["chart_place"] = _clip((101 - now[0]) / 100)
    first = conn.execute("SELECT MIN(day) AS d FROM signals WHERE kind='chart_rank'").fetchone()["d"]
    if now and now[1] == day and first and first <= week_ago:
        before = signal_on_or_before(conn, company_id, "chart_rank", week_ago)
        prev = before[0] if before else 101
        out["chart_rank_gain"] = _clip((prev - now[0]) / 100)

    # Rating count growth week on week, best of Play and App Store.
    growth = 0.0
    for kind in ("rating_count_play", "rating_count_ios"):
        cur = signal_on_or_before(conn, company_id, kind, day)
        old = signal_on_or_before(conn, company_id, kind, week_ago)
        if cur and old and old[1] < cur[1]:
            g = (cur[0] - old[0]) / max(old[0], 50)
            growth = max(growth, g)
    if growth:
        out["rating_growth"] = _clip(growth / 0.5)  # 50% weekly growth scores full marks

    # Installs per day since release: 10 a day scores 0, 10,000 a day scores 1. Set for companies
    # at seed stage; a scale that starts at 100 a day can't tell a real young app from a dead one.
    installs = signal_on_or_before(conn, company_id, "installs_play", day)
    if installs and released:
        try:
            age_days = max((date.fromisoformat(day) - date.fromisoformat(released[:10])).days, 30)
            per_day = installs[0] / age_days
            if per_day > 0:
                out["install_speed"] = _clip((math.log10(per_day) - 1) / 3)
        except ValueError:
            pass
    elif not installs and released:  # App Store only: ratings per day, 0.1 a day scores 0, 100 a day scores 1
        ios = signal_on_or_before(conn, company_id, "rating_count_ios", day)
        try:
            age_days = max((date.fromisoformat(day) - date.fromisoformat(released[:10])).days, 30)
            if ios and ios[0]:
                out["install_speed"] = _clip((math.log10(ios[0] / age_days) + 1) / 3)
        except ValueError:
            pass

    # Install growth: how much installs multiply per 30 days. Doubling in a month scores full marks.
    # In the time-machine test every past deal with old store pages moved up an install band before its round.
    if installs:
        first = conn.execute("SELECT value, day FROM signals WHERE company_id=? AND kind='installs_play' AND day>=? AND day<=? ORDER BY day LIMIT 1",
                             (company_id, days_before(day, 90), days_before(day, 14))).fetchone()
        if first and first["value"]:
            gap = (date.fromisoformat(day) - date.fromisoformat(first["day"])).days
            out["install_growth"] = _clip((installs[0] / max(first["value"], 500)) ** (30 / gap) - 1)

    # YouTube views in the window: 1,000 views scores 0, 1,000,000 scores 1.
    yt = signal_on_or_before(conn, company_id, "youtube_views", day)
    if yt and yt[0] and (date.fromisoformat(day) - date.fromisoformat(yt[1])).days <= 7:
        out["youtube_views"] = _clip((math.log10(yt[0]) - 3) / 3)

    # How fast the newest 100 reviews arrived: 1 a day scores 0, 100 a day scores 1.
    pace = signal_on_or_before(conn, company_id, "review_pace", day)
    if pace and pace[0] and (date.fromisoformat(day) - date.fromisoformat(pace[1])).days <= 10:
        out["review_pace"] = _clip(math.log10(max(pace[0], 1)) / 2)

    # Shipping speed: app releases seen in the last 30 days. Four or more scores full marks.
    n = conn.execute("SELECT COUNT(DISTINCT value) AS n FROM signals WHERE company_id=? AND kind='app_updated' AND value>? AND day<=?",
                     (company_id, date.fromisoformat(day).toordinal() - 30, day)).fetchone()["n"]
    if n:
        out["shipping_speed"] = _clip(n / 4)

    # A reported funding round in the last 60 days.
    row = conn.execute("SELECT MAX(day) AS d FROM funding_rounds WHERE company_id=?", (company_id,)).fetchone()
    if row and row["d"]:
        age = (date.fromisoformat(day) - date.fromisoformat(row["d"][:10])).days
        if age <= 30:
            out["recent_funding"] = 1.0
        elif age <= 60:
            out["recent_funding"] = 0.6
    return out


def score(conn, company_id: int, day: str, weights: dict[str, float], released: str | None = None) -> tuple[float, dict]:
    comps = components(conn, company_id, day, released)
    usable = weights
    if any(k in weights for k in set(NEEDS_HISTORY) - set(comps)):
        first = conn.execute("SELECT MIN(day) AS d FROM signals WHERE kind IN ('rating_count_play','rating_count_ios','chart_rank')").fetchone()["d"]
        # Until there is enough history, nobody can score on these, so leave them out instead of counting zeros.
        usable = {k: v for k, v in weights.items() if k in comps or k not in NEEDS_HISTORY or (first and first <= days_before(day, NEEDS_HISTORY[k]))}
    total_w = sum(usable.values()) or 1
    value = 100 * sum(weights.get(k, 0) * v for k, v in comps.items()) / total_w
    return round(value, 1), comps
