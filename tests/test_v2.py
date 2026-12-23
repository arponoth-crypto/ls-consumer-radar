"""Tests for version 2: thesis fit, review evidence, exits, heat, ledger, lead time, founder watch."""
from datetime import date, datetime, timedelta

import pytest

from lsradar import db, evidence, founders, heat, leadtime, ledger, momentum, news, thesis
from lsradar.collectors import exits
from lsradar.heuristics import triage
from lsradar.site import upside

COMPANIES = ["Zepto", "Meesho", "CRED", "PhonePe", "Amazon Pay", "Flipkart", "Unacademy"]


def _rev(text, score=5, day=0):
    return {"score": score, "content": text, "at": (datetime(2026, 12, 1) + timedelta(days=day)).isoformat()}


def test_evidence_counts_only_happy_regular_use():
    revs = [_rev("I use it every day, very helpful", day=i) for i in range(10)]
    revs += [_rev("using for 2 months, total waste", score=1) for _ in range(10)]
    revs += [_rev("lost 5 kg with this") for _ in range(5)]
    ev = evidence.measure(revs)
    assert ev["sample"] == 25
    assert ev["habit_pct"] == 40   # the ten unhappy long-term users don't count as retention
    assert ev["outcome_pct"] == 20
    assert ev["reviews_per_day"] and ev["reviews_per_day"] < 5
    assert evidence.measure(revs[:10]) is None


def test_indian_language_detection():
    assert evidence.is_indian_language("रोज इस्तेमाल करता हूँ")
    assert evidence.is_indian_language("bahut accha app hai")
    assert not evidence.is_indian_language("very good app")


def test_thesis_rewards_ai_that_acts_and_skips_unknowns():
    tags = {"ai_role": "product", "audience": ["bharat"], "segments": ["health"]}
    text = "Your personal coach in Hindi. Talk to Tara, get a plan from Rs 99 a month. Book a blood test."
    s = thesis.score(tags, text, None)
    assert s["total"] >= 85
    assert s["coverage"] == 75  # habit and outcome can't be checked without reviews
    plain = thesis.score({"ai_role": "none", "audience": ["metro"], "segments": []}, "A photo editor", None)
    assert plain["total"] == 0
    horizontal = thesis.score({**tags, "segments": ["social"]}, "Ask anything. All-in-one AI for everyone.", None)
    assert horizontal["warnings"]
    assert not thesis.score(tags, "Ask it anything about your sugar", None)["warnings"]  # a health coach isn't a general assistant
    checked = thesis.score(tags, "A photo editor", None, {"does_the_job": [99, "phones the clinic"]})
    assert next(r for r in checked["rows"] if r["key"] == "does_the_job")["points"] == 15  # capped at the maximum


def test_exit_headlines():
    def c(t):
        return exits.classify(t, COMPANIES)

    assert c("Meesho AI head Debdoot Mukherjee steps down to start own venture") == ("Meesho", True)
    assert c("Amazon Pay India CEO Vikas Bansal quits to start his own venture") == ("Amazon Pay", True)
    # The two exits that preceded Lightspeed deals must be caught.
    assert c("Unacademy COO Vivek Sinha resigns") == ("Unacademy", False)
    assert c("Meesho reshuffles top deck as CXO for business moves on") == ("Meesho", False)
    for t in ["Anup Gupta to Exit Nexus Venture Partners After 16 Years", "Zepto exits cafe venture",
              "Credit head quits bank to start up", "Flipkart VP leaves to join Swiggy", "Meesho raises $50M"]:
        assert c(t) is None, t


def test_exits_collect_parses_google_news(monkeypatch):
    feed = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Unacademy COO Vivek Sinha resigns - YourStory</title><link>https://example.com/a</link><pubDate>Sat, 26 Aug 2023 10:00:00 GMT</pubDate></item>
<item><title>Unacademy COO Vivek Sinha Resigns - Mint</title><link>https://example.com/b</link></item>
<item><title>Zepto adds new city - Mint</title><link>https://example.com/c</link></item></channel></rss>"""

    class H:
        def get_text(self, url):
            assert "news.google.com/rss/search" in url
            return feed

    got = exits.collect(H(), {"companies": COMPANIES, "companies_per_query": 10})
    assert [(g["company"], g["publisher"], g["day"]) for g in got] == [("Unacademy", "YourStory", "2023-08-26")]


