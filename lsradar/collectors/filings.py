"""Resignation letters filed with the stock exchange.

Indian listed companies must tell the exchange when someone in senior management
leaves, and since July 2023 must file the resignation letter with the reasons
(SEBI listing rules, Schedule III, items 7 and 7C). About 45 consumer internet
companies are now listed, so many senior exits arrive dated and in the person's
own words. The daily job asks BSE for a few days of filings per company, once a
day, and keeps the role, date, a one-word reason and the link. Names are kept only
when the letter points towards starting something. The letter itself is never kept.

If BSE refuses the request the step fails and the board says so. It does not
pretend to be a browser to get in."""
from __future__ import annotations

import io
import logging
import re
import time
from datetime import date, timedelta

log = logging.getLogger(__name__)

API = "https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w"
PDF = "https://www.bseindia.com/xml-data/corpfiling/{folder}/{name}"
HEADERS = {"Accept": "application/json, text/plain, */*", "Origin": "https://www.bseindia.com", "Referer": "https://www.bseindia.com/"}

_ABOUT = re.compile(r"resign|cessation|ceas(es|ed)|step(s|ped|ping)? down|relinquish|change in (its )?(senior )?management|senior management", re.I)
_NOT_ABOUT = re.compile(r"step[- ]?down (wholly|subsidiar)|subsidiary located|liquidation|dissolution|statutory auditor|secretarial auditor|internal auditor|"
                        r"company secretary|compliance officer|esop", re.I)
_BOARD = re.compile(r"independent|nominee|non[- ]executive|alternate director|company secretary|compliance|auditor|actuary", re.I)
_SUPPORT = re.compile(r"\b(cfo|financ\w+|hr|human|people|talent|legal|counsel|risk|account\w*)\b", re.I)
_FOUNDER = re.compile(r"\bco-? ?founder\b|\bfounder\b", re.I)

_NAME = r"(?:Mr|Ms|Mrs|Dr|Shri)\.? ?(?P<name>[A-Z][A-Za-z'’.-]*(?: [A-Z][A-Za-z'’.-]*){1,3})"
_GONE = r"(?:has|have|had)? ?(?:also )?(?:tendered|resigned|submitted|decided to step|expressed his desire|expressed her desire|vide)"
_PATTERNS = [
    re.compile(_NAME + r" ?(?:\(DIN[^)]*\))? ?[,–-] ?(?P<role>[^.;]{3,140}?),? (?:designated as|(?:a )?[Ss]enior [Mm]anagement|categori[sz]ed as|being|who|[Kk]ey [Mm]anagerial|and (?:an? )?(?:[Ss]enior|[Kk]ey) [Mm]anage\w+|" + _GONE + r")"),
    re.compile(r"[Rr]esignation of " + _NAME + r" ?(?:\(DIN[^)]*\))? ?(?:from the (?:position|post) of|as|[,–-]) ?(?:the )?(?P<role>[^.;]{3,120}?)(?:,| (?:of|to|w\.?e\.?f|with effect|due|designated|and senior)\b|$)"),
    re.compile(_NAME + r"[ ,]*(?:\(DIN[^)]*\))?[ ,]*" + _GONE + r"[^.;]{0,60}?(?:as|from the (?:position|post) of|position of) ?(?:the |an? )?(?P<role>[^.;]{3,120}?)(?:,| (?:of|w\.?e\.?f|with effect|due|and senior)\b|$)"),
]

_REASONS = [  # first match wins; the text searched is only the sentences about leaving
    ("starting up", re.compile(r"entrepreneurial (journey|interests?|pursuits?|ventures?|endeavou?rs?|route|opportunit\w+)|\b(my|his|her|their|an?) own (new )?(venture|start-?up|company|business)|"
                               r"\b(my|his|her|a) new venture\b|start(ing)? (something|a company|up)\b|turn(ing)? entrepreneur", re.I)),
    ("own pursuits", re.compile(r"passions?\b|(other|outside) interests?\b|personal (independent )?projects?|new ideas|pursued outside|unknown adventures|other professional interests", re.I)),
    ("another job", re.compile(r"(career|other|new|better|external|outside|professional) (career )?opportunit|better career|career opportunit|opportunities outside|outside the (company|organi[sz]ation)", re.I)),
    ("retiring", re.compile(r"\bretire(d|ment|s)?\b|superannuat", re.I)),
    ("personal", re.compile(r"personal|family|health|relocat|pre-?occupation|career break", re.I)),
]


POINTS_TO_FOUNDING = ("starting up", "own pursuits")  # everyone else is stored by role only


def tidy(text: str) -> str:
    """PDF text comes with stray spaces and page marks; this keeps the matching simple."""
    text = re.sub(r"\s+", " ", text or "")
    text = re.sub(r"\b[Cc]o ?- ?[Ff]ounder", "Co-founder", text)
    return re.sub(r" ([,.;:)])", r"\1", text).strip()


