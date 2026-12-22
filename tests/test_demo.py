import json
import sqlite3

from lsradar import run


def test_demo_run_builds_the_board(tmp_path):
    code = run.main(["--demo", "--date", "2026-12-22", "--out", str(tmp_path)])
    assert code == 0
    index = (tmp_path / "docs" / "index.html").read_text()
    assert "Demo data" in index and "Saathi Voice" in index
    assert "Kurta Kraft" not in index.split("Why companies were left out")[0]  # brands are excluded
    conn = sqlite3.connect(tmp_path / "data" / "radar.db")
    n_scored = conn.execute("SELECT COUNT(*) FROM scores").fetchone()[0]
    assert n_scored >= 5
    latest = json.loads((tmp_path / "docs" / "data" / "latest.json").read_text())
    assert latest["top"][0]["total"] >= latest["top"][-1]["total"]
    assert (tmp_path / "docs" / "method.html").exists()


def test_second_day_does_not_rescore_unchanged_companies(tmp_path):
    run.main(["--demo", "--date", "2026-12-22", "--out", str(tmp_path)])
    run.main(["--demo", "--date", "2026-12-23", "--out", str(tmp_path)])
    conn = sqlite3.connect(tmp_path / "data" / "radar.db")
    days = {r[0] for r in conn.execute("SELECT day FROM scores")}
    assert days == {"2026-12-22"}


def test_claude_review_replaces_rule_score(tmp_path, monkeypatch):
    import json as _json
    from lsradar import claude_reviews
    review = [{"company": "ZipVet (demo)", "day": "2026-12-22", "nearest_deal": "Snabbit", "nearest_reason": "vet at home in 30 minutes",
               "summary": "Checked in Chrome.", "checked": ["Play page"],
               "criteria": [{"key": "founder", "points": 25, "evidence": "x"}, {"key": "round_timing", "points": 15, "evidence": "x"},
                            {"key": "who", "points": 15, "evidence": "x"}, {"key": "traction", "points": 20, "evidence": "x"},
                            {"key": "new_category", "points": 10, "evidence": "x"}, {"key": "model", "points": 8, "evidence": "x"},
                            {"key": "ai", "points": 0, "evidence": "x"}]}]
    monkeypatch.setattr(claude_reviews, "load", lambda settings: review)
    run.main(["--demo", "--date", "2026-12-22", "--out", str(tmp_path)])
    index = (tmp_path / "docs" / "index.html").read_text()
    top = index.split("Why companies were left out")[0]
    assert "Reviewed by Claude" in top
    row = next(r for r in top.split("<tr") if "ZipVet" in r)
    assert "93" in row  # the review's score is shown in place of the rule score
    # The board ranks on pattern, thesis and momentum together, so an AI company can still lead.
    assert top.index("Saathi Voice") < top.index("ZipVet")
