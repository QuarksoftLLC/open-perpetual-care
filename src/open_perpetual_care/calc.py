"""Deposit, deadline and checklist calculations over a state record.

Everything here is a reference calculation from the published dataset. It is not legal or
accounting advice: the statute and the regulator are the authority, and the dataset marks
which rules have been checked against them (``verified``).
"""
from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Iterable

CENT = Decimal("0.01")
DUE_SOON_DAYS = 30


def money(x: Any) -> Decimal:
    return Decimal(str(x)).quantize(CENT, rounding=ROUND_HALF_UP)


def _d(x: Any) -> Decimal | None:
    return None if x is None else Decimal(str(x))


def _fmt(x: Decimal) -> str:
    return f"${money(x):,}"


def _num(x: Any) -> str:
    """Print a rule number the same way the JS engine does (10.0 -> '10')."""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


def _on(d: date | None) -> str:
    return d.isoformat() if d else "any date"


def _qty(q: Any) -> int:
    """Quantities must be whole units. Both engines reject anything else."""
    v = Decimal(str(q))
    if v != v.to_integral_value() or v < 1:
        raise ValueError(f"quantity must be a whole number of at least 1, got {q!r}")
    return int(v)


def _pick_variant(rules: list[dict], variant: str | None) -> list[dict]:
    """Rules written for this exact variant win; otherwise the rules with no variant apply."""
    specific = [r for r in rules if r.get("variant") and r.get("variant") == variant]
    return specific or [r for r in rules if not r.get("variant")]


# ---------------------------------------------------------------- versions

def _pd(s: str | None) -> date | None:
    # "unknown" means we have the rule but haven't confirmed its start date: treat it as an open start.
    return date.fromisoformat(s) if s and s != "unknown" else None


def in_effect(rule: dict, on: date | None) -> bool:
    """True when a rule version applies on date ``on``. Open bounds mean 'no known start/end'."""
    if on is None:
        return rule.get("effective_to") is None
    start, end = _pd(rule.get("effective_from")), _pd(rule.get("effective_to"))
    if start is not None and on < start and rule.get("prior_version") == "unknown":
        # We know when this text took effect but don't have the version before it: use this one, with a warning.
        start = None
    return (start is None or start <= on) and (end is None or on < end)


def version_key(rule: dict) -> str:
    return f"{rule.get('id', '?')}@{rule.get('effective_from') or 'base'}"


def pick_deadline(deadline: dict | list | None, on: date | None) -> dict | None:
    if isinstance(deadline, list):
        return next((d for d in deadline if in_effect(d, on)), None)
    if deadline and in_effect(deadline, on):
        return deadline
    return None


def _trace(rule: dict, state: dict, section: str, inputs: dict, math: str, on: date | None) -> dict:
    return {
        "rule": version_key(rule),
        "effective_from": rule.get("effective_from"),
        "effective_to": rule.get("effective_to"),
        "verified_as_of": rule.get("verified_as_of"),
        "evaluated_on": on.isoformat() if on else None,
        "inputs": inputs,
        "math": math,
        "source": rule.get("source"),
        "retrieved": rule.get("retrieved") or state.get("last_reviewed"),
        "verified": bool(rule.get("verified")),
        "statutes": [st["cite"] for st in state[section].get("statutes", [])],
        "change_note": rule.get("change_note"),
    }


# ---------------------------------------------------------------- dates

def end_of_month(d: date) -> date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])


def add_business_days(d: date, n: int) -> date:
    """Add n business days (Mon to Fri). Public holidays are not modelled."""
    cur = d
    while n > 0:
        cur += timedelta(days=1)
        if cur.weekday() < 5:
            n -= 1
    return cur


