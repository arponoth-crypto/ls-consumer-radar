"""The whole register, not a watch list.

Every company formed in India appears in a list the Ministry of Corporate Affairs publishes a few
days after each month ends (Data & Reports > Company/LLP Information > Incorporated Or Closed During
The Month). This reads those files and matches them to the legal names behind the apps on the radar:

    python -m lsradar.census private/register/*.xlsx

The files stay in private/, which git ignores. The output is a reading list for a person: it says which
apps belong to a company formed recently, not that the company is any good."""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from .settings import ROOT

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_SUFFIX = re.compile(r"\b(private limited|private ltd|pvt ltd|pvt limited|limited|ltd|llp)$")


def key(legal_name: str | None) -> str:
    """'THUMPN ENTERTAINMENT PRIVATE LIMITED' and 'Thumpn Entertainment Pvt. Ltd.' -> 'thumpn entertainment'."""
    s = re.sub(r"[^a-z0-9]+", " ", (legal_name or "").lower().replace("&", " and ")).strip()
    s = _SUFFIX.sub("", s).strip()
    return re.sub(r"\bopc$", "", s).strip()


def is_company(name: str | None) -> bool:
    """A fund buys shares, and only a company can issue them, so partnerships and individuals are skipped."""
    return bool(re.search(r"\b(private limited|private ltd|pvt\.? ?ltd|pvt\.? limited)\b", (name or "").lower()))


def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def _sheets(path: Path):
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(f"{NS}t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(f"{NS}si")]
        for name in sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)):
            rows = []
            for row in ET.fromstring(z.read(name)).iter(f"{NS}row"):
                cells: dict[int, str] = {}
                for c in row.iter(f"{NS}c"):
                    v = c.find(f"{NS}v")
                    text = "".join(t.text or "" for t in c.iter(f"{NS}t")) if c.get("t") == "inlineStr" else (v.text if v is not None else "")
                    if c.get("t") == "s" and text:
                        text = shared[int(text)]
                    cells[_col(c.get("r"))] = (text or "").strip()
                rows.append([cells.get(i, "") for i in range(max(cells, default=-1) + 1)])
            yield rows


def read_month(path: Path) -> list[dict]:
    """Companies in one monthly file: cin, name, registered (ISO date), activity code. LLPs are left out."""
    out = []
    for rows in _sheets(path):
        head = next((i for i, r in enumerate(rows) if "CIN" in [c.upper() for c in r]), None)
        if head is None:
            continue
        cols = {c.lower(): i for i, c in enumerate(rows[head])}
        name, day, code = cols.get("company name"), cols.get("date of registration"), cols.get("activity code")
        if name is None or day is None:
            continue
        for r in rows[head + 1:]:
            if len(r) <= max(name, day) or not r[name]:
                continue
            try:
                registered = datetime.strptime(r[day], "%d-%m-%Y").date().isoformat()
            except ValueError:
                continue
            out.append({"cin": r[cols["cin"]], "name": r[name], "registered": registered, "activity": r[code] if code is not None and len(r) > code else ""})
    return out


def match(apps: list[dict], companies: list[dict]) -> list[dict]:
    """Apps whose seller is one of these companies. A name shared by two companies is left out: it can't be told apart."""
    by_key: dict[str, list[dict]] = {}
    for c in companies:
        by_key.setdefault(key(c["name"]), []).append(c)
    out = []
    for a in apps:
        if not is_company(a.get("developer")):
            continue
        found = by_key.get(key(a["developer"]), [])
        if len(found) == 1:
            out.append({**a, "company": found[0]["name"], "registered": found[0]["registered"], "activity": found[0]["activity"]})
    return sorted(out, key=lambda r: r["registered"], reverse=True)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Match the ministry's monthly list of new companies to the apps on the radar")
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "private" / "new_company_matches.csv")
    args = p.parse_args(argv)
    companies = [c for f in args.files for c in read_month(f)]
    conn = sqlite3.connect(ROOT / "data" / "radar.db")
    conn.row_factory = sqlite3.Row
    apps = [dict(r) for r in conn.execute("SELECT name, developer, website, released, category, excluded_reason FROM companies WHERE is_ls_portfolio=0")]
    found = match(apps, companies)
    args.out.parent.mkdir(exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["registered", "name", "company", "website", "released", "category", "activity", "excluded_reason"], extrasaction="ignore")
        w.writeheader()
        w.writerows(found)
    print(f"{len(companies):,} new companies read, {len(found)} of them already have an app on the radar -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
