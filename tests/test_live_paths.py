"""Exercises the code paths that only run with real keys, using fake clients."""
from types import SimpleNamespace as NS

from lsradar import llm as llm_mod
from lsradar.collectors import apple, funding, tavily, youtube
from lsradar.schemas import Score, Triage
from lsradar.settings import load


def _msg(payload):
    return NS(content=[NS(type="tool_use", input=payload)],
              usage=NS(input_tokens=1000, output_tokens=200, cache_creation_input_tokens=0, cache_read_input_tokens=500))


TRIAGE = {"is_indian": True, "is_consumer": True, "kind": "App Platform", "stage_guess": "Seed", "one_line": "x",
          "tags": {"segments": ["fintech", "not-a-tag"], "model_type": "fintech", "audience": ["bharat"], "ai_role": "none"},
          "reason": "r"}


class FakeMessages:
    def __init__(self):
        self.calls = []
        self.batches = FakeBatches(self)

    def create(self, **params):
        self.calls.append(params)
        assert params["tool_choice"] == {"type": "tool", "name": "record"}
        assert params["system"][0]["cache_control"] == {"type": "ephemeral"}
        return _msg(TRIAGE)


class FakeBatches:
    def __init__(self, parent):
        self.parent, self.reqs = parent, []

    def create(self, requests):
        self.reqs = list(requests)
        return NS(id="b1", processing_status="in_progress")

    def retrieve(self, bid):
        return NS(id=bid, processing_status="ended")

    def results(self, bid):
        for i, r in enumerate(self.reqs):
            if i == 0:  # one failed item, to test the retry path
                yield NS(custom_id=r["custom_id"], result=NS(type="errored"))
            else:
                yield NS(custom_id=r["custom_id"], result=NS(type="succeeded", message=_msg(TRIAGE)))

    def cancel(self, bid):
        pass


def _llm():
    s = load()
    s.anthropic_key = None
    m = llm_mod.LLM(s)
    m.client = NS(messages=FakeMessages())
    return m


def test_call_parses_and_coerces_tool_output():
    m = _llm()
    t = m.call("claude-haiku-5-5", "sys", "user", Triage)
    assert t.kind == "app_platform" and t.stage_guess == "seed"
    assert t.tags.segments == ["fintech"]
    assert m.cost_estimate() > 0


def test_batch_with_one_failure_retries_directly():
    m = _llm()
    m.cfg = dict(m.cfg, use_batch=True)
    reqs = [{"custom_id": f"t{i}", "model": "claude-haiku-5-5", "system": "s", "user": "u", "schema": Triage} for i in range(4)]
    out = m.many(reqs)
    assert set(out) == {"t0", "t1", "t2", "t3"}
    assert len(m.client.messages.calls) == 1  # only the failed one went through a normal call


def test_budget_stops_calls():
    m = _llm()
    m.cfg = dict(m.cfg, budget={"max_input_tokens": 1, "max_output_tokens": 1})
    m.call("claude-haiku-5-5", "s", "u", Triage)
    try:
        m.call("claude-haiku-5-5", "s", "u", Triage)
        assert False, "expected BudgetExceeded"
    except llm_mod.BudgetExceeded:
        pass


def test_score_schema_validates():
    s = Score.model_validate({"criteria": [{"key": "founder", "points": 20, "evidence": "e"}], "nearest_deal": "Snabbit",
                              "nearest_reason": "r", "confidence": "HIGH"})
    assert s.confidence == "high"


class FakeHttp:
    def __init__(self, routes):
        self.routes = routes

    def get_json(self, url, params=None, **kw):
        for key, val in self.routes.items():
            if key in url:
                return val(params or {}) if callable(val) else val
        raise AssertionError(url)

    post_json = get_json

    def get_text(self, url, **kw):
        return self.get_json(url)


