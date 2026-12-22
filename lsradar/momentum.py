"""Step 4: a 0-100 momentum score from stored signals. Missing signals count as zero."""
from __future__ import annotations

import math
from datetime import date

from .db import days_before, signal_on_or_before


def _clip(x: float) -> float:
    return max(0.0, min(1.0, x))


def components(conn, company_id: int, day: str, released: str | None = None) -> dict[str, float]:
    week_ago = days_before(day, 7)
    out: dict[str, float] = {}

    # India App Store rank gained over 7 days; a new entrant counts as coming from rank 101.
    now = signal_on_or_before(conn, company_id, "chart_rank", day)
    if now and now[1] == day:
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

    # Installs per day since release: 100/day scores 0, 100,000/day scores 1.
    installs = signal_on_or_before(conn, company_id, "installs_play", day)
    if installs and released:
        try:
            age_days = max((date.fromisoformat(day) - date.fromisoformat(released[:10])).days, 30)
            per_day = installs[0] / age_days
            if per_day > 0:
                out["install_speed"] = _clip((math.log10(per_day) - 2) / 3)
        except ValueError:
            pass

    # Install band moved up in the last week.
    band = signal_on_or_before(conn, company_id, "install_band", day)
    band_old = signal_on_or_before(conn, company_id, "install_band", week_ago)
    if band and band_old and band[0] > band_old[0]:
        out["install_jump"] = 1.0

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
    total_w = sum(weights.values()) or 1
    value = 100 * sum(weights.get(k, 0) * v for k, v in comps.items()) / total_w
    return round(value, 1), comps
