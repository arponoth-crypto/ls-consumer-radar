import zipfile

from lsradar import census
from lsradar.collectors import wide


def _cell(ref, text):
    return f'<c r="{ref}" t="inlineStr"><is><t>{text}</t></is></c>'


def _month(path):
    """A small copy of the ministry's layout: title rows, then CIN, Class, Company Name, Date, Type, Activity Code."""
    head = ["CIN", "Class", "Company Name", "Date Of Registration", "Company Type", "Activity Code"]
    rows = [["", "Monthly list"], head,
            ["U62099KA2026PTC000001", "Private", "BLUE FERN LABS PRIVATE LIMITED", "02-11-2026", "Non-government company", "62"],
            ["U47912KA2026PTC000002", "Private", "TWIN NAME PRIVATE LIMITED", "03-11-2026", "Non-government company", "47"],
            ["U47912MH2026PTC000003", "Private", "TWIN NAME PRIVATE LIMITED", "04-11-2026", "Non-government company", "47"]]
    body = "".join(f'<row r="{i}">' + "".join(_cell("ABCDEF"[j] + str(i), v) for j, v in enumerate(r) if v) + "</row>" for i, r in enumerate(rows, 1))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{body}</sheetData></worksheet>')
    return path


def test_key_ignores_case_punctuation_and_company_form():
    assert census.key("Blue Fern Labs Pvt. Ltd.") == census.key("BLUE FERN LABS PRIVATE LIMITED") == "blue fern labs"
    assert census.key("Snab (OPC) Private Limited") == "snab"


def test_monthly_file_matches_app_sellers(tmp_path):
    companies = census.read_month(_month(tmp_path / "nov.xlsx"))
    assert [c["registered"] for c in companies] == ["2026-11-02", "2026-11-03", "2026-11-04"]
    apps = [{"name": "Fern", "developer": "Blue Fern Labs Private Limited"},
            {"name": "Twin", "developer": "Twin Name Private Limited"},  # two companies share the name: can't tell which
            {"name": "Solo", "developer": "Blue Fern Labs"}]  # no company form: could be anyone
    got = census.match(apps, companies)
    assert [(g["name"], g["registered"]) for g in got] == [("Fern", "2026-11-02")]


def test_wide_net_covers_every_term_and_keeps_only_new_company_apps():
    all_terms = [f"t{i}" for i in range(10)]
    days = ["2026-12-21", "2026-12-22", "2026-12-23"]
    assert sorted(t for d in days for t in wide.todays(all_terms, d, 4)) == sorted(all_terms)
    app = {"name": "Fern", "developer": "Blue Fern Labs Private Limited", "released": "2026-11-20T08:00:00Z"}
    assert wide.is_new_company_app(app, "2026-12-23", 730)
    assert not wide.is_new_company_app({**app, "released": "2019-01-01"}, "2026-12-23", 730)
    assert not wide.is_new_company_app({**app, "developer": "Some Foreign Inc."}, "2026-12-23", 730)
    assert len(wide.terms()) > 300


def test_new_company_list_is_complete_and_recall_adds_up():
    from lsradar import newco

    rows = newco.load()
    assert rows and all(r["call"] in newco.ORDER and r["source"].startswith("https://") and r["founder"] and r["funding"] for r in rows)
    r = newco.recall()
    assert r["fair"]["n"] == 25 and r["lightspeed"]["n"] == 9
    assert max(r["fair"]["people"], r["fair"]["apps_before"]) <= r["fair"]["either"] <= r["fair"]["n"]
