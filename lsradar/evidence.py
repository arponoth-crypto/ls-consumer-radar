"""Turns the newest Play reviews into evidence that isn't about size.

Investors care about retention, which isn't public. The closest public trace is
what reviewers say: do they describe regular use, name a result, or write at
length? Each share is reported with its sample size, because 100 reviews is a
small and self-selected sample."""
from __future__ import annotations

import re
from datetime import datetime

INDIC = re.compile(r"[\u0900-\u0DFF]")  # Devanagari through Sinhala: Hindi, Marathi, Bengali, Tamil, Telugu and more
HINGLISH = set("hai hain nahi nahin bahut bahot accha acha achha kya kaise mera meri mujhe aap apka aapka karo karna "
               "kar raha rahi hota hoti bhi sab paisa paise kuch isme iska yeh bhai jaldi sahi bekar bakwas dhanyavad "
               "shukriya wala wali liye".split())
HABIT = re.compile(
    r"(every ?day|everyday|\bdaily\b|\broz(ana)?\b|har din|regular(ly)?\b|\bhabit|\baddict|"
    r"(using|used|use) (it |this |this app |the app )?(for|since|from)|"
    r"\b\d+ ?(\+ ?)?(months?|years?|yrs?|mahine|saal)\b|रोज|हर दिन|महीने|साल से)", re.I)
OUTCOME = re.compile(
    r"(lost \d+ ?(kgs?|kilos?)|\d+ ?(kgs?|kilos?) (weight )?(loss|lost|kam)|weight (loss|lost|kam)|"
    r"(score|marks|sugar|bp|english|skin|sleep|health)[^.]{0,25}(improv|increas|better|badh|went up|normal|control)|"
    r"saved? (me )?(rs\.?|₹|inr|money|\d)|got (a |the |my )?(job|loan|refund|certificate)|cleared (my )?(exam|loan|debt)|"
    r"\blearn(ed|t)\b|seekh(a|i|e)\b|fay?da|फायदा|सीखा|वजन कम)", re.I)
PAYING = re.compile(r"(subscri|premium|\bpaid\b|₹|\brs\.? ?\d|\bplan\b|recharge|autopay|renew)", re.I)


def is_indian_language(text: str) -> bool:
    if len(INDIC.findall(text)) >= 4:
        return True
    return len(set(re.findall(r"[a-z]+", text.lower())) & HINGLISH) >= 2


def _parse(at) -> datetime | None:
    try:
        return datetime.fromisoformat(str(at).replace("Z", "+00:00")).replace(tzinfo=None)
    except (TypeError, ValueError):
        return None


def measure(reviews: list[dict]) -> dict | None:
    """reviews: dicts with score, content, at. None if there are too few to say anything."""
    texts = [(r.get("content") or "").strip() for r in reviews]
    n = len([t for t in texts if t])
    if n < 20:
        return None
    # Habit and outcome only count when the reviewer is happy: "used for 2 months, waste" is not retention.
    happy = [(r.get("content") or "") for r in reviews if (r.get("score") or 0) >= 4 and (r.get("content") or "").strip()]

    def share(hits: int) -> int:
        return round(100 * hits / n)

    times = sorted(t for t in (_parse(r.get("at")) for r in reviews) if t)
    pace = None
    if len(times) >= 20:
        days = max((times[-1] - times[0]).total_seconds() / 86400, 0.25)
        pace = round(len(times) / days, 1)
    return {
        "sample": n,
        "habit_pct": share(sum(bool(HABIT.search(t)) for t in happy)),
        "outcome_pct": share(sum(bool(OUTCOME.search(t)) for t in happy)),
        "paying_pct": share(sum(bool(PAYING.search(t)) for t in texts)),
        "long_pct": share(sum(len(t.split()) >= 20 for t in happy)),
        "indic_pct": share(sum(is_indian_language(t) for t in texts)),
        "reviews_per_day": pace,
    }
