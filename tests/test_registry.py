from lsradar import registry


def test_same_name_allows_middle_names_but_not_strangers():
    assert registry.same_name("Shashvat Nakrani", "shashvat-mansukhbhai-nakrani")
    assert registry.same_name("Asha Rao", "RAO ASHA")
    assert not registry.same_name("Asha Rao", "Asha Raote")
    assert not registry.same_name("Asha", "Asha Rao")
    assert not registry.same_name("Asha Rao", "Asha Devi Rao Bahadur Singh")


def test_flags_new_companies_only():
    people = [{"name": "Asha Rao", "left_day": "2026-05-15"}]
    base = {"name": "Asha Rao", "company": "New Co"}
    new = {**base, "registered": "2026-09-05", "appointed": "2026-09-05"}
    board_seat = {**base, "company": "Old Co", "registered": "2016-01-01", "appointed": "2026-09-05"}
    years_before = {**base, "company": "Side Co", "registered": "2024-01-01", "appointed": "2024-01-01"}
    during_notice = {**base, "company": "Early Co", "registered": "2026-04-01", "appointed": "2026-04-01"}
    got = registry.flags(people, [new, board_seat, years_before, during_notice])
    assert [g["company"] for g in got] == ["New Co", "Early Co"]
    assert got[0]["weeks_after_leaving"] == 16


def test_every_public_case_has_a_source_and_dates():
    rows = registry.cases()
    assert rows
    for r in rows:
        assert r["news_source"].startswith("https://")
        assert r["registered_source"].startswith("https://") or r["registered_source"] == "withheld"  # name not announced yet


def test_deals_were_registered_before_the_news():
    d = registry.against_deals()
    assert d["n"] >= 9 and d["early"] == d["n"]
