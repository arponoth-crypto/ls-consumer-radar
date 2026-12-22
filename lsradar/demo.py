"""Demo mode: fictional companies served through fake HTTP and Play functions,
so the whole pipeline runs with no keys and no network. Every name here is made up."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from email.utils import format_datetime
from datetime import datetime, timezone
from typing import Callable

from .db import add_signal, days_before
from .normalize import find_company


def _apps(day: str) -> list[dict]:
    d = date.fromisoformat(day)

    def ago(days: int) -> str:
        return (d - timedelta(days=days)).isoformat()

    return [
        {"id": "demo.sikka", "name": "Sikka Saver (demo)", "dev": "Sikka Fintech Pvt Ltd", "addr": "Indore, Madhya Pradesh, India",
         "desc": "Save Rs 10 a day from your shop's UPI collections. Daily savings for kirana owners and small shopkeepers, in Hindi and Marathi.",
         "installs": 350_000, "installs_7": 250_000, "ratings": 9_200, "ratings_7": 6_000, "released": ago(240), "ios": "9100001",
         "rank": 61, "rank_7": None, "yt": 60_000,
         "web": "Founded by Ravi Menon, ex-VP Product at a large Indian payments app. Sikka Saver raised $1.2M in a pre-seed round led by Demo Micro Fund in " + (d - timedelta(days=120)).strftime("%B %Y") + ". The app has 300k users."},
        {"id": "demo.saathi", "name": "Saathi Voice (demo)", "dev": "Saathi Labs", "addr": "Bengaluru, Karnataka, India",
         "desc": "AI companion you can talk to in Hindi, Tamil and Bengali. Saathi calls older adults daily, reminds them of medicines and chats like family.",
         "installs": 1_200_000, "installs_7": 900_000, "ratings": 31_000, "ratings_7": 21_000, "released": ago(300), "ios": "9100002",
         "rank": 34, "rank_7": 88, "yt": 450_000,
         "web": "Co-founder Meera Shah, former head of growth at a large Indian audio app (scaled consumer company). Saathi Voice raised $2.5M in a seed round led by Demo Seed Partners in " + (d - timedelta(days=130)).strftime("%B %Y") + ". It crossed 1.2 million users and 90k paying users."},
        {"id": "demo.darzi", "name": "DarziNow (demo)", "dev": "DarziNow Services", "addr": "Bengaluru, Karnataka, India",
         "desc": "Tailoring and alterations at your doorstep in 60 minutes. Book a tailor at home in Bengaluru.",
         "installs": 80_000, "installs_7": 60_000, "ratings": 1_400, "ratings_7": 1_100, "released": ago(150), "ios": None,
         "rank": None, "rank_7": None, "yt": 0,
         "web": "Founded by Arjun Rao, ex-operations manager at a home services company. DarziNow raised $600k in a pre-seed round led by Demo Angels in " + (d - timedelta(days=200)).strftime("%B %Y") + "."},
        {"id": "demo.padho", "name": "PadhoReels (demo)", "dev": "PadhoReels Edtech", "addr": "Patna, Bihar, India",
         "desc": "Exam prep in 60-second videos in Hindi and Bhojpuri. Learn for government jobs exams with short reels.",
         "installs": 400_000, "installs_7": 380_000, "ratings": 12_000, "ratings_7": 11_500, "released": ago(500), "ios": None,
         "rank": None, "rank_7": None, "yt": 15_000,
         "web": "Founded by Sanjay Kumar, a first-time founder who built it in college."},
        {"id": "demo.kurta", "name": "Kurta Kraft (demo)", "dev": "Kurta Kraft Apparel", "addr": "Jaipur, Rajasthan, India",
         "desc": "Our brand of handcrafted kurtas and ethnic wear. Shop our collection.",
         "installs": 150_000, "installs_7": 140_000, "ratings": 3_000, "ratings_7": 2_900, "released": ago(700), "ios": None,
         "rank": None, "rank_7": None, "yt": 0, "web": ""},
        {"id": "demo.zipvet", "name": "ZipVet (demo)", "dev": "ZipVet Health", "addr": "Pune, Maharashtra, India",
         "desc": "A vet at your home in 30 minutes. Pet health checkups, vaccines and care delivered to your door in Pune.",
         "installs": 45_000, "installs_7": 30_000, "ratings": 900, "ratings_7": 600, "released": ago(120), "ios": None,
         "rank": None, "rank_7": None, "yt": 5_000,
         "web": "Founded by Kavya Iyer, former investor at a venture fund. ZipVet raised $1.5M in a seed round led by Demo Ventures in " + (d - timedelta(days=95)).strftime("%B %Y") + "."},
        {"id": "demo.rozgar", "name": "RozgarLive (demo)", "dev": "RozgarLive Technologies", "addr": "Lucknow, Uttar Pradesh, India",
         "desc": "Find delivery, driver and factory jobs near you. Jobs app in Hindi, Bhojpuri and Odia for workers in small towns.",
         "installs": 600_000, "installs_7": 480_000, "ratings": 15_000, "ratings_7": 11_000, "released": ago(330), "ios": None,
         "rank": None, "rank_7": None, "yt": 200_000,
         "web": "Founded by Vikram Singh, whose previous startup was acquired by a large logistics company. RozgarLive raised $1M in a pre-seed round led by Demo Bharat Fund in " + (d - timedelta(days=180)).strftime("%B %Y") + "."},
        {"id": "demo.pixel", "name": "PixelPets Battle (demo)", "dev": "Pixel Games Pte Ltd", "addr": "Singapore",
         "desc": "Collect pets and battle friends in this arcade game.", "category": "Game Arcade",
         "installs": 5_000_000, "installs_7": 4_500_000, "ratings": 80_000, "ratings_7": 70_000, "released": ago(200), "ios": "9100008",
         "rank": 12, "rank_7": 20, "yt": 0, "web": ""},
        {"id": "demo.megamart", "name": "MegaMart Groceries (demo)", "dev": "Large Retail Group Ltd", "addr": "Mumbai, Maharashtra, India",
         "desc": "Groceries delivered. India's biggest grocery app.",
         "installs": 100_000_000, "installs_7": 100_000_000, "ratings": 2_000_000, "ratings_7": 1_990_000, "released": ago(3000), "ios": "9100009",
         "rank": 5, "rank_7": 4, "yt": 0, "web": ""},
        {"id": "demo.kitty", "name": "Kitty Credit (demo)", "dev": "Kitty Finance", "addr": "Gurugram, Haryana, India",
         "desc": "Improve your credit score with an AI coach. Built for Gen Z and college students getting their first card.",
         "installs": 250_000, "installs_7": 200_000, "ratings": 5_000, "ratings_7": 4_000, "released": ago(270), "ios": None,
         "rank": None, "rank_7": None, "yt": 30_000, "web": ""},
    ]


def _reviews(app_id: str, n: int = 30) -> list[dict]:
    base = [
        (5, "Very helpful, I use it every day"), (4, "Good app, simple to use"), (5, "Love the daily reminders"),
        (3, "Okay but slow sometimes"), (5, "Worth the subscription price"), (2, "App crash after update"),
    ]
    out = []
    for i in range(n):
        s, t = base[i % len(base)]
        if app_id == "demo.padho" and i % 3 == 0:
            s, t = 5, "nice app"
        if app_id == "demo.kitty" and i % 4 == 0:
            s, t = 1, "Money deducted twice and no refund yet"
        out.append({"reviewId": f"{app_id}-{i}", "score": s, "content": t, "at": datetime(2026, 12, 1, tzinfo=timezone.utc)})
    return out


@dataclass
class Fixtures:
    http: object
    search: Callable
    app: Callable
    reviews: Callable
    seed_history: Callable


class DemoHttp:
    def __init__(self, apps: list[dict], day: str):
        self.apps, self.day = apps, day

    def get_json(self, url: str, params: dict | None = None, **kw):
        params = params or {}
        if "topfreeapplications" in url:
            by_rank = {a["rank"]: a for a in self.apps if a["rank"]}
            fill = {"im:name": {"label": ""}, "id": {}}  # empty places keep the demo ranks true
            return {"feed": {"entry": [
                {"im:name": {"label": by_rank[r]["name"]}, "im:artist": {"label": by_rank[r]["dev"]},
                 "id": {"attributes": {"im:id": by_rank[r]["ios"]}}, "im:releaseDate": {"label": by_rank[r]["released"]}} if r in by_rank else fill
                for r in range(1, 101)]}}
        if "itunes.apple.com/search" in url:
            return {"results": []}
        if "itunes.apple.com/lookup" in url:
            ids = set(params.get("id", "").split(","))
            return {"results": [{"trackId": int(a["ios"]), "description": a["desc"], "primaryGenreName": a.get("category", "Lifestyle"),
                                 "userRatingCount": a["ratings"] // 10} for a in self.apps if a["ios"] in ids]}
        if "youtube/v3/search" in url:
            q = params.get("q", "").lower()
            hits = [a for a in self.apps if a["yt"] and a["name"].split(" (")[0].lower() in q]
            return {"items": [{"id": {"videoId": a["id"]}, "snippet": {"title": f"{a['name'].split(' (')[0]} app review"}} for a in hits]}
        if "youtube/v3/videos" in url:
            ids = params.get("id", "").split(",")
            return {"items": [{"id": a["id"], "statistics": {"viewCount": str(a["yt"])}, "snippet": {"title": f"{a['name'].split(' (')[0]} app review"}}
                              for a in self.apps if a["id"] in ids]}
        raise ValueError(f"demo has no fixture for {url}")

    def post_json(self, url: str, json: dict | None = None, **kw):
        q = (json or {}).get("query", "").lower()
        hits = [a for a in self.apps if a["web"] and a["name"].split(" (")[0].lower() in q]
        return {"results": [{"title": a["name"], "url": f"https://example.com/demo/{a['id']}", "content": a["web"]} for a in hits]}

    def get_text(self, url: str, **kw) -> str:
        d = date.fromisoformat(self.day)
        pub = format_datetime(datetime(d.year, d.month, d.day, tzinfo=timezone.utc) - timedelta(days=95))
        if "inc42" in url:
            return f"""<?xml version="1.0"?><rss version="2.0"><channel><title>demo</title>
