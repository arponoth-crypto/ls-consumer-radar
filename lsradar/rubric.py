"""Loads rubric.yaml and keeps scores inside its point levels."""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import yaml

from .settings import ROOT


@lru_cache(maxsize=4)
def load(path: str | None = None) -> dict:
    p = Path(path) if path else ROOT / "rubric.yaml"
    text = p.read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    data["hash"] = hashlib.sha256(text.encode()).hexdigest()[:10]
    data["by_key"] = {c["key"]: c for c in data["criteria"]}
    return data


def levels(key: str) -> list[int]:
    return [lvl["points"] for lvl in load()["by_key"][key]["levels"]]


def clamp(key: str, points) -> int:
    """Snap a model's number to the nearest allowed level for that criterion."""
    allowed = levels(key)
    try:
        p = float(points)
    except (TypeError, ValueError):
        return min(allowed)
    return min(allowed, key=lambda a: (abs(a - p), a))


def verdict(total: int) -> str:
    t = load()["thresholds"]
    if total >= t["strong"]:
        return "Strong match"
    if total >= t["match"]:
        return "Match"
    return "Weak match"


def as_text() -> str:
    """The rubric as plain text for prompts."""
    lines = []
    for c in load()["criteria"]:
        lines.append(f"{c['name']} (key: {c['key']}, max {c['max']} points):")
        for lvl in c["levels"]:
            lines.append(f"  {lvl['points']}: {lvl['rule']}")
    return "\n".join(lines)