def test_apple_collector_parses_feed_and_lookup():
    def entry(i, name, dev):
        return {"im:name": {"label": name}, "im:artist": {"label": dev}, "id": {"label": "u", "attributes": {"im:id": i}},
                "im:releaseDate": {"label": "2026-01-02T00:00:00-07:00"}}

    feed = {"feed": {"entry": [entry("111", "Alpha", "A Ltd"), entry("222", "Beta", "B Ltd")]}}
    found = {"results": [{"trackId": 222, "trackName": "Beta", "sellerName": "BETA PRIVATE LIMITED", "releaseDate": "2026-03-01T00:00:00Z"},
                         {"trackId": 333, "trackName": "Gamma", "sellerName": "GAMMA PRIVATE LIMITED"}]}
    lookup = {"results": [{"trackId": 111, "description": "d", "primaryGenreName": "Finance", "userRatingCount": 50}]}
    http = FakeHttp({"topfreeapplications": feed, "lookup": lookup, "itunes.apple.com/search": found})
    out = {a["ios_id"]: a for a in apple.collect(http, {"genres": {"Finance": 6015}, "limit": 100}, "in", ["salon at home"], pause=0)}
    assert out["333"]["terms"] == ["salon at home"] and out["333"]["signals"] == []
    assert out["222"]["developer"] == "BETA PRIVATE LIMITED"
    assert out["111"]["best_rank"] == 1 and out["222"]["best_rank"] == 2
    kinds = [s[0] for s in out["111"]["signals"]]
    assert kinds == ["chart_rank", "rating_count_ios"]


def test_youtube_counts_only_titles_with_the_brand():
    search = {"items": [{"id": {"videoId": "v1"}, "snippet": {"title": "Sikka Saver app review"}},
                        {"id": {"videoId": "v2"}, "snippet": {"title": "Top 10 apps"}}]}
    videos = {"items": [{"id": "v1", "statistics": {"viewCount": "1200"}, "snippet": {"title": "Sikka Saver app review"}}]}
    http = FakeHttp({"youtube/v3/search": search, "youtube/v3/videos": videos})
    res = youtube.brand_views(http, "k", "Sikka Saver")
    assert res["views"] == 1200 and res["videos"] == 1


def test_funding_feed_parses_entrackr_style_rss():
    rss = """<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
    <item><title><![CDATA[LUZO raises $550K in seed round led by Enrission India Capital]]></title>
    <link>https://entrackr.com/snippets/luzo-raises-550k-9067496</link><guid><![CDATA[ 9067496]]></guid>
    <pubDate>Tue, 20 May 2025 10:00:00 +0530</pubDate><description><![CDATA[<p>LUZO, a marketplace</p>]]></description></item>
    <item><title>Akshayakalpa revenue grows 43%</title><link>x</link></item></channel></rss>"""
    http = FakeHttp({"entrackr": rss})
    items = funding.collect(http, {"feeds": ["https://entrackr.com/rss"], "keywords": ["raises"]})
    assert len(items) == 1 and items[0]["published"] == "2025-05-20" and items[0]["summary"] == "LUZO, a marketplace"


def test_tavily_parses_results():
    http = FakeHttp({"tavily": {"results": [{"title": "t", "url": "u", "content": "c"}]}})
    assert tavily.search(http, "k", "q")[0]["url"] == "u"


def test_parallel_calls_without_batch():
    m = _llm()
    m.cfg = dict(m.cfg, use_batch=False, llm_workers=3)
    reqs = [{"custom_id": f"t{i}", "model": "claude-haiku-5-5", "system": "s", "user": "u", "schema": Triage} for i in range(6)]
    assert len(m.many(reqs)) == 6 and len(m.client.messages.calls) == 6


def test_finalize_accepts_criterion_names():
    from lsradar.score import finalize
    crit, total = finalize([{"key": "Founder pedigree", "points": 20, "evidence": "e"}, {"key": "ai", "points": 5, "evidence": "e"}])
    assert {c["key"]: c["points"] for c in crit}["founder"] == 20 and total == 20 + 5 + 6 + 4 + 0 + 0 + 5
