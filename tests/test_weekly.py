import csv
import gzip

from lsradar import weekly


def app(i, count, store="ios", released="2026-06-01", name="App"):
    return {"store": store, "id": str(i), "name": name, "seller": "X PRIVATE LIMITED", "released": released, "genre": "Lifestyle", "count": count}


def test_flags_the_small_one_taking_off_and_not_the_big_steady_one():
    before = [app(1, 40), app(2, 100_000, released="2022-01-01"), app(3, 40)]
    after = [app(1, 140), app(2, 101_000, released="2022-01-01"), app(3, 45)]
    assert [m["id"] for m in weekly.movers(before, after, "2026-12-21", "2026-12-28")] == ["1"]


def test_an_old_company_that_wakes_up_is_marked():
    m = weekly.movers([app(1, 5000, "play", "2021-05-01")], [app(1, 45_000, "play", "2021-05-01")], "2026-12-21", "2026-12-28")
    assert m[0]["older"] and m[0]["gain"] == 40_000


def test_new_apps_on_the_list_are_not_called_jumps():
    assert weekly.movers([], [app(9, 5000)], "2026-12-21", "2026-12-28") == []


def test_cuts():
    assert weekly.cut("Swipe Loan", "KGIL", "") == "loans and banks"
    assert weekly.cut("Omli", "Omli Labs", "AI English speaking app for kids") == ""


def test_master_list_and_page(tmp_path):
    with gzip.open(tmp_path / "app_census.csv.gz", "wt", newline="") as f:
        w = csv.DictWriter(f, ["id", "name", "seller", "released", "genre", "ratings", "stars", "languages", "website", "description"])
        w.writeheader()
        w.writerow({"id": 1, "name": "Meetly", "seller": "MEETLY PRIVATE LIMITED", "released": "2026-06-01", "genre": "Lifestyle", "ratings": 40, "description": "Meet people"})
        w.writerow({"id": 2, "name": "Quick Loan", "seller": "Q PRIVATE LIMITED", "released": "2026-06-01", "genre": "Finance", "ratings": 40, "description": "Personal loan"})
        w.writerow({"id": 3, "name": "Dev Kit", "seller": "D PRIVATE LIMITED", "released": "2026-06-01", "genre": "Developer Tools", "ratings": 4, "description": ""})
    rows, dropped = weekly.master(tmp_path)
    assert [r["name"] for r in rows] == ["Meetly"] and sum(dropped.values()) == 2
    weekly.write(rows, "2026-12-21", tmp_path)
    weekly.page(tmp_path, tmp_path)
    assert "First reading saved on 2026-12-21" in (tmp_path / "weekly.html").read_text()
    weekly.write([{**rows[0], "count": 400}], "2026-12-28", tmp_path)
    weekly.page(tmp_path, tmp_path)
    assert "Meetly" in (tmp_path / "weekly.html").read_text()
