"""Lightspeed India's past consumer deals and the control set, from data/*.csv."""
from __future__ import annotations

import csv
from functools import lru_cache

from .settings import ROOT


def _split(v: str) -> list[str]:
    return [x.strip() for x in (v or "").split(";") if x.strip()]


@lru_cache(maxsize=1)
def lightspeed_deals() -> list[dict]:
    with open(ROOT / "data" / "lightspeed_deals.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["segments"] = _split(r["segments"])
        r["audience"] = _split(r["audience"])
        r["year"] = int(r["year"])
    return rows


@lru_cache(maxsize=1)
def control_set() -> list[dict]:
    with open(ROOT / "data" / "control_set.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def portfolio_names() -> set[str]:
    from .normalize import norm_name

    names = {d["company"] for d in lightspeed_deals()}
    extra = ROOT / "data" / "lightspeed_portfolio.csv"  # companies on Lightspeed's own partner pages, some with no press
    if extra.exists():
        with extra.open(newline="", encoding="utf-8") as f:
            names |= {r["company"] for r in csv.DictReader(f)}
    return {norm_name(n) for n in names}


def deals_as_text() -> str:
    """Compact deal list for the scoring prompt."""
    out = []
    for d in lightspeed_deals():
        out.append(
            f"- {d['company']} ({d['year']}, {d['entry_round']}): {d['what']}. Founders: {d['founder_background']}. "
            f"Serves: {d['who_serves']}. Round before: {d['round_before']}. Traction then: {d['traction']}. "
            f"Model: {d['model']}. Tags: {', '.join(d['segments'])} | {d['model_type']} | {', '.join(d['audience'])} | "
            f"founder {d['founder_type']} | AI {d['ai_role']}"
        )
    return "\n".join(out)
