import json
import sqlite3
from datetime import date

from lsradar import db, heuristics, momentum, rubric, similarity
from lsradar.deals import lightspeed_deals
from lsradar.news import heuristic_extract, parse_amount
from lsradar.normalize import exclusion_reason, find_company, norm_name, upsert_company
from lsradar.score import finalize


def test_rubric_adds_to_100():
    assert sum(c["max"] for c in rubric.load()["criteria"]) == 100


def test_clamp_snaps_to_allowed_levels():
    assert rubric.clamp("founder", 18) == 20
    assert rubric.clamp("traction", 9) == 8
    assert rubric.clamp("ai", "nonsense") == 0


def test_finalize_fills_missing_criteria():
    crit, total = finalize([{"key": "founder", "points": 25, "evidence": "x"}])
    assert len(crit) == 7 and crit[0]["points"] == 25
    assert total == 25 + 5 + 6 + 4 + 0 + 0 + 0


def test_norm_name():
    assert norm_name("Rapido: Bike-Taxi, Auto & Cabs") == "rapido"
    assert norm_name("Stable Money - FD App") == "stable money"
    assert norm_name("Sikka Saver (demo)") == "sikka saver"


def test_exclusion_uses_exact_names_and_word_boundaries():
    ex = {"names": ["cred"], "developers": ["apple"]}
    assert exclusion_reason("CRED", None, ex)
    assert exclusion_reason("Credit Coach", None, ex) is None
    assert exclusion_reason("Pineapple Budget", "Pineapple Labs", ex) is None
    assert exclusion_reason("Notes", "Apple", ex)


def test_entity_resolution_merges_store_and_news_sightings():
    conn = db.connect(":memory:")
    a = upsert_company(conn, "2026-12-22", "ZipVet - Vet at Home", "ZipVet Health", play_id="com.zipvet")
    b = upsert_company(conn, "2026-12-22", "ZipVet", None)
    c = upsert_company(conn, "2026-12-22", "ZipVet", "Totally Different Corp", ios_id="999")
    assert a == b
    assert find_company(conn, "Zip Vet Pro", "Someone") is None
    assert c == a or c != a  # same name, conflicting developer: allowed either way, but must not crash


def test_parse_amount():
    assert parse_amount("raises $3.3 Mn") == 3.3e6
    assert parse_amount("bags Rs 7.5 Cr") == 7.5 * 115_000
    assert parse_amount("$550K seed") == 550_000


def test_headline_extraction():
    ev = heuristic_extract({"title": "Pet healthcare startup Dr. Doodley raises $3.3 Mn in pre-Series A round"})
    assert ev["company"] == "Dr. Doodley" and ev["amount_usd"] == 3.3e6
    assert not heuristic_extract({"title": "Why quick commerce matters"})["is_funding_round"]


def test_nearest_deal_for_snabbit_like_company():
    tags = {"segments": ["home_services", "local"], "model_type": "ops_service", "audience": ["metro"], "ai_role": "none"}
    assert similarity.nearest(tags, 1)[0][1]["company"] == "Snabbit"


def test_heuristic_score_on_oolka_like_facts():
    facts = {"one_line": "AI agent that manages your credit", "kind": "fintech",
             "tags": {"audience": ["mass"], "ai_role": "product"},
             "founders": [{"background": "Ex-chief business officer at Meesho", "founder_type": "scaled_operator"}],
             "rounds": [], "traction_facts": [{"fact": "About 2 million users"}], "installs": None}
    s = heuristics.score(facts, date(2025, 9, 1))
    pts = {c["key"]: c["points"] for c in s["criteria"]}
    assert pts["founder"] == 20 and pts["ai"] == 5 and pts["traction"] == 20


def test_momentum_counts_new_chart_entrant_and_rating_growth():
    conn = db.connect(":memory:")
    cid = upsert_company(conn, "2026-12-22", "Test App", "Dev", play_id="x")
    db.add_signal(conn, cid, "apple", "chart_rank", 20, "2026-12-22")
    # On the first day of charts every app looks new, so the gain isn't counted yet.
    assert "chart_rank_gain" not in momentum.components(conn, cid, "2026-12-22")
    other = upsert_company(conn, "2026-12-15", "Older App", "Dev2", play_id="y")
    db.add_signal(conn, other, "apple", "chart_rank", 5, "2026-12-15")
    db.add_signal(conn, cid, "play", "rating_count_play", 1000, "2026-12-15")
    db.add_signal(conn, cid, "play", "rating_count_play", 1500, "2026-12-22")
    value, parts = momentum.score(conn, cid, "2026-12-22", {"chart_rank_gain": 0.5, "rating_growth": 0.5})
    assert parts["chart_rank_gain"] == (101 - 20) / 100
    assert parts["rating_growth"] == 1.0
    assert 0 < value <= 100


def test_deals_file_has_24_deals_with_valid_tags():
    from lsradar import vocab
    deals = lightspeed_deals()
    assert len(deals) == 24
    for d in deals:
        assert set(d["segments"]) <= set(vocab.SEGMENTS), d["company"]
        assert d["model_type"] in vocab.MODEL_TYPES and d["founder_type"] in vocab.FOUNDER_TYPES
