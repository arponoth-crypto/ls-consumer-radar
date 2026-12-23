# Consumer radar for Lightspeed India

A free tool that finds Indian consumer founders and startups Lightspeed India might want to meet, early enough to matter. It starts with people who have just left senior jobs to start something, then looks at companies. It runs every morning on GitHub Actions, needs no paid API keys, and publishes a board.

Built by Anirudh Ponoth as part of an application to Lightspeed India's consumer team. Independent project, not affiliated with Lightspeed.

**Start here:** [the whole funnel, step by step](https://anirudhponoth.com/lightspeed), from 763,830 companies to one.

## Founders first

My own test showed app data mostly arrives after an investor has met the founder. So the board now opens with people.

- **The full run, 23 December 2026** (`data/funnel.json`, [New companies page](https://arponoth-crypto.github.io/ls-consumer-radar/new.html)): 763,830 companies registered since January 2023, cut to 357,142 that could be consumer. Separately, 384,022 App Store and Google Play apps read, leaving 3,285 consumer apps from Indian companies with real users. Each was read against what Lightspeed has published, which left 183. Adding people who left senior jobs and early funding news, 92 companies were researched one by one, and I went through the customer reviews of 13.
- **New companies, not a watch list** (`lsradar/collectors/wide.py`, `lsradar/census.py`, `data/new_companies.csv`): start from everything new in the company register and keep what also shows up elsewhere. 380 everyday App Store searches returned 50,259 apps on 23 Dec 2026; 939 of the companies selling them were registered since January 2025. Those get read by hand. Tested on 25 startups from funding round-ups and 9 Lightspeed deals, the two routes together would have found 6 and 8 before the first reported round (`data/recall_test.csv`). Eight months before the deal was announced, which is the fairer test, they would have found 4 and 4. My old list of 187 names would have found 1 and 2.
- **The register check** (`lsradar/registry.py`, `data/registry_cases.csv`): an Indian startup has to be a registered company before it can sell shares to a fund, and the register names its directors. So I keep a list of senior people from consumer companies, listed and private, and look for their names on brand-new companies. All 10 recent Lightspeed consumer deals with both dates were registered before the first funding news, by a median of 48 weeks. It misses founders who aren't on the list, common names, companies registered abroad, and people funded before the paperwork.

- **The live list** (`data/open_founders.csv`): senior people who have left Indian consumer companies and said publicly they're starting something, with no funding round I could find. Checked by hand, every line linked.
- **What gives a founder away** (`data/exits_study.csv`): 142 senior exits traced. Of 114 who left before 2026, 22 went on to start a company. Among the 13 who said they would, 9 did. Among the 33 who gave another reason, 3 did, and two of those only turned up in the register.
- **Resignation letters** (`lsradar/collectors/filings.py`): Indian listed companies must file senior resignations, and since July 2023 the letters, with the stock exchange. I read 74 senior exits from consumer internet companies: 4 mention a new venture, 9 point to pursuits of their own, and the rest cite personal reasons, another job or nothing at all. The collector works out the name, role and reason, but the exchange doesn't answer GitHub's servers, so this step runs from a browser and not in the daily job.
- **The test that matters**: Mohit Gupta's exit from Zomato was filed on 18 November 2022. TechCrunch reported him pitching investors, Lightspeed India among them, on 17 July 2023. The filing came 34 weeks earlier.
- **Letter plus registry**: Delhivery's COO wrote of "other entrepreneurial interests" in a letter filed on 8 August 2026. The company registry already listed him as a director of snack maker Ace Foods, which raised $5 million on 5 December with him as CEO. I found this while checking my own list, where he'd been wrongly marked as unfunded, so it shows what was findable and not a prediction.

## What it does

1. **Finds** companies from 12 India App Store category charts, about 45 searches on both Google Play and the App Store, funding news (Inc42, Entrackr and Google News searches for small rounds), and press reports of senior people leaving large consumer companies. Public launches without an app are added by hand in `data/launches.csv`.
2. **Checks** each one before scoring (`lsradar/gates.py`): proof it's Indian, under 4 years old, a company and not a hobby app, bank or book, and still being used after 6 months. The board shows how many each check removed.
3. **Scores** each company three ways, kept separate:
   - *Looks like past deals*: a 7-part rubric built from Lightspeed India's early-stage consumer deals since 2016 (25 found; growth cheques such as Zepto and PhysicsWallah are left out).
   - *Fits what they want now*: seven checks taken from what Lightspeed India's partners wrote and said in 2026, each with its source (`thesis.yaml`).
   - *Momentum*: chart climbs, rating growth, install speed, review pace, shipping speed, recent rounds.
4. **Flags rivals**: a company that competes head-on with a Lightspeed portfolio company is listed separately, since a fund rarely backs both (`conflicts.yaml`).
5. **Publishes** the board, a page per company with the evidence for every point, category heat, and an exit watch.
6. **Keeps score of itself**: the first day a company reaches the top 10 is logged in `data/ledger.csv`, and any later funding round is added to it.

## What the first live run taught me

The demo looked fine. The first real run (22 Dec 2026) put a British driving-theory app, Procreate and "BharatPe gets RBI approval" near the top. The causes: paid-app charts, no proof-of-India check, every app counting as a "new entrant" on day one, and headlines read as funding rounds without an amount. All four are fixed and each has a test in `tests/test_gates.py`. That run's data was thrown away and the ledger starts after it; the old files are still in the git history.

Checking the better runs by hand taught me two more things. The best matches were often rivals of companies Lightspeed already owns, so those now get their own list. And one of them led me to Stimuler, a Lightspeed deal missing from my own list. It's in now.

## Would it have been early enough?

Announcement dates flatter sourcing tools. SuperLiving's founder [said on Lightspeed's own show](https://www.youtube.com/watch?v=B1LDJF7UuUg) that they had been talking for almost 8 months before the Series A. So the test here is strict: did a findable trace exist more than 8 months before the round?

| | Deals |
| --- | --- |
| Trace 6+ months before the announcement | 7 of 10 |
| Trace before Lightspeed's likely first conversation | **5 of 10** |

It would have missed Slikk, Emversity, Bachatt, Zomint and Stable Money. Run `python -m lsradar.leadtime` to see every date.

## Time machine

The Internet Archive keeps old Google Play pages. `python -m lsradar.timemachine` runs today's rules on pages saved before each round and ranks them against today's field:

| Deal | Best rank before the round | How long before |
| --- | --- | --- |
| SuperLiving | 1 of 142 (12 without the 2026 thesis score) | 3.4 months |
| Seekho | 18 of 142 | 17.1 months |
| Stimuler | 20 of 142 | 3.8 months |
| Oolka | 26 of 142 | 5.0 months |
| Slikk | 69 of 142 | 0.9 months |
| Trackk | 82 of 142 | 3.4 months |

All six would have been found. Four would have ranked in the top fifth, and only Seekho did so before Lightspeed's likely first conversation. The method page has every row, the archive links and the caveats.

## Choices and trade-offs

- **Rules, not a model.** 25 deals are too few to train on. Rules are cruder but every point can be read and argued with.
- **Three scores, not one.** Resembling old deals and fitting the new AI-focused fund are different things. One blended number would hide that.
- **Unknown is not bad.** If the founder isn't public, the board shows a range ("52, up to 82") and lists the company for a manual look.
- **No points for college or follower counts.** Published tests on founder profiles found prestige misled more than it helped.
- **Reviews stand in for retention.** Retention isn't public, so the tool counts happy reviewers who describe regular use or name a result. It's a rough stand-in, shown with its sample size.
- **People stay private.** New companies found in the register that nobody has reported are never listed. Only people who have said it publicly, in the press or in a filing, are named. Someone who has quietly changed a job title hasn't agreed to be on a list; notes on them are read from `private/`, which is never uploaded. The Founders page links to LinkedIn searches a reader runs in their own account.
- **Polite, or not at all.** The filings collector says who it is and stops after three refusals. When the exchange turned GitHub away, I switched it off there instead of disguising it as a browser.
- **Free, so slower.** No paid data. Claude reviews the top companies in a browser instead, and those reviews live in `data/claude_reviews.json`.

## Run it yourself

```bash
pip install -r requirements.txt
python -m lsradar.run --demo     # fictional data, no network
python -m lsradar.run            # live
python -m lsradar.leadtime       # the lead-time test
python -m pytest -q
```

Settings are in `config.yaml`. YouTube, Tavily and Anthropic keys are optional; without them those steps are skipped.

## Layout

| Path | What's there |
| --- | --- |
| `rubric.yaml` | Past-deal rubric |
| `conflicts.yaml` | What a direct rival of each Lightspeed company looks like |
| `thesis.yaml` | What Lightspeed India says it wants now, with sources |
| `lsradar/` | Collectors, checks, matching, scoring, page builder |
| `data/` | Past deals, control group, open founders, exits study, lead-time dates, ledger, daily database |
| `docs/` | The published board |
| `tests/` | Tests, run before every daily job |

## Limits

- Founders are the biggest part of the score and the hardest thing to find automatically.
- The rubric was built from the same deals it was checked on, so that check is a sanity test and not proof. The ledger is the real test, and it needs time.
- Google Play has no official API. The collector reads public pages slowly and could break if they change.
- The 8-month figure comes from one founder's memory of one deal.
- The exits study counts only founders I could trace, so its rates are minimums. It covers exits that made the press or a filing.
- Zepto, CRED, Flipkart and PhonePe aren't listed, so their exits come from the press only.