def test_feeder_funds_are_matched_as_words():
    assert news.feeders_in("Slikk raises $300K led by Better Capital", ["Better Capital", "Antler"]) == ["Better Capital"]
    assert news.feeders_in("Antlers Cafe raises money", ["Antler"]) == []


def _company(conn, cid, name, released=None):
    conn.execute("INSERT INTO companies(id, name, norm_name, first_seen, last_seen, released) VALUES (?,?,?,?,?,?)",
                 (cid, name, name.lower(), "2026-12-01", "2026-12-01", released))


def test_heat_ledger_and_momentum(tmp_path):
    conn = db.connect(tmp_path / "t.db")
    for i, rel in enumerate(["2026-11-01", "2026-10-01", "2026-09-01", "2026-03-01"], 1):
        _company(conn, i, f"App{i}", rel)
        conn.execute("INSERT INTO app_terms VALUES (?,?,?)", (i, "ai tutor hindi", "2026-12-01"))
    assert heat.table(conn, "2026-12-22")[0] | {} == {"term": "ai tutor hindi", "new": 3, "before": 1, "change": 2, "examples": ["App1", "App2", "App3"]}

    path = tmp_path / "ledger.csv"
    ledger.update(conn, path, "2026-12-22", [{"name": "App1", "total": 60, "thesis_total": 70, "momentum": "30"}])
    conn.execute("INSERT INTO funding_rounds(company_id, round, day, url, headline) VALUES (1,'Seed','2027-03-22','u','App1 raises')")
    rows = ledger.update(conn, path, "2027-03-23", [{"name": "App1", "total": 99}, {"name": "App2", "total": 50}])
    assert len(rows) == 2
    assert rows[0]["first_top10"] == "2026-12-22" and str(rows[0]["pattern"]) == "60"  # the first entry is never rewritten
    assert rows[0]["months_later"] == "3.0"

    db.add_signal(conn, 1, "play", "review_pace", 100, "2026-12-22")
    for d, day in ((date(2026, 12, 1), "2026-12-02"), (date(2026, 12, 15), "2026-12-16")):
        db.add_signal(conn, 1, "play", "app_updated", d.toordinal(), day)
    comps = momentum.components(conn, 1, "2026-12-22")
    assert comps["review_pace"] == 1.0
    assert comps["shipping_speed"] == 0.5


def test_install_growth_needs_two_weeks_and_rewards_doubling(tmp_path):
    conn = db.connect(tmp_path / "g.db")
    _company(conn, 1, "Fast", "2026-06-01")
    db.add_signal(conn, 1, "play", "installs_play", 100_000, "2026-12-01")
    db.add_signal(conn, 1, "play", "installs_play", 200_000, "2026-12-31")
    assert momentum.components(conn, 1, "2026-12-31", "2026-06-01")["install_growth"] == 1.0
    assert "install_growth" not in momentum.components(conn, 1, "2026-12-10", "2026-06-01")


def test_time_machine_speed_scale():
    from lsradar.timemachine import speed
    assert speed(10_000, "2026-01-01", "2026-04-11") == pytest.approx(33.3, abs=0.1)  # 100 a day
    assert speed(0, "2026-01-01", "2026-04-11") == 0


def test_leadtime_matches_the_published_claim():
    res = leadtime.run()
    assert (res["easy"], res["strict"], res["dated"]) == (7, 5, 10)
    by = {r["company"]: r for r in res["rows"]}
    assert by["Emversity"]["margin"] < 0 < by["SuperLiving"]["margin"]
    assert by["Sumosave"]["margin"] is None


def test_upside_counts_only_unknowns():
    crit = [{"points": 5, "max": 25, "evidence": "founder background not public"}, {"points": 6, "max": 15, "evidence": "metro mass market"}]
    assert upside(crit) == 20


def test_founder_watch_ignores_college():
    ref = date(2026, 12, 22)
    strong, _ = founders.score({"background": "VP Growth at Meesho, ex-Co-Founder, acquired by Demo", "building": "consumer app", "day": "2026-12-10"}, ref)
    a, _ = founders.score({"background": "Engineer at a bank", "day": "2026-01-01"}, ref)
    b, why = founders.score({"background": "Engineer at a bank, IIT Bombay, IIM Ahmedabad", "day": "2026-01-01"}, ref)
    assert strong == 100 and a == b


def test_ai_health_coach_is_ai_product():
    assert triage({"name": "X", "description": "An AI health coach for India"})["tags"]["ai_role"] == "product"
