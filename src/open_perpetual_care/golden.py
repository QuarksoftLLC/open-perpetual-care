"""Golden cases: pinned answers that both evaluators (Python and site/engine.js) must reproduce."""
from __future__ import annotations

from datetime import date

from . import calc

# One standard scenario run against every state. Hand-written cases live in tests/golden/cases.yaml.
STANDARD = {
    "name": "standard",
    "as_of": "2026-06-30",
    "fiscal_year_end": "2025-12-31",
    "filed": {},
    "sales": [
        {"ref": "S1", "item": "ground", "price": "5000", "sqft": 200, "received": "2026-05-10", "deposited": "2026-06-20"},
        {"ref": "S2", "item": "crypt", "price": "12000", "cost": "7000", "received": "2026-05-10"},
        {"ref": "S3", "item": "niche", "price": "3000", "quantity": 2, "received": "2026-06-15"},
        {"ref": "S4", "item": "scattering", "price": "500", "received": "2026-06-01"},
    ],
    "interments": 25,
    "interment_fee": "1500",
    "payments": [
        {"ref": "P1", "line": "services", "amount": "6000", "received": "2026-05-10"},
        {"ref": "P2", "line": "merchandise", "amount": "4000", "wholesale_cost": "1500", "received": "2026-05-10", "deposited": "2026-05-12"},
        {"ref": "P3", "line": "cash_advance", "amount": "800", "received": "2026-06-25"},
        {"ref": "P4", "line": "outer_burial_container", "amount": "1500", "wholesale_cost": "700", "received": "2026-06-20"},
    ],
}


def _d(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


def evaluate(state: dict, case: dict) -> dict:
    as_of = _d(case.get("as_of"))
    sales = [calc.Sale(item=s["item"], price=s["price"], quantity=s.get("quantity", 1), sqft=s.get("sqft"),
                       received=_d(s.get("received")), paid_in_full=_d(s.get("paid_in_full")),
                       deposited=_d(s.get("deposited")), ref=s.get("ref"), cost=s.get("cost"),
                       variant=s.get("variant")) for s in case.get("sales", [])]
    pays = [calc.PreneedPayment(line=p["line"], amount=p["amount"], wholesale_cost=p.get("wholesale_cost"),
                                received=_d(p.get("received")), deposited=_d(p.get("deposited")), ref=p.get("ref"),
                                variant=p.get("variant"), paid_in_full=_d(p.get("paid_in_full")),
                                contract_price=p.get("contract_price"), paid_before=p.get("paid_before"))
            for p in case.get("payments", [])]
    out = {
        "perpetual_care": calc.perpetual_care(state, sales, case.get("interments", 0), as_of,
                                              case.get("interment_fee")).to_dict(),
        "preneed": calc.preneed(state, pays, as_of).to_dict(),
    }
    if case.get("fiscal_year_end"):
        fye = _d(case["fiscal_year_end"])
        filed = {k: _d(v) for k, v in (case.get("filed") or {}).items()}
        out["reports"] = calc.report_status(state, fye, as_of, filed)
        out["checklist"] = calc.checklist(state, fye, as_of)
    return out
