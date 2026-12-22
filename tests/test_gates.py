"""The checks added after the first live run put a British theory-test app on the board."""
import sqlite3

from lsradar import db, gates, triage
from lsradar.collectors import exits, funding
from lsradar.heuristics import stage_from_round
from lsradar.heuristics import triage as rules
from lsradar.news import heuristic_extract
from lsradar.settings import load


def test_origin():
    assert gates.origin("KNOT", "Block Pool Technologies Private Limited", None, "HSR Layout, Bengaluru, Karnataka 560102, India", "")[0] is True
    assert gates.origin("Learn Hindi", "Pronunciator", None, "Jackson, WY 83001, United States", "Speak Hindi with Indian families")[0] is False
    assert gates.origin("Disha", "CURELINK PRIVATE LIMITED", None, None, "")[0] is True
    assert gates.origin("X", "Foo (Private) Limited", None, None, "")[0] is None
    assert gates.origin("Procreate Pocket", "Savage Interactive Pty Ltd", "https://procreate.com", None, "Paint anywhere")[0] is None


def test_not_a_startup():
    f = gates.not_a_startup
    assert f("FD Calculator", "Foo Labs", "https://foo.in", None)
    assert f("Axis Max life Insurance", "AXIS MAX LIFE INSURANCE LIMITED", "https://axis.com", None)
    assert f("Hindi Quest", "ExamPrep Hub", "https://someone.github.io/me", None)
    assert f("Snabbit: House Help in 10 min", "Maestroedge Solutions Private Limited", "https://www.snabbit.com/", None) is None


def _row(**kw):
    base = dict(name="A", developer="A Pvt Ltd", website="https://a.in", developer_address="Pune, India", description="", category="Health",
                released="2026-01-01", play_id="a", ios_id=None, details_day="2026-12-22")
    return {**base, **kw}


def test_age_limit_is_lifted_by_a_fresh_early_round():
    assert gates.check(_row(), "2026-12-22", 48)[0]
    old = _row(released="2015-01-01")
    assert gates.check(old, "2026-12-22", 48) == (False, "app older than 4 years")
    assert gates.check(old, "2026-12-22", 48, funded_early=True)[0]
    assert gates.check(_row(released=None, details_day=None), "2026-12-22", 48) == (False, "app page not read yet")


def test_funding_headlines_from_the_first_live_run():
    h = heuristic_extract
    assert not h({"title": "BharatPe Secures RBI Approval For In-Store And Online Payment Aggregation"})["is_funding_round"]
    assert h({"title": "[Update] Exclusive: Traya Raises ₹500 Cr From Verlinvest"})["company"] == "Traya"
    z = h({"title": "Healthcare startup Zoomedo raises pre-seed round led by Utkarsh Classes founders"})
    assert (z["company"], z["round"], z["what_it_does"]) == ("Zoomedo", "pre-seed", "Healthcare startup")
    assert h({"title": "Bengaluru-based fintech startup Foo raises Rs 8 Cr in seed round"})["company"] == "Foo"
    assert not h({"title": "Indian startups raised $300 Mn this week"})["is_funding_round"]


def test_news_only_companies_need_consumer_words_and_an_early_round():
    def t(title, rnd=None, usd=None):
        return rules({"name": "X", "funding_news": title, "funding_round": rnd, "funding_usd": usd})

    assert t("InCore Semiconductors raises Series A round", "Series A")["is_consumer"] is False
    assert t("Healthcare startup Zoomedo raises pre-seed round", "pre-seed") | {} and t("Healthcare startup Zoomedo raises pre-seed round", "pre-seed")["is_consumer"]
    assert t("Plutas.ai raises Rs 12.5 Cr in seed round", "seed")["is_consumer"] is None
    assert t("Pet care brand Nootie raises Rs 11 Cr")["kind"] == "d2c_brand"
    assert stage_from_round({"funding_round": "Series B", "funding_usd": 17e6}) == "later"
    assert stage_from_round({"funding_round": None, "funding_usd": 1e6}) == "seed"


def test_forty_papers_on_one_resignation_become_one_entry():
    f = [{"title": t, "company": "Amazon Pay", "publisher": "p", "day": d, "url": t, "starting_up": s} for t, d, s in [
        ("Amazon Pay India CEO Vikas Bansal resigns", "2026-12-17", False),
        ("Vikas Bansal Steps Down as Amazon Pay India CEO After 10 Years", "2026-12-17", False),
        ("Amazon Pay CEO quits", "2026-12-17", False),
        ("Amazon Pay India CEO Vikas Bansal quits to start his own venture", "2026-12-18", True)]]
    f.append({"title": "Swiggy Marketing Director Arjun Ravisanker steps down", "company": "Swiggy", "publisher": "p", "day": "2026-12-12",
              "url": "s", "starting_up": False})
    g = exits.group(f)
    assert [(x["company"], x["outlets"], x["starting_up"]) for x in g] == [("Amazon Pay", 4, True), ("Swiggy", 1, False)]
    assert "own venture" in g[0]["title"] and g[0]["day"] == "2026-12-17"


