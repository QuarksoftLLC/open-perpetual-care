"""The state-first checklist (site/checklist.js), run under Node against the built site data."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
from open_perpetual_care.data import all_states  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
ROLES = ["cemetery", "funeral", "cpa"]


def cards(cases):
    payload = {"states": all_states(), "coverage": build_site._coverage_summary(), "cases": cases}
    r = subprocess.run(["node", str(ROOT / "tests" / "checklist_runner.js")], input=json.dumps(payload, default=str),
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def items(card, kind=None):
    return [i for g in card["groups"] for i in g["items"] if kind is None or i["kind"] == kind]


def test_ny_cemetery_rates_and_next_report():
    (c,) = cards([{"state": "NY", "role": "cemetery", "as_of": "2026-12-15", "fye": "12-31"}])
    assert [i["big"] for i in items(c, "rate")] == ["10%", "15%", "$35"]
    (rep,) = items(c, "report")
    assert (rep["due"], rep["days"]) == ("2027-03-15", 90)


def test_report_rolls_to_next_year_once_past():
    (c,) = cards([{"state": "NY", "role": "cemetery", "as_of": "2027-03-16", "fye": "12-31"}])
    assert items(c, "report")[0]["due"] == "2028-03-15"


def test_fiscal_year_end_shifts_days_after_fye_reports():
    (c,) = cards([{"state": "NC", "role": "cemetery", "as_of": "2026-12-15", "fye": "06-30"}])
    dues = [i["due"] for i in items(c, "report") if i["due"]]
    assert "2027-08-29" in dues  # 60 days after the 2027-06-30 year end; the 2026 one has passed


def test_ny_funeral_deposit_example_uses_business_days():
    (c,) = cards([{"state": "NY", "role": "funeral", "as_of": "2026-12-15", "fye": "12-31"}])
    (dl,) = items(c, "deadline")
    assert dl["example"] == "Money received 2026-12-15: deposit by 2026-12-29"
    assert all(g["field"].startswith("preneed.") for g in c["gaps"])


def test_state_without_rule_says_so():
    (c,) = cards([{"state": "AK", "role": "cemetery", "as_of": "2026-12-15", "fye": "12-31"}])
    assert items(c)[0]["kind"] == "none"


def test_every_state_and_role_renders():
    out = cards([{"state": s, "role": r, "as_of": "2026-12-15", "fye": "12-31"} for s in all_states() for r in ROLES])
    assert len(out) == 51 * 3
    for c in out:
        assert c["groups"], (c["state"], c["role"])
        for i in items(c):
            assert i["label"], (c["state"], c["role"], i)
            if i.get("due"):
                assert i["days"] >= 0


def test_odd_and_even_year_reports():
    (c,) = cards([{"state": "PA", "role": "cpa", "as_of": "2026-12-15", "fye": "12-31"}])
    by = {i["label"]: i["due"] for i in items(c, "report")}
    odd = next(v for k, v in by.items() if k.startswith("Biennial"))
    even = next(v for k, v in by.items() if k.startswith("Interim"))
    assert (odd, even) == ("2027-01-31", "2028-01-31")


def test_timeline_dates_reports_and_monthly_deposits():
    (t,) = cards([{"fn": "timeline", "state": "PA", "role": "cpa", "as_of": "2026-12-15", "fye": "12-31"}])
    dates = [e["date"] for e in t["events"]]
    assert dates == sorted(dates) and all("2026-12-15" <= d <= "2027-12-15" for d in dates)
    assert "2027-01-31" in dates  # biennial account, odd year
    assert "2028-01-31" not in dates  # interim report is outside the 12 months
    assert any(e["kind"] == "deposit" and "paid in full in November 2026" in e["label"] for e in t["events"])


def test_timeline_lists_per_sale_deadlines_separately():
    (t,) = cards([{"fn": "timeline", "state": "TX", "role": "funeral", "as_of": "2026-12-15", "fye": "12-31"}])
    assert [e["kind"] for e in t["events"]] == ["report"]
    assert t["every_sale"][0]["example"].startswith("Money received 2026-12-15: deposit by")


def test_timeline_every_state_and_role():
    out = cards([{"fn": "timeline", "state": s, "role": r, "as_of": "2026-12-15", "fye": "12-31"}
                 for s in all_states() for r in ROLES])
    assert len(out) == 153
    assert all(e["days"] >= 0 for t in out for e in t["events"])
