"""New companies: registered since January 2025, live with a consumer product, and checked by hand.

Rows come from data/new_companies.csv. Two routes find them, and both start from what is new in the
register instead of from a list of names: first-time directors who turn up in business news, and apps
whose seller is a company formed in the last two years."""
from __future__ import annotations

import csv
import json

from .settings import ROOT

ORDER = {"meet": 0, "owned": 1, "watch": 2, "rival": 3}


def load(path=None) -> list[dict]:
    path = path or ROOT / "data" / "new_companies.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return sorted(rows, key=lambda r: ORDER.get(r["call"], 9))


def recall(path=None) -> dict:
    """How many startups each route would have caught before their first reported round. From data/recall_test.csv."""
    path = path or ROOT / "data" / "recall_test.csv"
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for sample in ("fair", "lightspeed"):
        rs = [r for r in rows if r["sample"] == sample]
        out[sample] = {"n": len(rs), **{k: sum(r[k] == "yes" for r in rs) for k in ("old_list", "people", "apps_before")},
                       "either": sum("yes" in (r["people"], r["apps_before"]) for r in rs),
                       "missed": [r["startup"] for r in rs if "yes" not in (r["people"], r["apps_before"])]}
    return out


def funnel(path=None) -> dict:
    path = path or ROOT / "data" / "funnel.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
