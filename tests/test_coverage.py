import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import coverage  # noqa: E402


def test_counts_add_up():
    cov = coverage.build()
    assert len(cov["states"]) == 51
    assert sum(cov["totals"].values()) == cov["fields"]
    for st in cov["states"].values():
        assert sum(st["counts"].values()) == len(st["fields"])


def test_gaps_ranked_and_never_filled():
    gaps = coverage.build()["gaps"]
    assert all(g["status"] != "filled" for g in gaps)
    assert [g["score"] for g in gaps] == sorted((g["score"] for g in gaps), reverse=True)


def test_committed_report_is_current():
    """docs/COVERAGE.md and data/coverage.json must be regenerated after a data change."""
    cov = coverage.build()
    assert json.loads((ROOT / "data" / "coverage.json").read_text()) == json.loads(json.dumps(cov))
    assert (ROOT / "docs" / "COVERAGE.md").read_text() == coverage.markdown(cov)


def test_start_dates_scored_separately():
    import coverage
    cov = coverage.build()
    sd = cov["start_dates"]
    assert 0 <= sd["known"] <= sd["rules"] and sd["rules"] > 400
    assert any(g["field"] == "start_dates" for g in cov["gaps"])
    # Unknown start dates don't lower the filled count.
    assert cov["totals"]["filled"] >= 640
