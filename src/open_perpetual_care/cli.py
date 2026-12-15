"""Command line: opc states | opc show NY | opc calc NY --sales sales.csv | opc checklist NY --fye 2025-12-31"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date

from . import calc
from .data import list_states, load_state

DISCLAIMER = "Reference only, not legal advice. Check the statute and your regulator."


def _date(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


def _read_sales(path: str) -> list[calc.Sale]:
    with open(path, newline="") as f:
        return [calc.Sale(item=r["item"], price=r["price"], quantity=int(r.get("quantity") or 1),
                          sqft=r.get("sqft") or None, received=_date(r.get("received")),
                          paid_in_full=_date(r.get("paid_in_full")), deposited=_date(r.get("deposited")),
                          ref=r.get("ref") or None) for r in csv.DictReader(f)]


def _read_payments(path: str) -> list[calc.PreneedPayment]:
    with open(path, newline="") as f:
        return [calc.PreneedPayment(line=r["line"], amount=r["amount"], wholesale_cost=r.get("wholesale_cost") or None,
                                    received=_date(r.get("received")), deposited=_date(r.get("deposited")),
                                    ref=r.get("ref") or None) for r in csv.DictReader(f)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="opc", description="Cemetery perpetual care and pre-need trust rules. " + DISCLAIMER)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("states")
    p = sub.add_parser("show"); p.add_argument("state")
    p = sub.add_parser("calc")
    p.add_argument("state"); p.add_argument("--sales"); p.add_argument("--preneed")
    p.add_argument("--interments", type=int, default=0); p.add_argument("--as-of")
    p = sub.add_parser("checklist")
    p.add_argument("state"); p.add_argument("--fye"); p.add_argument("--as-of")
    a = ap.parse_args(argv)

    if a.cmd == "states":
        for c in list_states():
            s = load_state(c)
            print(f"{c}  pc={s['perpetual_care']['status']:<8} preneed={s['preneed']['status']:<8} {s['name']}")
        return 0
    st = load_state(a.state)
    if a.cmd == "show":
        print(json.dumps(st, indent=2, default=str))
        return 0
    as_of = _date(a.as_of) or date.today()
    if a.cmd == "calc":
        out = {}
        if a.sales or a.interments:
            out["perpetual_care"] = calc.perpetual_care(st, _read_sales(a.sales) if a.sales else [], a.interments, as_of).to_dict()
        if a.preneed:
            out["preneed"] = calc.preneed(st, _read_payments(a.preneed), as_of).to_dict()
        out["disclaimer"] = DISCLAIMER
        print(json.dumps(out, indent=2))
        return 0
    if a.cmd == "checklist":
        fye = _date(a.fye)
        for line in calc.checklist(st, fye, as_of):
            print(f"[ ] {line}")
        if fye:
            print()
            for r in calc.report_status(st, fye, as_of):
                print(f"{r['status']:<10} {r['due'] or '?':<10} {r['report']}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
