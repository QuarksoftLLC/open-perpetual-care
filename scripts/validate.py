#!/usr/bin/env python3
"""Validate every data/states/*.yaml against data/schema.json plus a few cross-field checks.

Usage: python3 scripts/validate.py [STATE ...]
Exit code 0 when every file passes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "data" / "schema.json").read_text())
STATES = ROOT / "data" / "states"



def _start(rule: dict) -> str:
    """Start date for overlap checks. 'unknown' (start not confirmed) is treated as an open start."""
    s = rule.get("effective_from")
    return "0000" if not s or s == "unknown" else s

def extra_checks(code: str, rec: dict) -> list[str]:
    errs: list[str] = []
    if rec.get("state") != code:
        errs.append(f"state field {rec.get('state')!r} does not match file name {code}")
    for part in ("perpetual_care", "preneed"):
        sec = rec.get(part) or {}
        if sec.get("verified"):
            # A section may only be verified when its core facts are verified.
            if not any(s.get("verified") for s in sec.get("statutes", [])):
                errs.append(f"{part}: verified=true but no statute is verified")
            rules = sec.get("deposits") if part == "perpetual_care" else sec.get("trust_rules")
            if any(not r.get("verified") for r in rules or []):
                errs.append(f"{part}: verified=true but a deposit/trust rule is unverified")
        # Versions of one rule id must not overlap in time.
        for kind in ("deposits", "trust_rules", "reports"):
            by_id: dict = {}
            for r in sec.get(kind) or []:
                by_id.setdefault(r.get("id"), []).append(r)
            for rid, vers in by_id.items():
                for i, a in enumerate(vers):
                    for b in vers[i + 1:]:
                        a0, a1 = _start(a), a.get("effective_to") or "9999"
                        b0, b1 = _start(b), b.get("effective_to") or "9999"
                        if a0 < b1 and b0 < a1:
                            errs.append(f"{part}: versions of {rid} overlap in time")
        for d in sec.get("deposits", []) or []:
            amounts = [d.get(k) for k in ("percent", "flat_amount", "min_amount", "per_sqft")]
            if d.get("item") != "other" and all(a is None for a in amounts):
                errs.append(f"{part}: deposit {d.get('id')} has no amount fields "
                            "(use item 'other' if the rule is truly non-numeric)")
        for r in sec.get("reports", []) or []:
            due = r.get("due", {})
            if due.get("kind") == "days_after_fiscal_year_end" and due.get("days") is None:
                errs.append(f"{part}: report {r.get('name')!r} needs due.days")
            if due.get("kind") == "fixed_date" and not due.get("date"):
                errs.append(f"{part}: report {r.get('name')!r} needs due.date (MM-DD)")
        all_dls = [sec.get("deposit_deadline")] + [r.get("deposit_deadline") for r in
                                                   (sec.get("deposits") or []) + (sec.get("trust_rules") or [])]
        for dls in all_dls:
            for dl in (dls if isinstance(dls, list) else [dls] if dls else []):
                k = dl.get("kind")
                if k == "months_after_receipt":
                    if not dl.get("months"):
                        errs.append(f"{part}: deposit_deadline months_after_receipt needs months")
                elif k == "other":
                    if dl.get("days") is not None:
                        errs.append(f"{part}: deposit_deadline kind other must not set days (the engine ignores it); "
                                    "pick a computable kind")
                elif dl.get("days") is None:
                    errs.append(f"{part}: deposit_deadline kind {k} needs days")
        # Rules with different ids must not both fire on one sale or payment: same item/line, variant
        # and fund, overlapping dates. (Different funds may stack, e.g. NY PMF plus current fund.)
        for kind, field in (("deposits", "item"), ("trust_rules", "line")):
            rs = sec.get(kind) or []
            for i, a in enumerate(rs):
                for b in rs[i + 1:]:
                    if a.get("id") == b.get("id"):
                        continue
                    same = (a.get(field) == b.get(field) and a.get("variant") == b.get("variant")
                            and (a.get("fund") or None) == (b.get("fund") or None))
                    a0, a1 = _start(a), a.get("effective_to") or "9999"
                    b0, b1 = _start(b), b.get("effective_to") or "9999"
                    if same and a0 < b1 and b0 < a1:
                        errs.append(f"{part}: {a.get('id')} and {b.get('id')} both apply to {field} "
                                    f"'{a.get(field)}' at the same time; give one a variant or a fund")
        for kind in ("deposits", "trust_rules", "reports"):
            items = sec.get(kind) or []
            for a in items:
                for b in items:
                    if a is not b and a.get("id") and a.get("id") == b.get("id") \
                            and a.get("effective_from") == b.get("effective_from"):
                        errs.append(f"{part}: two versions of {a['id']} share effective_from")
                if _start(a) != "0000" and a.get("effective_to") and a["effective_to"] <= a["effective_from"]:
                    errs.append(f"{part}: {a.get('id')} effective_to is not after effective_from")
    return errs


def main(argv: list[str]) -> int:
    files = sorted(STATES.glob("*.yaml"))
    if argv:
        want = {a.upper() for a in argv}
        files = [f for f in files if f.stem in want]
    validator = jsonschema.Draft202012Validator(SCHEMA)
    bad = 0
    for f in files:
        try:
            rec = yaml.safe_load(f.read_text())
        except yaml.YAMLError as e:
            print(f"FAIL {f.name}: YAML error: {e}")
            bad += 1
            continue
        errs = [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in validator.iter_errors(rec)]
        if not errs:
            errs = extra_checks(f.stem, rec)
        if errs:
            bad += 1
            print(f"FAIL {f.name}")
            for e in errs[:20]:
                print(f"  - {e}")
        else:
            print(f"ok   {f.name}")
    print(f"{len(files) - bad}/{len(files)} valid")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
