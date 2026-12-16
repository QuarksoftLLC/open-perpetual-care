#!/usr/bin/env python3
"""Coverage report: for every state, which rule fields are filled, pending, not available or never researched.

  filled          a value is on file and every rule in it is verified against the source, or we read the
                  law and confirmed it sets nothing for that field (confirmed_none)
  pending         a value is on file but at least one rule in it is not verified yet

Start dates are scored separately ("start date known"): the share of versioned rules whose
effective_from is a real date rather than "unknown". It's its own line in the research plan
(one gap row per state with unknown start dates), and doesn't change the filled numbers.
  not available   we cited a source but it refused an automated request or had no text
  not researched  nothing on file and no note that it was looked for

Gaps are ranked by how much the field matters to a cemetery or funeral home operator
(WEIGHT below) times how far it is from done. Programs a state doesn't have ("none")
count only their statute citation, since there are no deposits to fill.

  python3 scripts/coverage.py            # writes docs/COVERAGE.md and data/coverage.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

ROOT = Path(__file__).resolve().parent.parent

# (program, field, operator weight 1-10, label). Weight = how often an operator needs it to act.
FIELDS = [
    ("perpetual_care", "deposits", 10, "Deposit rates"),
    ("perpetual_care", "deposit_deadline", 9, "Deposit deadline"),
    ("perpetual_care", "reports", 8, "Report due dates"),
    ("perpetual_care", "statutes", 7, "Statute citations"),
    ("perpetual_care", "regulator", 6, "Regulator"),
    ("perpetual_care", "applies_to", 6, "Who it applies to"),
    ("perpetual_care", "principal", 6, "Spending principal"),
    ("perpetual_care", "penalties", 5, "Penalties"),
    ("perpetual_care", "audit_thresholds", 5, "Audit thresholds"),
    ("perpetual_care", "trustee", 4, "Who holds the fund"),
    ("perpetual_care", "minimum_fund", 4, "Minimum fund"),
    ("perpetual_care", "unitrust", 3, "Unitrust option"),
    ("preneed", "trust_rules", 10, "Pre-need trust %"),
    ("preneed", "deposit_deadline", 9, "Pre-need deposit deadline"),
    ("preneed", "reports", 7, "Pre-need reports"),
    ("preneed", "statutes", 7, "Pre-need statutes"),
    ("preneed", "regulator", 6, "Pre-need regulator"),
    ("preneed", "cancellation", 6, "Cancellation and refunds"),
    ("preneed", "seller_retention", 5, "What the seller keeps"),
    ("preneed", "penalties", 5, "Pre-need penalties"),
    ("preneed", "holders", 4, "Who holds pre-need money"),
    ("preneed", "income", 4, "Pre-need income"),
    ("preneed", "audit_thresholds", 4, "Pre-need audits"),
    ("preneed", "insurance_funding_allowed", 3, "Insurance funding"),
]
GAP = {"filled": 0.0, "pending": 0.5, "not available": 0.8, "not researched": 1.0}
STATUSES = list(GAP)


def _items(v):
    if isinstance(v, list):
        return [x for x in v if x not in (None, "", {})]
    if v in (None, "", {}):
        return []
    return [v]


def _refused(state: dict, item) -> bool:
    keys = []
    if isinstance(item, dict):
        keys = [str(item.get(k)) for k in ("id", "cite", "name") if item.get(k)]
    notes = " ".join(state.get("unverified_items") or [])
    return any(k and f"{k}: source not available" in notes for k in keys)


def classify(state: dict, prog: str, field: str) -> str:
    p = state[prog]
    v = p.get(field)
    items = _items(v)
    if not items:
        # Researched and the law sets nothing: counts as done once that's verified.
        none = (p.get("confirmed_none") or {}).get(field)
        if none:
            return "filled" if none.get("verified") else "pending"
        # An empty list on a program the state doesn't have is "filled" (nothing to fill).
        if p.get("status") == "none" and field != "statutes":
            return "filled"
        return "not researched"
    if any(_refused(state, it) for it in items):
        return "not available"
    flags = [it.get("verified") for it in items if isinstance(it, dict) and "verified" in it]
    if field == "regulator" and isinstance(v, dict):
        flags = [any(isinstance(s, dict) and s.get("verified") for s in p.get("statutes") or [])]
    if flags and not all(flags):
        return "pending"
    if not flags and isinstance(items[0], (str, bool, int, float)) and not p.get("verified"):
        # Plain text answer in a program that isn't fully checked yet.
        return "pending"
    return "filled"


START_WEIGHT = 2  # start dates matter for past-date answers, less than the numbers themselves


def _start_dates(s: dict) -> tuple[int, int]:
    """(rules, rules with a known start date) over every versioned rule in a state."""
    from open_perpetual_care.versions import iter_versions
    rules = [r for _, r, kind in iter_versions(s) if kind != "meta"]
    return len(rules), sum(1 for r in rules if r.get("effective_from") not in (None, "unknown"))


def build() -> dict:
    states = {}
    for f in sorted((ROOT / "data" / "states").glob("*.yaml")):
        s = yaml.safe_load(f.read_text())
        rows = {}
        for prog, field, w, label in FIELDS:
            if s[prog].get("status") == "none" and field not in ("statutes",):
                continue
            rows[f"{prog}.{field}"] = classify(s, prog, field)
        counts = {k: sum(1 for x in rows.values() if x == k) for k in STATUSES}
        states[s["state"]] = {"name": s["name"], "fields": rows, "counts": counts,
                              "pc_status": s["perpetual_care"]["status"], "pn_status": s["preneed"]["status"],
                              "open_points": len(s.get("unverified_items") or []),
                              "rules": _start_dates(s)[0], "start_known": _start_dates(s)[1]}
    tot = {k: sum(st["counts"][k] for st in states.values()) for k in STATUSES}
    n = sum(tot.values())
    weights = {f"{p}.{f}": (w, label) for p, f, w, label in FIELDS}
    gaps = []
    for code, st in states.items():
        for key, status in st["fields"].items():
            if status == "filled":
                continue
            w, label = weights[key]
            gaps.append({"state": code, "field": key, "label": label, "status": status,
                         "weight": w, "score": round(w * GAP[status], 2)})
    for code, st in states.items():
        unknown = st["rules"] - st["start_known"]
        if unknown:
            gaps.append({"state": code, "field": "start_dates",
                         "label": f"Rule start dates ({unknown} of {st['rules']} unknown)",
                         "status": "not researched", "weight": START_WEIGHT,
                         "score": round(START_WEIGHT * unknown / st["rules"], 2)})
    gaps.sort(key=lambda g: (-g["score"], g["state"], g["field"]))
    # "Ready" = the four fields an operator acts on first are all filled.
    core = ["perpetual_care.deposits", "perpetual_care.deposit_deadline", "preneed.trust_rules", "preneed.deposit_deadline"]
    ready = sorted(c for c, st in states.items()
                   if all(st["fields"].get(k, "filled") == "filled" for k in core))
    rules = sum(st["rules"] for st in states.values())
    known = sum(st["start_known"] for st in states.values())
    return {"totals": tot, "fields": n, "percent_filled": round(100 * tot["filled"] / n),
            "states_ready": ready, "states": states, "gaps": gaps,
            "start_dates": {"rules": rules, "known": known, "percent_known": round(100 * known / rules) if rules else 0}}


def markdown(cov: dict) -> str:
    t, n = cov["totals"], cov["fields"]
    out = ["# Coverage report", "",
           "Generated by `scripts/coverage.py` from `data/states/*.yaml`. Don't edit by hand.", "",
           f"{n} rule fields across 51 jurisdictions: **{t['filled']} filled ({cov['percent_filled']}%)**, "
           f"{t['pending']} pending verification, {t['not available']} not available (source refused us or had no text), "
           f"{t['not researched']} not researched.", "",
           f"{len(cov['states_ready'])} of 51 have every core operator field filled and verified "
           "(perpetual care deposit rates and deadline, pre-need trust % and deadline): "
           + (", ".join(cov["states_ready"]) or "none") + ".", "",
           f"Start dates, scored separately: {cov['start_dates']['known']} of {cov['start_dates']['rules']} rules "
           f"({cov['start_dates']['percent_known']}%) have a confirmed effective_from. The rest carry "
           "effective_from: unknown plus verified_as_of, the date we last read them in force.", "",
           "## By state", "", "| State | Filled | Pending | Not available | Not researched | Open points | Start dates known |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for code, st in sorted(cov["states"].items(), key=lambda kv: (-kv[1]["counts"]["filled"], kv[0])):
        c = st["counts"]
        out.append(f"| {code} {st['name']} | {c['filled']} | {c['pending']} | {c['not available']} | "
                   f"{c['not researched']} | {st['open_points']} | {st['start_known']} of {st['rules']} |")
    out += ["", "## Gaps ranked by what matters to an operator", "",
            "Score = field weight (10 = deposit rates, the thing an operator needs most) times distance from done "
            "(not researched 1.0, not available 0.8, pending 0.5). Top 60 shown, full list in `data/coverage.json`.", "",
            "| # | Score | State | Field | Status |", "|---:|---:|---|---|---|"]
    for i, g in enumerate(cov["gaps"][:60], 1):
        out.append(f"| {i} | {g['score']} | {g['state']} | {g['label']} | {g['status']} |")
    return "\n".join(out) + "\n"


def main() -> int:
    cov = build()
    (ROOT / "data" / "coverage.json").write_text(json.dumps(cov, indent=1) + "\n")
    (ROOT / "docs" / "COVERAGE.md").write_text(markdown(cov))
    t = cov["totals"]
    print(f"{cov['fields']} fields: {t} ; {cov['percent_filled']}% filled ; core-ready {len(cov['states_ready'])}/51")
    return 0


if __name__ == "__main__":
    sys.exit(main())
