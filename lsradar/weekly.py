"""The Monday check: which companies on the saved list suddenly have users?

    python -m lsradar.weekly baseline   # build the saved list from the full app counts (once a month)
    python -m lsradar.weekly check      # read the same apps again and list the ones that jumped

The full count is slow and only needs doing once a month. This is the quick part: re-read download and
rating numbers for every app on the list, compare them with the last reading, and flag the ones growing
far faster than their own usual pace. Only flagged companies get looked up in the company register and
scored, which is also how an older company shows up (Trackk was four years old when it took off)."""
from __future__ import annotations

import csv
import gzip
import json
import re
import sys
from datetime import date

from .settings import ROOT

DATA = ROOT / "data"
CONSUMER = set("""Education Lifestyle Finance Shopping Health&Fitness Travel Food&Drink SocialNetworking Medical Entertainment Sports
Photo&Video Book Music Travel&Local Social House&Home Communication Events Books&Reference Music&Audio Dating Beauty Art&Design
Photography VideoPlayers&Editors Parenting""".split())
FIELDS = ["store", "id", "name", "seller", "released", "genre", "count"]
MIN_GAIN = {"ios": 25, "play": 3000}  # new ratings on the App Store, new installs on Google Play
TIMES = 3                             # growing at least this many times faster than the app's own average
INDIA = re.compile(r"india|\b[1-8]\d{5}\b|maharashtra|karnataka|delhi|gujarat|tamil nadu|telangana|haryana|uttar pradesh|rajasthan|kerala|punjab|bengal", re.I)
CUTS = (
    ("loans and banks", re.compile(r"\bloans?\b|lending|nbfc|credit line|microfinance|demat|stock ?brok", re.I)),
    ("reward apps", re.compile(r"earn (real )?(cash|money|coins)|spin (to|&)|scratch card|lottery|rummy|teen ?patti|betting|redeem code", re.I)),
    ("stranger video chat", re.compile(r"(random|live) video (chat|call)|chat with strangers", re.I)),
    ("staff and trade apps", re.compile(r"for (our )?(employees|distributors|dealers|retailers|delivery partners|agents|vendors)|\b(partner|driver|vendor|seller) app\b|\berp\b|\bcrm\b", re.I)),
    ("coaching centres", re.compile(r"\b(classes|academy|coaching|vidyalaya|public school)\b", re.I)),
)


def cut(name: str, seller: str, text: str) -> str:
    """Why an app is left off the list, or an empty string."""
    blob = f"{name} {seller} {text[:300]}"
    return next((why for why, rx in CUTS if rx.search(blob)), "")


