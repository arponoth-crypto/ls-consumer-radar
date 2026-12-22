"""Blind back-test: score Lightspeed's 24 consumer deals and the 14 control deals
with the same scorer, hiding names and investors, using only what was public at
each round. Writes data/backtest_results.json, which the method page shows.

    python -m lsradar.backtest --export                 # fact sheet for a fresh Claude chat (no key)
    python -m lsradar.backtest --import-scores s.json   # results from that chat
    python -m lsradar.backtest                          # Claude API scorer (needs ANTHROPIC_API_KEY)
    python -m lsradar.backtest --no-llm                 # rule-based scorer, smoke test only
"""
from __future__ import annotations

import argparse
import json
import random
import re
from datetime import date

from . import heuristics, rubric
from .db import today
from .deals import control_set, lightspeed_deals
from .llm import LLM
from .news import parse_amount
from .schemas import Score
from .score import finalize, system_prompt
from .settings import load


def _round_from_text(text: str, ref: date) -> list[dict]:
    t = (text or "").strip()
    if not t or t.lower().startswith(("none", "not disclosed", "n/d")):
        return []
    months = re.search(r"(\d+)\s+months", t)
    m = int(months.group(1)) if months else None
    d = None
    if m is not None:
        y, mo = ref.year, ref.month - m
        while mo <= 0:
            y, mo = y - 1, mo + 12
        d = f"{y}-{mo:02d}"
    lead = re.search(r"led by ([^,;(]+)", t)
    return [{"round": "earlier round", "amount_usd": parse_amount(t), "date": d,
             "lead": lead.group(1).strip() if lead else None, "investors": [], "source_url": None}]


def _ai_role(text: str) -> str:
    t = (text or "").lower()
    if "product" in t or t == "yes":
        return "product"
    if "feature" in t or "planned" in t or "partly" in t or "agent" in t:
        return "feature"
    return "none"


def blind_facts() -> list[dict]:
    """One fact sheet per company, with no name, investors or group label."""
    items = []
    for d in lightspeed_deals():
        ref = date(d["year"], 7, 1)
        group = "Lightspeed deals 2024-26 (newest)" if d["year"] >= 2024 else "Lightspeed deals 2016-23"
        items.append({"group": group, "company": d["company"], "ref": ref, "what": d["what"], "founders": d["founder_background"],
                      "who": d["who_serves"], "round_before": d["round_before"], "traction": d["traction"],
                      "model": d["model"], "model_type": d["model_type"], "ai": d["ai_role"]})
    for c in control_set():
        year = int(re.search(r"(20\d\d)", c["round"]).group(1))
        month = next((i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)
                      if m in c["round"].lower()), 7)
        mt = c["model"].lower()
        model_type = ("brand" if "brand" in mt else "owned_retail" if "owns" in mt else
                      "ops_service" if ("service" in mt or "quick commerce" in mt) else "platform")
        items.append({"group": "Control set (not Lightspeed)", "company": c["company"], "ref": date(year, month, 1),
                      "what": c["what"], "founders": c["founder_background"], "who": c["who_serves"],
                      "round_before": c["round_before"], "traction": c["traction"], "model": c["model"],
                      "model_type": model_type, "ai": _ai_role(c["ai"])})
    random.Random(7).shuffle(items)
    for i, it in enumerate(items, 1):
        it["alias"] = f"Company {i:02d}"
    return items


def heuristic_facts(it: dict) -> dict:
    tri = heuristics.triage({"name": "", "description": f"{it['what']}. {it['who']}"})
    tags = tri["tags"]
    tags["model_type"], tags["ai_role"] = it["model_type"], it["ai"]
    return {
        "one_line": it["what"], "kind": "app_platform", "tags": tags,
        "founders": [{"name": "founder", "background": it["founders"], "founder_type": heuristics.founder_type(it["founders"])}],
        "rounds": _round_from_text(it["round_before"], it["ref"]),
        "traction_facts": [] if it["traction"].lower().startswith(("not public", "n/d", "not disclosed")) else [{"fact": it["traction"]}],
        "installs": None, "released": None,
    }


def export_factsheet(settings) -> tuple[str, str]:
    """Write a blind fact sheet a fresh Claude chat can score, plus a separate answer key."""
    items = blind_facts()
    lines = ["# Score these 38 startups against the rubric", "",
             "Each company is described only by what was public at its funding round. Names and investors are hidden.",
             "Score every company on all 7 criteria using exactly one of the listed point levels. Use only the facts given;",
             "if a fact is missing, use the level for missing data (founder 5, traction 8, round timing 5, or 10 if the founder scores 15+).",
             "Reply with JSON only: a list of {\"alias\": \"Company 01\", \"criteria\": {\"founder\": 20, \"round_timing\": 15, \"who\": 15, ",
             "\"traction\": 12, \"new_category\": 5, \"model\": 10, \"ai\": 0}} for all 38 companies.", "", "## Rubric", "", rubric.as_text(), "", "## Companies", ""]
    for it in items:
        lines += [f"### {it['alias']} (as of {it['ref'].strftime('%B %Y')})",
                  f"- What it does: {it['what']}", f"- Founders: {it['founders']}", f"- Who it serves: {it['who']}",
                  f"- Round before this one: {it['round_before']}", f"- Traction at the time: {it['traction']}",
                  f"- Business model: {it['model']}", f"- AI role: {it['ai']}", ""]
    sheet = settings.data_dir / "blind_factsheet.md"
    key = settings.data_dir / "blind_answer_key.json"
    sheet.write_text("\n".join(lines), encoding="utf-8")
    key.write_text(json.dumps({it["alias"]: {"company": it["company"], "group": it["group"]} for it in items}, indent=2))
    return str(sheet), str(key)


