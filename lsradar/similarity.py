"""Finds the past Lightspeed deals a company most resembles, by tag overlap."""
from __future__ import annotations

from .deals import lightspeed_deals

APP_LIKE = {"platform", "marketplace", "fintech", "saas", "subscription"}


def _jaccard(a, b) -> float:
    a, b = set(a or []), set(b or [])
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def similarity(tags: dict, deal: dict) -> float:
    seg = _jaccard(tags.get("segments"), deal["segments"])
    m1, m2 = tags.get("model_type"), deal["model_type"]
    model = 1.0 if m1 == m2 else (0.5 if m1 in APP_LIKE and m2 in APP_LIKE else 0.0)
    aud = _jaccard(tags.get("audience"), deal["audience"])
    founder = 1.0 if tags.get("founder_type") and tags.get("founder_type") == deal["founder_type"] else 0.0
    ai = 1.0 if (tags.get("ai_role") or "none") == deal["ai_role"] else 0.0
    return round(0.45 * seg + 0.2 * model + 0.2 * aud + 0.1 * founder + 0.05 * ai, 3)


def shares_space(tags: dict, deal: dict) -> bool:
    """Without a shared space the "closest" deal is just noise, so the board shows none."""
    return bool(set(tags.get("segments") or []) & (set(deal["segments"]) - {"fintech", "commerce", "learning"})) or (
        (tags.get("segments") or [None])[0] in deal["segments"])


def nearest(tags: dict, k: int = 3) -> list[tuple[float, dict]]:
    scored = [(similarity(tags, d), d) for d in lightspeed_deals()]
    scored.sort(key=lambda x: (-x[0], -x[1]["year"]))
    return scored[:k]


def explain(tags: dict, deal: dict) -> str:
    """Plain-words reason for a tag match, e.g. 'both savings apps for Bharat users'."""
    parts = []
    shared = [x.replace("_", " ") for x in tags.get("segments") or [] if x in deal["segments"]]
    if shared:
        parts.append("same space: " + ", ".join(shared))
    if tags.get("model_type") == deal["model_type"]:
        parts.append(f"same model ({deal['model_type'].replace('_', ' ')})")
    aud = [x for x in tags.get("audience") or [] if x in deal["audience"]]
    if aud:
        parts.append("same users: " + ", ".join(aud))
    if tags.get("ai_role") == "product" and deal["ai_role"] == "product":
        parts.append("both AI-first")
    return "; ".join(parts) or "closest overall by tags"
