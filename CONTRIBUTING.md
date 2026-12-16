# Contributing

Cemetery boards, associations, trustees, accountants, attorneys and regulators know these rules better than we do.
Corrections are the most useful thing you can send.

## Report a correction (no GitHub skills needed)

Open an issue titled `XX: what's wrong` (XX = state) with:

1. What the dataset says now (copy the line from the site).
2. What it should say.
3. The source: a link to the statute section or the regulator's page or form. We can only mark a rule verified
   from a primary source.
4. If the law changed: the date the change took effect and the bill or act number.

Please don't send client or consumer records. We never need them.

## Make the change yourself

1. Edit `data/states/XX.yaml`. Keep the shape in `data/schema.json` and `docs/RULES-ENGINE.md`.
2. **If the law changed:** don't edit the old rule. Set its `effective_to` to the first day the new rule applies,
   then add a new record with the same `id`, the new `effective_from`, a `change_note`, `source` and `retrieved`.
3. **If our data was simply wrong:** fix it, then run `python3 scripts/lock.py --correct KEY --note "what and why"`.
4. Set `verified: true` only when you've read the rule in the statute or on the regulator's page, and linked it.
5. Run `python3 scripts/validate.py`, `python3 scripts/lock.py --add` (new versions only) and `python3 -m pytest -q`.
6. Add a line to `CHANGELOG.md` under Unreleased.
7. Open a pull request. A maintainer checks the source before merging.
8. Keep pull request text, commit messages and data notes in the project's voice. Don't name people, internal
   hosts, or internal tools or agents. Say "the maintainers" or "Quarksoft", and describe how a source was read
   (for example "read by a person in a normal browser"), not who read it or on which machine.

## Code

Changes to the engine must land in both `src/open_perpetual_care/calc.py` and `site/engine.js`. The golden tests run
every case through both and fail if they disagree.

## Conduct

Be kind and precise. Many of the people reading this run a cemetery on their own time.

## Fetching sources

Use official sources where you can. Fetch with your tool's own user-agent, never a browser one. Go slow:
one request per page, a few seconds apart per site, and honor Crawl-delay. No crawling or loops. If a site
refuses you, try another source or mark the fact "not available". Label reprints as unofficial.
