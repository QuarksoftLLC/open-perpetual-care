from datetime import date
from decimal import Decimal

from open_perpetual_care import PreneedPayment, Sale, checklist, deposit_due, report_status, rule_amount
from open_perpetual_care.calc import add_business_days

STATE = {
    "state": "ZZ", "name": "Testland", "last_reviewed": "2026-12-15",
    "perpetual_care": {
        "status": "required", "program_name": "Care fund", "statutes": [{"cite": "ZZ 1", "verified": True}],
        "deposits": [
            {"id": "zz-ground", "item": "ground", "description": "g", "percent": 10, "min_amount": 250, "cap": 1000, "verified": True},
            {"id": "zz-crypt", "item": "crypt", "description": "c", "percent": 7, "min_amount": 105, "verified": False},
            {"id": "zz-int", "item": "interment", "description": "i", "flat_amount": 35, "verified": True},
        ],
        "deposit_deadline": {"kind": "days_after_month_end", "days": 30, "text": "30 days after month end", "verified": True},
        "reports": [{"name": "Annual", "due": {"kind": "days_after_fiscal_year_end", "days": 90, "text": "90 days"}, "verified": True}],
        "penalties": [{"text": "$100/day", "per_day": 100, "verified": True}],
    },
    "preneed": {
        "status": "required", "statutes": [],
        "trust_rules": [
            {"line": "services", "percent": 70, "description": "s", "verified": True},
            {"line": "merchandise", "percent": 30, "wholesale_multiple": 1.1, "description": "m", "verified": True},
        ],
        "deposit_deadline": {"kind": "business_days_after_receipt", "days": 10, "text": "10 business days", "verified": False},
        "reports": [{"name": "Trust report", "due": {"kind": "fixed_date", "date": "04-01", "text": "April 1"}, "verified": True}],
        "penalties": [],
    },
}


def test_greater_of_floor_and_cap():
    assert rule_amount(STATE["perpetual_care"]["deposits"][0], 1000)[0] == Decimal("250")
    assert rule_amount(STATE["perpetual_care"]["deposits"][0], 5000)[0] == Decimal("500")
    assert rule_amount(STATE["perpetual_care"]["deposits"][0], 50000)[0] == Decimal("1000")


def test_perpetual_care_totals_and_timing():
    from open_perpetual_care import perpetual_care
    r = perpetual_care(STATE, [Sale("ground", 5000, received=date(2026, 1, 15), deposited=date(2026, 3, 5)),
                               Sale("crypt", 10000, received=date(2026, 1, 15))], interments=10, as_of=date(2026, 6, 1))
    assert str(r.total) == "1550.00"
    assert [l.status for l in r.lines[:2]] == ["late", "overdue"]
    assert r.lines[0].due == date(2026, 3, 2)
    assert any("not yet checked" in w for w in r.warnings)
    assert r.lines[2].trace["math"] == "$35.00 flat = $35.00, x 10 interments = $350.00"


def test_preneed_wholesale_floor():
    from open_perpetual_care import preneed
    r = preneed(STATE, [PreneedPayment("merchandise", 4000, wholesale_cost=1500), PreneedPayment("services", 1000)])
    assert [str(l.amount) for l in r.lines] == ["1650.0", "700"]
    assert "greater of (30% x $4,000.00 = $1,200.00, 1.1 x wholesale $1,500.00 = $1,650.00)" in r.lines[0].trace["math"]


def test_business_days_skip_weekend():
    assert add_business_days(date(2026, 12, 11), 1) == date(2026, 12, 14)  # Fri -> Mon
    assert deposit_due({"kind": "business_days_after_receipt", "days": 10}, date(2026, 12, 1)) == date(2026, 12, 15)


def test_report_status_and_penalty():
    rs = report_status(STATE, date(2025, 12, 31), date(2026, 4, 10))
    annual = next(r for r in rs if r["report"] == "Annual")
    assert annual["due"] == "2026-03-31" and annual["status"] == "late" and annual["penalty_estimate"] == "1000.00"
    trust = next(r for r in rs if r["report"] == "Trust report")
    assert trust["due"] == "2026-04-01" and trust["status"] == "late"


def test_checklist_has_disclaimer():
    items = checklist(STATE, date(2025, 12, 31))
    assert items[-1].startswith("This is a reference, not legal advice")
