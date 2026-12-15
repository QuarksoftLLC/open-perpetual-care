# Rules engine: format, versioning, evaluation

## The pick: plain YAML with dated rule versions, plus a small evaluator in Python and JavaScript

We looked at Catala (a programming language for law), OpenFisca (Python tax-benefit engine with dated
parameters), DMN decision tables, and JSON Logic.

- Catala and DMN are strong but heavy. A cemetery board treasurer can't review a pull request in them.
- JSON Logic is light but has no idea of time or sources.
- OpenFisca's idea of dated parameter values is the right one, but its engine is built for tax and benefit
  systems with households and periods. That's more than we need.

Nearly every rule here has one shape: *greater of X% of a basis, a dollar minimum, or $Y per square foot,
capped at Z, plus a flat amount*, a deposit clock, and a report due date. So each rule is a small declarative YAML
record in that fixed shape, with OpenFisca-style `effective_from` / `effective_to` dates. The evaluator is a few
hundred lines, and the same logic runs in the browser.

## A rule version

```yaml
- id: ca-ground                # stable across versions
  item: ground                 # ground, crypt, niche, scattering, interment, any_sale, other
  description: Greater of 10% of net price or $250 per grave.
  percent: 10
  basis: net_price             # gross_price, net_price, payment, construction_cost, interment_fee
  min_amount: 250              # greater-of floor
  per_sqft: null               # greater-of $/sq ft
  cap: 10000                   # applied after the greater-of
  flat_amount: null            # added last
  effective_from: "2024-01-01" # first day in force (null = start not researched)
  effective_to: null           # first day NOT in force (null = still in force)
  retrieved: "2026-12-15"      # date we read the source
  source: https://...          # statute or regulator page
  verified: true
  change_note: Stats. 2021 ch. 442 replaced the per-square-foot table.
```

Deposit per unit = `max(percent% x basis, min_amount, per_sqft x sqft)`, then `min(.., cap)`, then `+ flat_amount`.
Pre-need trust rules: `max(percent% x amount, wholesale_multiple x wholesale_cost)`.
Deposit deadlines (`days_after_month_end`, `days_after_receipt`, `business_days_after_receipt`,
`days_after_month_paid_in_full`) and reports (`days_after_fiscal_year_end`, `fixed_date`) are versioned the same way.

## Evaluating as of a date

Each sale or payment is judged by the rule versions in effect on its received date. Things without a date
(interments, the checklist) use the `as_of` date. "What did NY require on 2024-06-30" is
`checklist(load_state("NY"), as_of=date(2024, 6, 30))`.

## Explanation trace

Every result line carries:

```json
{"rule": "tx-ground@base", "effective_from": null, "effective_to": null, "evaluated_on": "2026-05-10",
 "inputs": {"item": "ground", "price": "5000", "sqft": 200, ...},
 "math": "greater of (15% x $5,000.00 = $750.00, $1.75/sq ft x 200 sq ft = $350.00) = $750.00",
 "source": "https://...", "retrieved": "2026-12-15", "verified": true,
 "statutes": ["Tex. Health & Safety Code 712.028"], "change_note": null}
```

## The audit trail

1. **Rules live in git.** Every change is a reviewed pull request with a CHANGELOG line, so history is the audit trail.
2. **A change in the law is a new version.** Close the old one with `effective_to`, add a new record with the same
   `id` and a new `effective_from`, a `change_note` and a source. Answers for dates before the change don't move.
3. **The lock.** `data/rules.lock.json` holds a fingerprint of each version's logic. `scripts/lock.py` fails if a
   published version's numbers change in place. New versions are added with `scripts/lock.py --add`. Fixing our own
   transcription error is `scripts/lock.py --correct KEY --note "..."`, which writes a CHANGELOG correction line.
4. **Golden answers.** `tests/golden/XX.json` pins answers per state. Both engines must reproduce them exactly,
   trace included. A legitimate new version that changes a pinned case is re-pinned with
   `scripts/golden.py --rebase XX --note "..."`, also logged.
5. **History view.** `scripts/build_site.py` puts each state's rule-version timeline and git history into the site.

Rule-change alerts come straight from this: a new version key in the lock is a change someone should hear about.

## Variants

Some states trust a different share for different contract types (Iowa: 80% on guaranteed-price contracts,
100% on non-guaranteed). Both rules are listed. The engine uses the first rule that matches a line, so the first
one listed is the default. Contract-type variants as a first-class input are on the roadmap.