def add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    year, month = d.year + y, m + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def end_of_quarter(d: date) -> date:
    return end_of_month(date(d.year, ((d.month - 1) // 3) * 3 + 3, 1))


def deposit_due(deadline: dict | None, received: date | None, paid_in_full: date | None = None) -> date | None:
    """Due date for one deposit under a state's deposit_deadline rule, or None if not computable."""
    if not deadline or received is None:
        return None
    kind, days = deadline.get("kind"), deadline.get("days")
    if kind == "months_after_receipt" and deadline.get("months") is not None:
        return add_months(received, deadline["months"])
    if days is None:
        return None
    if kind == "days_after_receipt":
        return received + timedelta(days=days)
    if kind == "business_days_after_receipt":
        return add_business_days(received, days)
    if kind == "days_after_month_end":
        return end_of_month(received) + timedelta(days=days)
    if kind == "days_after_month_paid_in_full":
        return end_of_month(paid_in_full or received) + timedelta(days=days)
    if kind == "days_after_paid_in_full":
        return (paid_in_full or received) + timedelta(days=days)
    if kind == "days_after_following_month_end":
        return end_of_month(add_months(received.replace(day=1), 1)) + timedelta(days=days)
    if kind == "days_after_quarter_end":
        return end_of_quarter(received) + timedelta(days=days)
    return None


def report_due(report: dict, fiscal_year_end: date) -> date | None:
    due = report.get("due") or {}
    kind = due.get("kind")
    if kind == "days_after_fiscal_year_end" and due.get("days") is not None:
        return fiscal_year_end + timedelta(days=due["days"])
    if kind == "fixed_date" and due.get("date"):
        month, day = (int(p) for p in due["date"].split("-"))
        for year in (fiscal_year_end.year, fiscal_year_end.year + 1):
            day_ok = min(day, calendar.monthrange(year, month)[1])
            cand = date(year, month, day_ok)
            if cand > fiscal_year_end:
                return cand
    return None


# ---------------------------------------------------------------- inputs / outputs

@dataclass
class Sale:
    """One cemetery sale (burial right, crypt, niche ...)."""
    item: str                      # ground, crypt, niche, scattering, other
    price: Any
    quantity: int = 1
    sqft: Any = None
    received: date | None = None   # date the payment was received
    paid_in_full: date | None = None
    deposited: date | None = None  # date the trust deposit was actually made, if any
    ref: str | None = None
    cost: Any = None               # construction cost, for rules based on it (e.g. PA crypts)
    variant: str | None = None     # e.g. "underground" crypt, "inner" crypt; picks a variant rule when one exists


@dataclass
class PreneedPayment:
    """One pre-need payment, split by contract line."""
    line: str                      # services, merchandise, cash_advance, outer_burial_container, ...
    amount: Any
    wholesale_cost: Any = None
    received: date | None = None
    deposited: date | None = None
    ref: str | None = None
    variant: str | None = None       # e.g. "guaranteed" price contract
    paid_in_full: date | None = None
    contract_price: Any = None       # for retention rules (seller keeps part of early payments)
    paid_before: Any = None          # amount already paid on this contract before this payment


@dataclass
class Line:
    ref: str | None
    rule_id: str
    fund: str
    basis: str
    amount: Decimal
    verified: bool
    due: date | None = None
    status: str = "n/a"           # on_time, late, pending, overdue, n/a
    note: str = ""
    trace: dict = field(default_factory=dict)


@dataclass
class Result:
    state: str
    lines: list[Line] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def totals(self) -> dict[str, Decimal]:
        out: dict[str, Decimal] = {}
        for ln in self.lines:
            out[ln.fund] = out.get(ln.fund, Decimal("0")) + ln.amount
        return {k: money(v) for k, v in out.items()}

    @property
    def total(self) -> Decimal:
        return money(sum((ln.amount for ln in self.lines), Decimal("0")))

    @property
    def late(self) -> list[Line]:
        return [ln for ln in self.lines if ln.status in ("late", "overdue")]

    def to_dict(self) -> dict:
        return {
            "state": self.state,
            "total": str(self.total),
            "totals": {k: str(v) for k, v in self.totals.items()},
            "lines": [
                {"ref": ln.ref, "rule_id": ln.rule_id, "fund": ln.fund, "basis": ln.basis,
                 "amount": str(money(ln.amount)), "verified": ln.verified,
                 "due": ln.due.isoformat() if ln.due else None, "status": ln.status, "note": ln.note,
                 "trace": ln.trace}
                for ln in self.lines
            ],
            "warnings": self.warnings,
        }


def _timing(deadline: dict | None, received: date | None, paid_in_full: date | None,
            deposited: date | None, as_of: date | None) -> tuple[date | None, str]:
    due = deposit_due(deadline, received, paid_in_full)
    if due is None:
        return None, "n/a"
    if deposited is not None:
        return due, "late" if deposited > due else "on_time"
    if as_of is not None and as_of > due:
        return due, "overdue"
    return due, "pending"


# ---------------------------------------------------------------- perpetual care

def rule_amount(rule: dict, price: Any, sqft: Any = None,
                missing: str = "price") -> tuple[Decimal, list[str], str]:
    """Per-unit deposit for one rule: max(percent of price, min_amount, per_sqft*sqft), capped, plus flat.

    Returns (amount, notes, math) where math is a readable account of the calculation."""
    notes: list[str] = []
    price_d = _d(price)
    candidates: list[tuple[Decimal, str]] = []
    if rule.get("percent") is not None and price_d is None:
        notes.append(f"{rule['id']}: {missing} missing, percent part skipped")
    elif rule.get("percent") is not None:
        candidates.append((price_d * _d(rule["percent"]) / Decimal(100), f"{_num(rule['percent'])}% x {_fmt(price_d)}"))
    if rule.get("min_amount") is not None:
        candidates.append((_d(rule["min_amount"]), f"minimum {_fmt(_d(rule['min_amount']))}"))
    if rule.get("per_sqft") is not None:
        if sqft is None:
            notes.append(f"{rule['id']}: square footage missing, per-sq-ft floor skipped")
        else:
            candidates.append((_d(rule["per_sqft"]) * _d(sqft), f"{_fmt(_d(rule['per_sqft']))}/sq ft x {_num(sqft)} sq ft"))
    if candidates:
        amount = max(c[0] for c in candidates)
        if len(candidates) > 1:
            math = "greater of (" + ", ".join(f"{t} = {_fmt(v)}" for v, t in candidates) + f") = {_fmt(amount)}"
        else:
            math = f"{candidates[0][1]} = {_fmt(amount)}"
    else:
        amount, math = Decimal("0"), ""
    if rule.get("cap") is not None and amount > _d(rule["cap"]):
        amount = _d(rule["cap"])
        math += f", capped at {_fmt(amount)}"
    if rule.get("flat_amount") is not None:
        amount += _d(rule["flat_amount"])
        math = (math + " + " if math else "") + f"{_fmt(_d(rule['flat_amount']))} flat = {_fmt(amount)}"
    return amount, notes, math


def perpetual_care(state: dict, sales: Iterable[Sale] = (), interments: int = 0,
                   as_of: date | None = None, interment_fee: Any = None) -> Result:
    """Required perpetual care deposits. Each sale is judged by the rule versions in effect on its
    received date (or ``as_of`` when it has none). Interments are judged on ``as_of``."""
    pc = state["perpetual_care"]
    res = Result(state=state["state"])
    if pc.get("status") in ("none", "unknown"):
        res.warnings.append(f"{state['name']}: no state perpetual care trust rule in the dataset (status {pc.get('status')}).")
        return res
    rules = pc.get("deposits") or []
    default_fund = pc.get("program_name") or "Perpetual care trust"
    for i, s in enumerate(sales):
        ref = s.ref or f"sale {i + 1}"
        on = s.received or as_of
        live = [r for r in rules if in_effect(r, on)]
        matched = (_pick_variant([r for r in live if r["item"] == "any_sale"], s.variant)
                   + _pick_variant([r for r in live if r["item"] == s.item], s.variant))
        qty = _qty(s.quantity)
        if not matched:
            res.warnings.append(f"{ref}: no {state['state']} deposit rule in effect on {_on(on)} for item '{s.item}'.")
            continue
        for r in matched:
            deadline = pick_deadline(r.get("deposit_deadline") or pc.get("deposit_deadline"), on)
            if r.get("basis") == "construction_cost":
                per_unit, notes, math = rule_amount(r, s.cost, s.sqft, "construction cost")
            else:
                per_unit, notes, math = rule_amount(r, s.price, s.sqft)
            if qty != 1:
                math += f", x {qty} units = {_fmt(per_unit * qty)}"
            due, status = _timing(deadline, s.received, s.paid_in_full, s.deposited, as_of)
            inputs = {"item": s.item, "variant": s.variant, "price": None if s.price is None else _num(s.price),
                      "quantity": qty, "sqft": s.sqft, "cost": s.cost,
                      "received": s.received.isoformat() if s.received else None,
                      "paid_in_full": s.paid_in_full.isoformat() if s.paid_in_full else None}
            res.lines.append(Line(ref, r["id"], r.get("fund") or default_fund, r["description"],
                                  per_unit * qty, bool(r.get("verified")), due, status, "; ".join(notes),
                                  _trace(r, state, "perpetual_care", inputs, math, on)))
            res.warnings.extend(notes)
    if interments:
        irules = [r for r in rules if r["item"] == "interment" and in_effect(r, as_of)]
        if not irules:
            res.warnings.append(f"{state['state']}: no per-interment deposit rule in the dataset.")
        for r in irules:
            per_unit, notes, math = rule_amount(r, interment_fee, None, "interment fee")
            math += f", x {interments} interments = {_fmt(per_unit * interments)}"
            res.warnings.extend(notes)
            res.lines.append(Line(f"{interments} interments", r["id"], r.get("fund") or default_fund,
                                  r["description"], per_unit * interments, bool(r.get("verified")),
                                  trace=_trace(r, state, "perpetual_care", {"interments": interments, "interment_fee": interment_fee},
                                               math, as_of), note="; ".join(notes)))
    _flag_unverified(res, pc, as_of)
    return res


# ---------------------------------------------------------------- pre-need

def preneed(state: dict, payments: Iterable[PreneedPayment] = (), as_of: date | None = None) -> Result:
    pn = state["preneed"]
    res = Result(state=state["state"])
    if pn.get("status") in ("none", "unknown"):
        res.warnings.append(f"{state['name']}: no state pre-need trust rule in the dataset (status {pn.get('status')}).")
        return res
    for i, p in enumerate(payments):
        ref = p.ref or f"payment {i + 1}"
        on = p.received or as_of
        rules = [r for r in pn.get("trust_rules") or [] if in_effect(r, on)]
        matched = (_pick_variant([r for r in rules if r["line"] == p.line], p.variant)
                   or _pick_variant([r for r in rules if r["line"] == "all"], p.variant))
        if not matched:
            res.warnings.append(f"{ref}: no {state['state']} trust rule in effect on {_on(on)} for line '{p.line}'.")
            continue
        r = dict(matched[0])
        r.setdefault("id", f"{state['state'].lower()}-preneed-{r['line'].replace('_', '-')}")
        cands: list[tuple[Decimal, str]] = []
        ret = r.get("retention")
        if ret and p.contract_price is not None:
            cap = _d(p.contract_price) * _d(ret["cap_percent"]) / Decimal(100)
            share = _d(ret["share_percent"]) / Decimal(100)
            before = min(share * (_d(p.paid_before) or Decimal("0")), cap)
            keep = max(min(share * _d(p.amount), cap - before), Decimal("0"))
            cands.append((_d(p.amount) - keep,
                          f"{_fmt(_d(p.amount))} paid - {_fmt(keep)} kept by seller ({_num(ret['share_percent'])}% of each payment "
                          f"until {_num(ret['cap_percent'])}% of the {_fmt(_d(p.contract_price))} contract)"))
        elif r.get("percent") is not None:
            if ret:
                res.warnings.append(f"{ref}: contract price missing, used the {_num(r['percent'])}% approximation "
                                    "instead of the seller-retention rule")
            cands.append((_d(p.amount) * _d(r["percent"]) / Decimal(100), f"{_num(r['percent'])}% x {_fmt(_d(p.amount))}"))
        if r.get("wholesale_multiple") is not None:
            if p.wholesale_cost is None:
                res.warnings.append(f"{ref}: wholesale cost missing, {_num(r['wholesale_multiple'])}x wholesale floor skipped")
            else:
                cands.append((_d(p.wholesale_cost) * _d(r["wholesale_multiple"]),
                              f"{_num(r['wholesale_multiple'])} x wholesale {_fmt(_d(p.wholesale_cost))}"))
        amount = max((c[0] for c in cands), default=Decimal("0"))
        math = ("greater of (" + ", ".join(f"{t} = {_fmt(v)}" for v, t in cands) + f") = {_fmt(amount)}"
                if len(cands) > 1 else (f"{cands[0][1]} = {_fmt(amount)}" if cands else ""))
        deadline = pick_deadline(r.get("deposit_deadline") or pn.get("deposit_deadline"), on)
        due, status = _timing(deadline, p.received, p.paid_in_full, p.deposited, as_of)
        inputs = {"line": p.line, "variant": p.variant, "amount": _num(p.amount), "wholesale_cost": p.wholesale_cost,
                  "contract_price": p.contract_price, "paid_before": p.paid_before,
                  "received": p.received.isoformat() if p.received else None,
                  "paid_in_full": p.paid_in_full.isoformat() if p.paid_in_full else None}
        res.lines.append(Line(ref, r["id"], "Pre-need trust", r["description"], amount, bool(r.get("verified")),
                              due, status, trace=_trace(r, state, "preneed", inputs, math, on)))
    _flag_unverified(res, pn, as_of)
    return res


def _flag_unverified(res: Result, section: dict, on: date | None = None) -> None:
    if any(not ln.verified for ln in res.lines):
        res.warnings.append("Some amounts use rules not yet checked against the statute (verified: false).")
    dl = pick_deadline(section.get("deposit_deadline"), on)
    if dl and not dl.get("verified"):
        res.warnings.append("The deposit deadline for this state is not verified.")
    def _line_day(ln):
        ev = ln.trace.get("evaluated_on")
        return date.fromisoformat(ev) if ev else on
    if any(_line_day(ln) and ln.trace.get("effective_from") not in (None, "unknown")
           and _line_day(ln) < date.fromisoformat(ln.trace["effective_from"]) for ln in res.lines):
        res.warnings.append("This date is before the current text of some rules took effect, and we don't have the "
                            "earlier version. The amounts use the current rule.")
    if (any(_line_day(ln) and _before_check(ln.trace.get("effective_from"), ln.trace.get("verified_as_of"), _line_day(ln))
            for ln in res.lines)
            or (on and dl and _before_check(dl.get("effective_from"), dl.get("verified_as_of"), on))):
        res.warnings.append("This date is before we confirmed some of these rules in force, and their start dates "
                            "aren't known yet (effective_from: unknown). The law may have been different then.")


def _before_check(effective_from: str | None, verified_as_of: str | None, on: date) -> bool:
    """True when a rule with an unknown start date is applied to a date before we last read it in force."""
    return effective_from == "unknown" and bool(verified_as_of) and on < date.fromisoformat(verified_as_of)


# ---------------------------------------------------------------- reports and checklist

def report_status(state: dict, fiscal_year_end: date, as_of: date,
                  filed: dict[str, date] | None = None) -> list[dict]:
    """Status of every required report for one fiscal year. ``filed`` maps report name to filing date."""
    filed = filed or {}
    out = []
    for part in ("perpetual_care", "preneed"):
        sec = state[part]
        pens = [p for p in sec.get("penalties", []) if p.get("per_day") and in_effect(p, fiscal_year_end)]
        for r in sec.get("reports", []):
            if not in_effect(r, fiscal_year_end):
                continue
            per_day = next((p["per_day"] for p in pens if p.get("report_id") == r.get("id")),
                           next((p["per_day"] for p in pens if not p.get("report_id")), None))
            due = report_due(r, fiscal_year_end)
            f = filed.get(r["name"])
            if due is None:
                status = "check"
            elif f is not None:
                status = "filed_late" if f > due else "filed"
            elif as_of > due:
                status = "late"
            elif (due - as_of).days <= DUE_SOON_DAYS:
                status = "due_soon"
            else:
                status = "upcoming"
            days_late = (as_of - due).days if status == "late" else ((f - due).days if status == "filed_late" else 0)
            out.append({
                "program": part, "report": r["name"], "due": due.isoformat() if due else None,
                "due_text": r["due"]["text"], "status": status, "days_late": days_late,
                "penalty_estimate": str(money(per_day * days_late)) if per_day and days_late else None,
                "verified": bool(r.get("verified")), "form_url": r.get("form_url"),
                "rule": version_key(r), "source": r.get("source"),
            })
    return out


def checklist(state: dict, fiscal_year_end: date | None = None, as_of: date | None = None) -> list[str]:
    """A plain-language compliance checklist for one state."""
    items: list[str] = []
    on = as_of
    for part, label in (("perpetual_care", "Perpetual care"), ("preneed", "Pre-need")):
        sec = state[part]
        if sec.get("status") in ("none", "unknown"):
            items.append(f"{label}: no state trust rule in the dataset ({sec.get('status')}). Confirm with the regulator.")
            continue
        reg = (sec.get("regulator") or {}).get("name") or "the state regulator"
        tag = "" if sec.get("verified") else " (some rules unverified)"
        items.append(f"{label}{tag}: regulator is {reg}.")
        if part == "perpetual_care":
            if sec.get("minimum_fund"):
                items.append(f"Keep the minimum fund: {sec['minimum_fund']['text']}")
            for r in sec.get("deposits", []):
                if in_effect(r, on):
                    items.append(f"Deposit: {r['description']}")
        else:
            for r in sec.get("trust_rules", []):
                if in_effect(r, on):
                    items.append(f"Trust: {r['description']}")
        dl = pick_deadline(sec.get("deposit_deadline"), on)
        if dl:
            items.append(f"Deposit timing: {dl['text']}")
        for r in sec.get("reports", []):
            if not in_effect(r, on):
                continue
            line = f"File: {r['name']}, {r['due']['text']}"
            if fiscal_year_end:
                d = report_due(r, fiscal_year_end)
                if d:
                    line += f" (for FYE {fiscal_year_end.isoformat()}: {d.isoformat()})"
            if r.get("cpa_audit"):
                line += f" CPA: {r['cpa_audit']}"
            items.append(line)
        for p in sec.get("penalties", []):
            if in_effect(p, on):
                items.append(f"Penalty: {p['text']}")
    items.append("This is a reference, not legal advice. Check the statute and your regulator.")
    return items
