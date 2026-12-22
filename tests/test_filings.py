"""Resignation filings: real wording from BSE filings, shortened."""
import pytest

from lsradar.collectors import filings as f

CASES = [
    ("Resignation of Chief Operating Officer (Key Managerial personnel) of the Company",
     "Mr. Ajith Pai Mangalore , has tendered his resignation as the Chief Operating Officer and KMP of the Company, to pursue some of his other entrepreneurial interests . "
     "Please accept this as my formal resignation due to the above mentioned personal reasons.", "Ajith Pai Mangalore", "Chief Operating Officer", "operator", "starting up"),
    ("Intimation of resignation of Mr. Nakul Jain, Managing Director and CEO of Paytm Payments Services Limited, our wholly owned material subsidiary company",
     "Mr. Nakul Jain, Managing Director and Chief Executive Officer (CEO) of PPSL, has resigned from his position. Mr. Jain has decided to pursue an entrepreneurial journey, which has led him to this decision.",
     "Nakul Jain", "Managing Director and CEO of Paytm Payments Services Limited", "operator", "starting up"),
    ("Eternal Limited has informed regarding resignation of Mr. Rinshul Chandra.",
     "After careful consideration, I have decided to pursue new opportunities and passions. We would like to inform that Mr. Rinshul Chandra, COO - Food Ordering and Delivery Business, designated as "
     "Senior Management Personnel (“ SMP ”), has tendered his resignation on April 5, 2025", "Rinshul Chandra", "COO - Food Ordering and Delivery Business", "operator", "own pursuits"),
    ("Zomato Limited has informed the exchange regarding resignation of Mr. Mohit Gupta",
     "Mr. Mohit Gupta , Co - founder at the Company , has tendered his resignation today. I am deciding to move on from Zomato to seek the other unknown adventures that life holds for me.",
     "Mohit Gupta", "Co-founder at the Company", "co-founder", "own pursuits"),
    ("Intimation w.r.t change in Senior Management Personnel of the Company",
     "Ms. Megha Agarwal, General Manager – Business and a Senior Management Personnel of Meesho Limited has on January 07, 2026 tendered her resignation. "
     "I am writing to formally resign from my position for personal reasons.", "Megha Agarwal", "General Manager – Business", "operator", "personal"),
    ("Change in Senior Management Personnel of the Company",
     "Mr. Amitesh Kumar Jha, CEO – Instamart has resigned from the Company to pursue other opportunities.", "Amitesh Kumar Jha", "CEO – Instamart", "operator", "another job"),
]


@pytest.mark.parametrize("headline,text,name,role,kind,why", CASES)
def test_reads_real_filings(headline, text, name, role, kind, why):
    assert f.about_exit({"HEADLINE": headline, "SUBCATNAME": "Change in Management"})
    assert f.people(headline, text)[0] == (name, role)
    assert f.kind(role) == kind
    assert f.reason(f"{headline}. {text}") == why


def test_ignores_board_members_auditors_and_bios():
    assert f.people("Resignation of Mr. Douglas Feagin (DIN: 07868696), Nominee Director", "") == []
    assert not f.about_exit({"HEADLINE": "Resignation of Company Secretary and Compliance Officer", "SUBCATNAME": "Resignation"})
    assert not f.about_exit({"HEADLINE": "liquidation of Lunchtime s.r.o., step down subsidiary of the Company", "SUBCATNAME": "General"})
    bio = "Nykaa was started by entrepreneur Falguni Nayar with a vision of bringing joy. Mr. A B, CEO, has tendered his resignation on account of personal commitments."
    assert f.reason(bio) == "personal"


def test_health_is_never_stored():
    assert f.reason("I am resigning due to ongoing health issues and have been advised rest.") == "personal"


class _Http:
    def __init__(self, fail=False):
        self.fail, self.calls = fail, 0

    def get_json(self, url, **kw):
        self.calls += 1
        if self.fail:
            raise OSError("403")
        return {"Table": [{"NEWSID": "n1", "NEWS_DT": "2026-08-08T10:00:00", "HEADLINE": CASES[0][0] + ". " + CASES[0][1], "SUBCATNAME": "Change in Management", "ATTACHMENTNAME": ""}],
                "Table1": [{"ROWCNT": 1}]}


def test_collect_and_stop_when_refused():
    cfg = {"companies": {"Delhivery": 543529}}
    got = f.collect(_Http(), cfg, "2026-08-10", pause=0)
    assert [(g["person"], g["reason"], g["day"]) for g in got] == [("Ajith Pai Mangalore", "starting up", "2026-08-08")]
    assert f.collect(_Http(), cfg, "2026-08-10", known={"n1"}, pause=0) == []
    http = _Http(fail=True)
    with pytest.raises(RuntimeError):
        f.collect(http, {"companies": {str(i): i for i in range(30)}}, "2026-08-10", pause=0)
    assert http.calls == 3  # refused three times, so it stops asking