<item><title>Pet care startup ZipVet (demo) raises $1.5 Mn in seed round led by Demo Ventures</title>
<link>https://example.com/demo/news/zipvet</link><pubDate>{pub}</pubDate><description>Demo item.</description></item>
<item><title>Why demo markets matter</title><link>https://example.com/demo/news/opinion</link><pubDate>{pub}</pubDate></item>
</channel></rss>"""
        return """<?xml version="1.0"?><rss version="2.0"><channel><title>demo</title></channel></rss>"""


def install(settings, day: str) -> Fixtures:
    apps = _apps(day)
    by_id = {a["id"]: a for a in apps}
    settings.youtube_key = settings.youtube_key or "demo"
    settings.tavily_key = settings.tavily_key or "demo"
    settings.config["use_batch"] = False

    def search(term, n_hits=30, lang="en", country="in"):
        if term != settings.source("play")["search_terms"][0]:
            return []
        return [{"appId": a["id"], "title": a["name"], "developer": a["dev"], "description": a["desc"],
                 "genre": a.get("category", "Lifestyle"), "installs": f"{a['installs']:,}+"} for a in apps]

    def app(app_id, lang="en", country="in"):
        a = by_id[app_id]
        return {"title": a["name"], "developer": a["dev"], "developerAddress": a["addr"], "description": a["desc"],
                "genre": a.get("category", "Lifestyle"), "released": date.fromisoformat(a["released"]).strftime("%b %d, %Y"),
                "realInstalls": a["installs"], "minInstalls": a["installs"], "installs": f"{a['installs']:,}+",
                "ratings": a["ratings"], "score": 4.2, "developerWebsite": f"https://example.com/{app_id}"}

    def reviews(app_id, lang="en", country="in", count=100):
        return _reviews(app_id, min(count, 30)), None

    def seed_history(conn, run_day: str):
        """Signals from a week ago, so momentum has something to compare against."""
        week = days_before(run_day, 7)
        for a in apps:
            cid = find_company(conn, a["name"], a["dev"], play_id=a["id"])
            if cid is None:
                continue
            add_signal(conn, cid, "play", "install_band", a["installs_7"], week)
            add_signal(conn, cid, "play", "rating_count_play", a["ratings_7"], week)
            if a["rank_7"]:
                add_signal(conn, cid, "apple", "chart_rank", a["rank_7"], week)
        conn.commit()

    return Fixtures(http=DemoHttp(apps, day), search=search, app=app, reviews=reviews, seed_history=seed_history)
