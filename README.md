# Open Perpetual Care

US cemetery perpetual care and pre-need trust rules, as versioned data, with a rules engine you can run.

> **Not legal advice.** This is a reference built from public statutes and regulator pages. Laws change and
> we make mistakes. Every rule carries a source link and a `verified` flag. Before you act on a number, read the
> statute and check with your regulator, accountant or attorney.

## Why

Most states make cemeteries put part of every plot sale into a perpetual care (endowment care) trust, and make
funeral homes and cemeteries trust money paid for pre-need goods and services. The rules differ in every state:
different percentages, floors, caps, deposit clocks, report formats and deadlines. They are badly complied with.
The New York State Comptroller found 37% of 1,745 regulated cemeteries had overdue audits and underfunded
maintenance funds at 37 of 64 high-risk cemeteries it checked
([2017 audit](https://www.osc.ny.gov/files/audits/2018-01/sga-2017-16s79.pdf)).
Small nonprofit cemetery boards, often volunteers, have no easy place to look the rules up. This project is that
place, and it's free.


## Sourcing policy

- We cite official sources first: state legislatures, codes, registers and regulator pages. Where the official site won't serve automated agents, we may cite a free public reprint of the statute (such as public.law) whose robots.txt permits agents.
- We fetch with an honest user-agent, check robots.txt first and honor Crawl-delay.
- If a site doesn't permit automated agents, we don't use it. We find a permitted official source or mark the fact "not available".
- On 2026-12-15 we found that part of the first research pass broke this policy. Some fetches used a browser user-agent, and some citations came from sites that don't permit automated agents. Those citations are removed, and the affected rules are marked unverified ("pending re-verification") until they're re-sourced. The amounts didn't change. Statutes are public law, so the problem was how we fetched them, not the facts.

## What's here

| Path | What |
|---|---|
| `data/states/XX.yaml` | One file per state (plus DC): perpetual care and pre-need rules, regulator, statutes, reports, penalties, sources |
| `data/schema.json` | JSON Schema every state file must pass |
| `data/rules.lock.json` | Fingerprint of every published rule version (see [Versioning](docs/RULES-ENGINE.md)) |
| `src/open_perpetual_care/` | Python rules engine (MIT): deposits, deadlines, report status, checklist, explanation traces |
| `site/` | One-page site: browse rules by state, run the calculator in the browser, see each state's rule history |
| `site/engine.js` | The same engine in JavaScript, held to the same golden answers as the Python one |
| `tests/golden/` | Pinned answers per state that both engines must reproduce |

## Quick start

```bash
pip install -e .[dev]
opc states                                   # list states and coverage
opc checklist NY --fye 2025-12-31            # plain checklist plus report due dates
opc calc TX --sales sales.csv --interments 40 --as-of 2026-06-30
```

```python
from datetime import date
from open_perpetual_care import load_state, perpetual_care, Sale

r = perpetual_care(load_state("TX"), [Sale("ground", 5000, sqft=200, received=date(2026, 5, 10))],
                   as_of=date(2026, 6, 30))
print(r.total, r.lines[0].trace["math"])
# greater of (15% x $5,000.00 = $750.00, $1.75/sq ft x 200 sq ft = $350.00) = $750.00
```

Every line comes back with a trace: which rule version fired, its effective dates, the inputs, the math, the
statute and source URL, and the date we retrieved it. That's what you'd hand an auditor.

`sales.csv` columns: `ref,item,price,quantity,sqft,cost,received,paid_in_full,deposited` where `item` is
`ground`, `crypt`, `niche` or `scattering`. Pre-need CSV: `ref,line,amount,wholesale_cost,received,deposited`
where `line` is `services`, `merchandise`, `cash_advance`, `outer_burial_container`, `cemetery_merchandise`,
`cemetery_services`.

## Coverage and the `verified` flag

`verified: true` means we read the rule in the statute text or on the regulator's own page and linked it.
`verified: false` means it came from a secondary source or we couldn't confirm part of it. Each state lists what's
still open in `unverified_items`. The site shows the same flags. Help us flip them: see [CONTRIBUTING](CONTRIBUTING.md).

What the engine does not do: interpret ambiguous statutes, model court orders or regulator waivers, handle public
holidays in business-day clocks, or replace your trustee's statements.

## Development

```bash
python3 scripts/validate.py     # schema and cross-checks
python3 scripts/lock.py         # no published rule version changed in place
python3 -m pytest -q            # golden answers, Python and JS engines
python3 scripts/build_site.py   # writes site/data.json; open site/index.html via any static server
python3 scripts/changes.py      # rule versions added or closed since the last commit (the alert feed)
```

## License

Code and data: MIT. Copyright (c) 2026 Quarksoft, LLC. Statutes quoted are public law.
Maintained by [Quarksoft](https://quarksoft.com).

## Site and request access

The site is at https://perpetualcare.quarksoft.com. The rules by state, rule history and the data are open
to everyone. The calculator asks for a name, email and organization first, so we know who finds it useful.
That form posts to `server/app.py`, a small stdlib endpoint that logs each request and emails it to us.
Everything the calculator computes stays in the browser. The calculator code is in this repo, so you can
also run it yourself with `opc calc` or by opening `site/index.html` locally.
