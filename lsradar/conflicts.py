"""Flags companies that compete head-on with something Lightspeed already owns.

A good match to a past deal has a trap in it: the closer the resemblance, the more
likely it is a rival of that very company, which a fund usually can't back. The
first good run ranked Disha near the top for looking like SuperLiving. That is the
right pattern and the wrong company to pitch."""
from __future__ import annotations

import re
from functools import lru_cache

import yaml

from .settings import ROOT


@lru_cache(maxsize=1)
def load() -> list[dict]:
    rows = yaml.safe_load((ROOT / "conflicts.yaml").read_text(encoding="utf-8")) or []
    return [{**r, "re": re.compile(r["match"], re.I)} for r in rows]


def find(name: str, one_line: str | None) -> dict | None:
    """{'company', 'job'} for the portfolio company this one competes with, or None."""
    text = f"{name}. {one_line or ''}"
    for r in load():
        if r["re"].search(text):
            return {"company": r["company"], "job": r["job"]}
    return None