def import_scores(settings, path: str) -> dict:
    """Read the fresh chat's JSON scores, join them to the answer key and write the results."""
    raw = json.loads(open(path, encoding="utf-8").read())
    key = json.loads((settings.data_dir / "blind_answer_key.json").read_text())
    from .score import finalize

    rows = []
    for r in raw:
        k = key.get(r["alias"])
        if not k:
            continue
        criteria, total = finalize([{"key": ck, "points": pv, "evidence": ""} for ck, pv in r["criteria"].items()])
        rows.append({"group": k["group"], "company": k["company"], "alias": r["alias"], "total": total,
                     "verdict": rubric.verdict(total), "criteria": {c["key"]: c["points"] for c in criteria}, "scorer": "fresh Claude chat"})
    return _summarise(settings, rows, "a fresh Claude chat, blind", {})


def _summarise(settings, rows: list[dict], scorer: str, usage: dict) -> dict:
    groups = []
    for label in ("Lightspeed deals 2024-26 (newest)", "Lightspeed deals 2016-23", "Control set (not Lightspeed)"):
        g = [r for r in rows if r["group"] == label]
        groups.append({"label": label, "n": len(g), "avg": sum(r["total"] for r in g) / max(len(g), 1),
                       "flagged": sum(1 for r in g if r["total"] >= rubric.load()["thresholds"]["match"])})
    out = {"day": today(), "scorer": scorer, "rubric_hash": rubric.load()["hash"], "groups": groups,
           "rows": sorted(rows, key=lambda r: (r["group"], -r["total"])), "usage": usage}
    path = settings.data_dir / "backtest_results.json"
    path.write_text(json.dumps(out, indent=2))
    for g in groups:
        print(f"{g['label']:36s} n={g['n']:2d}  average {g['avg']:5.1f}  scored 50+: {g['flagged']} of {g['n']}")
    print(f"scorer: {scorer}; written to {path}")
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Blind back-test of the rubric")
    p.add_argument("--no-llm", action="store_true", help="rule-based scorer (smoke test only)")
    p.add_argument("--export", action="store_true", help="write data/blind_factsheet.md for a fresh Claude chat to score")
    p.add_argument("--import-scores", metavar="FILE", help="JSON scores from that chat; writes data/backtest_results.json")
    args = p.parse_args(argv)
    settings = load()
    if args.export:
        sheet, key = export_factsheet(settings)
        print(f"Paste {sheet} into a fresh Claude chat. The answer key is in {key}; don't paste that.")
        return 0
    if args.import_scores:
        import_scores(settings, args.import_scores)
        return 0
    if args.no_llm:
        settings.anthropic_key = None
    llm = LLM(settings)
    items = blind_facts()
    results = {}
    if llm.enabled:
        system = system_prompt(include_deals=False)  # the deal list would give the answers away
        reqs = []
        for it in items:
            user = (f"Company facts (as of {it['ref'].isoformat()}; name and investors hidden):\n"
                    + json.dumps({k: it[k] for k in ("what", "founders", "who", "round_before", "traction", "model")})
                    + f"\nAI role: {it['ai']}. For nearest_deal, answer 'n/a'.")
            reqs.append({"custom_id": it["alias"].replace(" ", "_"), "model": settings.config["models"]["scorer"],
                         "system": system, "user": user, "schema": Score, "max_tokens": 1200})
        results = llm.many(reqs, fallback_limit=len(reqs))
    rows = []
    for it in items:
        res = results.get(it["alias"].replace(" ", "_"))
        if res is not None:
            criteria, total = finalize([c.model_dump() for c in res.criteria])
        else:
            h = heuristics.score(heuristic_facts(it), it["ref"])
            criteria, total = finalize(h["criteria"])
        rows.append({"group": it["group"], "company": it["company"], "alias": it["alias"], "total": total,
                     "verdict": rubric.verdict(total), "criteria": {c["key"]: c["points"] for c in criteria},
                     "scorer": settings.config["models"]["scorer"] if res is not None else "rules"})
    scorer = settings.config["models"]["scorer"] if llm.enabled else "rules"
    _summarise(settings, rows, scorer, llm.usage_report())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