def _day(text: str) -> str:
    from datetime import datetime

    for form in ("%b %d, %Y", "%d %b %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text or "", form).date().isoformat()
        except ValueError:
            pass
    return ""


def master(data=DATA) -> tuple[list[dict], dict]:
    """Every consumer app by an Indian company, from the full counts, minus what is surely not it."""
    out, dropped = [], {}

    def add(row, text):
        why = "other kinds of app" if (row["genre"] or "").replace(" ", "") not in CONSUMER else cut(row["name"], row["seller"], text)
        if why:
            dropped[why] = dropped.get(why, 0) + 1
        else:
            out.append(row)

    for path in sorted(data.glob("app_census*.csv.gz")):
        for r in csv.DictReader(gzip.open(path, "rt", encoding="utf-8")):
            add({"store": "ios", "id": r["id"], "name": r["name"], "seller": r["seller"], "released": r["released"][:10], "genre": r["genre"],
                 "count": int(float(r["ratings"] or 0))}, r["description"])
    seen = set()
    for path in sorted(data.glob("play_census*.csv.gz")):
        for r in csv.DictReader(gzip.open(path, "rt", encoding="utf-8")):
            installs, ratings = int(float(r["installs"] or 0)), int(float(r["ratings"] or 0))
            if r["package"] in seen or not INDIA.search(r["address"]) or (installs < 3000 and ratings < 50):
                continue
            seen.add(r["package"])
            add({"store": "play", "id": r["package"], "name": r["name"], "seller": r["developer"], "released": _day(r["released"]), "genre": r["genre"],
                 "count": installs}, r["description"])
    return out, dropped


def write(rows: list[dict], day: str, data=DATA):
    (data / "weekly").mkdir(exist_ok=True)
    path = data / "weekly" / f"{day}.csv.gz"
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    return path


def read(path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [{**r, "count": int(r["count"])} for r in csv.DictReader(f)]


def readings(data=DATA) -> list:
    return sorted((data / "weekly").glob("20*.csv.gz"))


def movers(before: list[dict], after: list[dict], day0: str, day1: str) -> list[dict]:
    """Apps whose growth since the last reading is far above their own average since launch."""
    days = max((date.fromisoformat(day1) - date.fromisoformat(day0)).days, 1)
    old = {(r["store"], r["id"]): r for r in before}
    out = []
    for r in after:
        o = old.get((r["store"], r["id"]))
        if o is None:
            continue
        gain = r["count"] - o["count"]
        if gain < MIN_GAIN[r["store"]]:
            continue
        born = date.fromisoformat(o["released"]) if o["released"] else None
        weeks = max((date.fromisoformat(day0) - born).days / 7, 4) if born else 52
        usual, pace = max(o["count"] / weeks, 1), gain * 7 / days
        if pace >= TIMES * usual:
            out.append({**r, "before": o["count"], "gain": gain, "times": round(pace / usual, 1),
                        "older": bool(born and born.year < 2023)})
    return sorted(out, key=lambda r: -r["times"])


def refresh(rows: list[dict]) -> list[dict]:
    """Read today's numbers for every app on the list. Apple allows 200 apps a call, Google one page at a time."""
    from .appcensus import lookup
    from .playlist import details

    apple, _, _ = lookup([int(r["id"]) for r in rows if r["store"] == "ios"])
    now = {("ios", str(a["id"])): a["ratings"] for a in apple}
    now |= {("play", a["package"]): a["installs"] for a in details([r["id"] for r in rows if r["store"] == "play"], budget=3 * 3600)}
    return [{**r, "count": int(now[(r["store"], str(r["id"]))])} for r in rows if (r["store"], str(r["id"])) in now]


def page(data=DATA, docs=None) -> None:
    """docs/weekly.html, from the saved readings alone, so it can be rebuilt without going online."""
    from .site import env

    files = readings(data)
    if not files:
        return
    latest = read(files[-1])
    days = [p.name[:10] for p in files]
    found = movers(read(files[-2]), latest, days[-2], days[-1]) if len(files) > 1 else []
    info = data / "weekly" / "list.json"
    out = (docs or ROOT / "docs") / "weekly.html"
    out.write_text(env.get_template("weekly.html").render(
        root="", demo=False, day=days[-1], days=days, movers=found[:60], n_movers=len(found), n=len(latest),
        ios=sum(r["store"] == "ios" for r in latest), play=sum(r["store"] == "play" for r in latest),
        info=json.loads(info.read_text(encoding="utf-8")) if info.exists() else {}), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    what = (argv or sys.argv[1:] or ["check"])[0]
    today = date.today().isoformat()
    if what == "baseline":
        rows, dropped = master()
        counts = [json.loads(p.read_text(encoding="utf-8"))["day"] for p in DATA.glob("app_census*.json")]
        write(rows, max(counts, default=today))
        (DATA / "weekly" / "list.json").write_text(json.dumps({"built": max(counts, default=today), "kept": len(rows), "dropped": dropped}, indent=1), encoding="utf-8")
        print(len(rows), dropped)
    elif what == "check":
        files = readings()
        rows = read(files[-1])
        fresh = refresh(rows)
        if len(fresh) < 0.8 * len(rows):  # a store refused us; a half-read list would look like a crash in every app
            print(f"only {len(fresh)} of {len(rows)} read, keeping the last reading")
            return 1
        write(fresh, today)
        print(len(fresh), "read;", len(movers(rows, fresh, files[-1].name[:10], today)), "jumped")
    page()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