def about_exit(row: dict) -> bool:
    t = f"{row.get('NEWSSUB') or ''} {row.get('HEADLINE') or ''} {row.get('SUBCATNAME') or ''}"
    return bool(_ABOUT.search(t)) and not _NOT_ABOUT.search(f"{row.get('NEWSSUB') or ''} {row.get('HEADLINE') or ''}")


def reason(text: str) -> str:
    """Why they left, in one of six words. Health and family are only ever stored as 'personal'."""
    parts = re.split(r"(?<=[.;])\s+", tidy(text))
    near = [i for i, p in enumerate(parts) if re.search(r"resign|step(ped|ping)? (down|out|away|back)|move on|moving on|pursue|leav(e|ing)|reason for change|retire", p, re.I)]
    keep = " ".join(parts[j] for j in sorted({k for i in near for k in (i, i + 1) if k < len(parts)})
                    if not re.search(r"vision of|at the age of|entrepreneur of the year|years of experience|began (his|her) career", parts[j], re.I))
    for label, rx in _REASONS:
        if rx.search(keep):
            return label
    return "not stated"


def people(headline: str, text: str) -> list[tuple[str, str]]:
    """(name, role) for each senior person the filing says is leaving. Board members and auditors are skipped."""
    found: dict[str, str] = {}
    for source in (tidy(headline), tidy(text)):
        for rx in _PATTERNS:
            for m in rx.finditer(source):
                name = re.sub(r"\s+(Chief|President|Head|Vice|Senior|Executive|Managing|Whole|Non)$", "", m["name"]).strip(" .-")
                role = re.sub(r"(,| and) (our|(an? )?(senior|key) manage|KMP|SMP).*$", "", re.sub(r"\s+", " ", m["role"]), flags=re.I).strip(" ,–-()")
                if _BOARD.search(role) or len(name.split()) < 2 or re.search(r"\b(is|are|was|been|will|shall|has|joined|holds)\b", role, re.I):
                    continue
                found.setdefault(name, role)
    return list(found.items())


def kind(role: str) -> str:
    if _FOUNDER.search(role):
        return "co-founder"
    return "support" if _SUPPORT.search(role) else "operator"


def pdf_text(data: bytes, pages: int = 6) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return " ".join((p.extract_text() or "") for p in reader.pages[:pages])


def read(http, name: str) -> tuple[str, str]:
    """(text, link). New filings sit in one folder and move to another after a while."""
    for folder in ("AttachLive", "AttachHis"):
        url = PDF.format(folder=folder, name=name)
        try:
            return pdf_text(http.request("GET", url, tries=1, headers=HEADERS).content), url
        except Exception as e:  # noqa: BLE001
            log.info("no readable filing at %s (%s)", url, type(e).__name__)
    return "", PDF.format(folder="AttachHis", name=name)


def rows_for(http, scrip: str, start: date, end: date, pause: float) -> list[dict]:
    out, page, total = [], 1, 1
    while (page - 1) * 50 < total and page <= 4:
        data = http.get_json(API, headers=HEADERS, params={
            "pageno": page, "strCat": "-1", "subcategory": "-1", "strPrevDate": f"{start:%Y%m%d}", "strToDate": f"{end:%Y%m%d}",
            "strSearch": "P", "strScrip": scrip, "strType": "C"})
        out += data.get("Table") or []
        total = ((data.get("Table1") or [{}])[0] or {}).get("ROWCNT") or 0
        page += 1
        time.sleep(pause)
    return out


def collect(http, cfg: dict, day: str, known: set[str] = frozenset(), pause: float = 0.6) -> list[dict]:
    end = date.fromisoformat(day)
    start = end - timedelta(days=cfg.get("window_days", 10))
    found, failures, companies = [], 0, cfg.get("companies", {})
    for company, scrip in companies.items():
        try:
            rows = rows_for(http, str(scrip), start, end, pause)
        except Exception as e:  # noqa: BLE001
            failures += 1
            log.warning("filings for %s failed: %s", company, e)
            if failures >= 3 and not found:  # refused or down: stop asking
                raise RuntimeError("BSE refused or is down") from e
            continue
        for r in rows:
            if r.get("NEWSID") in known or not about_exit(r):
                continue
            text, link = read(http, r["ATTACHMENTNAME"]) if r.get("ATTACHMENTNAME") else ("", "")
            why = reason(f"{r.get('HEADLINE') or ''}. {text}")
            for i, (name, role) in enumerate(people(r.get("HEADLINE") or "", text)):
                found.append({"id": f"{r['NEWSID']}:{i}", "company": company, "person": name if why in POINTS_TO_FOUNDING else "", "role": role, "kind": kind(role),
                              "day": (r.get("NEWS_DT") or day)[:10], "reason": why, "url": link})
    return found
