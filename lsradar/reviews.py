"""Step 7: a short note from the newest Play reviews: who pays, why people come
back, and red flags."""
from __future__ import annotations

import json
import logging
import re
from collections import Counter

from .schemas import ReviewNote

log = logging.getLogger(__name__)

SYSTEM = """You read app reviews for an investor deciding whether to look closer at a startup.
From the reviews given, report:
- who_pays: what people pay for (subscriptions, orders, premium features, fees), or "no sign of paying users".
- why_return: why people keep using it, in one or two lines.
- red_flags: money or refund complaints, scams, crashes, poor service, or suspicious bursts of
  near-identical five-star reviews. Give each a count out of the sample and a short quote under 15 words.
Use only the reviews. Reviews may be in Hindi or other languages; read them all."""


def burst_flag(reviews: list[dict]) -> dict | None:
    """Flag when many five-star reviews are short and identical."""
    short = [re.sub(r"\W+", " ", (r["content"] or "").lower()).strip() for r in reviews
             if r["score"] == 5 and len((r["content"] or "").split()) <= 4]
    if not short:
        return None
    text, n = Counter(short).most_common(1)[0]
    if n >= max(8, len(reviews) // 5):  # short praise like 'nice app' is common, so the bar is high
        return {"flag": "Possible review burst: many identical short five-star reviews", "count": n, "quote": text[:60]}
    return None


def heuristic_note(reviews: list[dict]) -> dict:
    texts = [(r["content"] or "").lower() for r in reviews]
    # Complaints only count from unhappy reviewers: "no crashes at all" is praise.
    unhappy = [(r["content"] or "") for r in reviews if (r["score"] or 0) <= 3]

    def count(pattern: str) -> int:
        return sum(1 for t in texts if re.search(pattern, t))

    pay = count(r"(subscri|premium|paid|price|expensive|charge|plan|order)")
    flags = []
    for label, pat in [("Money or refund complaints", r"\b(refund|money|deducted|scam|fraud|cheat)"),
                       ("Crashes or bugs", r"\b(crash\w*|bugs?|not working|errors?|hangs?|hanging)\b")]:
        hits = [t for t in unhappy if re.search(pat, t, re.I)]
        n = len(hits)
        if n:
            q = hits[0]
            flags.append({"flag": label, "count": n, "quote": " ".join(q.split()[:12])})
    return {
        "who_pays": f"{pay} of {len(reviews)} reviews mention paying, plans or prices" if pay else "no sign of paying users",
        "why_return": f"{count(r'(daily|every day|habit|love|helpful|useful|best)')} of {len(reviews)} reviews call it helpful or say they use it often",
        "red_flags": flags, "sample_size": len(reviews),
    }


def run(conn, settings, llm, company_ids: list[int], day: str) -> int:
    done = 0
    reqs, samples = [], {}
    for cid in company_ids:
        rows = conn.execute("SELECT score, content FROM reviews WHERE company_id=? ORDER BY at DESC LIMIT 100", (cid,)).fetchall()
        reviews = [dict(r) for r in rows]
        if len(reviews) < 5:
            continue
        samples[cid] = reviews
        reqs.append({"custom_id": f"r{cid}", "model": settings.config["models"]["cheap"], "system": SYSTEM,
                     "user": json.dumps([{"stars": r["score"], "text": r["content"]} for r in reviews], ensure_ascii=False),
                     "schema": ReviewNote, "max_tokens": 700})
    results = llm.many(reqs, fallback_limit=len(reqs)) if llm.enabled else {}
    for cid, reviews in samples.items():
        res = results.get(f"r{cid}")
        note = res.model_dump() if res is not None else heuristic_note(reviews)
        note["sample_size"] = len(reviews)
        bf = burst_flag(reviews)
        if bf:
            note["red_flags"] = [bf] + note.get("red_flags", [])
        conn.execute("INSERT INTO review_notes(company_id, day, note_json) VALUES (?,?,?) "
                     "ON CONFLICT(company_id, day) DO UPDATE SET note_json=excluded.note_json", (cid, day, json.dumps(note)))
        done += 1
    return done