def test_news_search_keeps_only_press_that_covers_india():
    feed = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Foo raises $1 Mn in seed round - Entrackr</title><link>a</link></item>
<item><title>Bar raises $1 Mn in seed round - Some Texas Research Blog</title><link>b</link></item></channel></rss>"""

    class H:
        def get_text(self, url):
            return feed

    got = funding.collect(H(), {"feeds": [], "keywords": ["raises"], "news_searches": ["x"], "feeder_funds": []})
    assert [g["title"] for g in got] == ["Foo raises $1 Mn in seed round"]


def test_first_run_data_is_dropped_once(tmp_path):
    p = tmp_path / "old.db"
    c = sqlite3.connect(p)
    c.executescript("CREATE TABLE companies(id INTEGER PRIMARY KEY, name TEXT, norm_name TEXT, first_seen TEXT, last_seen TEXT, play_id TEXT, "
                    "ios_id TEXT, developer TEXT, website TEXT, description TEXT, category TEXT, released TEXT, developer_address TEXT, "
                    "triage_json TEXT, triage_hash TEXT, excluded_reason TEXT, is_ls_portfolio INTEGER);"
                    "CREATE TABLE exits(title TEXT PRIMARY KEY, company TEXT, publisher TEXT, day TEXT, url TEXT, starting_up INTEGER, found TEXT);")
    c.close()
    conn = db.connect(p)
    assert {"details_day", "gate_reason"} <= {r["name"] for r in conn.execute("PRAGMA table_info(companies)")}
    conn.execute("INSERT INTO exits(title, company, outlets, found) VALUES ('a','b',3,'d')")
    conn.commit()
    conn.close()
    assert db.connect(p).execute("SELECT COUNT(*) FROM exits").fetchone()[0] == 1  # only ever wiped once


def test_little_use_after_six_months_and_jewellers():
    assert gates.check(_row(), "2026-12-22", 48, installs=900) == (False, "little use after 6 months")
    assert gates.check(_row(released="2026-10-01"), "2026-12-22", 48, installs=90)[0]
    assert gates.not_a_startup("GRT InstaGold", "GRT", "https://grt.com", None, "Visit our jewellery showroom")


def test_board_spread_and_names():
    from lsradar.site import short_name, spread
    ranked = [{"space": "astrology", "n": i} for i in range(5)] + [{"space": "health", "n": 9}]
    assert [c["n"] for c in spread(ranked, 10, 2)] == [0, 1, 9]
    assert short_name("KNOT: 60 Mins Fashion Delivery") == "KNOT" and short_name("Ella | The Most Human AI") == "Ella"


def test_apps_that_teach_ai_are_not_ai_products():
    assert rules({"name": "AI Hindi: AI Seekho Hindi Me", "description": "Learn AI tools with an AI powered course", "category": "Education"})["tags"]["ai_role"] == "none"


def test_exclusions_are_cleared_when_the_rules_change():
    conn = db.connect(":memory:")
    conn.execute("INSERT INTO companies(name, norm_name, developer, first_seen, last_seen, excluded_reason) VALUES ('Foo','foo','Foo Labs','2026-12-01','2026-12-01','old rule')")
    s = load()
    s.anthropic_key = None

    class L:
        enabled = False

    triage.run(conn, s, L(), "2026-12-22")
    assert conn.execute("SELECT excluded_reason FROM companies").fetchone()[0] is None


def test_rivals_of_the_portfolio():
    from lsradar import conflicts

    def rival(name, line=""):
        c = conflicts.find(name, line)
        return c and c["company"]

    assert rival("Disha: AI Health Coach") == "SuperLiving"
    assert rival("KNOT: 60 Mins Fashion Delivery") == "Slikk"
    assert rival("FixMyScore : Credit Score App") == "Oolka"
    assert rival("Pyllar Money : Daily Savings") == "Bachatt"
    assert rival("MyNaksh: AI Astrology & Kundli") is None
    assert rival("astit.ai", "AI companion that helps ageing parents in India with scams, healthcare and tech") is None


def test_tags_match_words_not_letters_inside_words():
    from lsradar.heuristics import segments
    assert segments("Rival", "Compete with friends in a category") == ["social"]
    assert segments("AstroLokal", "Talk to verified astrologers")[0] == "astrology"
    assert segments("PowerUp Money: Mutual Funds", "Advice on mutual funds")[0] == "investing"


def test_investors_are_split_and_trimmed():
    from lsradar.news import investors_in
    assert investors_in("Rs 12.5 crore from Shepherd's Hill to bring cooperative banks onto UPI") == ["Shepherd's Hill"]
    assert investors_in("$1.3 Mn led by 3one4 Capital, Antler and Stellaris Venture Partners") == ["3one4 Capital", "Antler", "Stellaris Venture Partners"]


def test_no_past_deal_is_named_without_a_shared_space():
    from lsradar import similarity
    from lsradar.deals import lightspeed_deals
    snabbit = next(d for d in lightspeed_deals() if d["company"] == "Snabbit")
    assert similarity.shares_space({"segments": ["home_services"]}, snabbit)
    assert not similarity.shares_space({"segments": ["astrology", "learning"]}, snabbit)
