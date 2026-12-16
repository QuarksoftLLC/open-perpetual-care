import json
import subprocess
import sys
from pathlib import Path

from open_perpetual_care.calc import in_effect
from datetime import date

ROOT = Path(__file__).resolve().parent.parent


def test_lock_has_no_drift():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "lock.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_schema_and_cross_checks():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate.py")], capture_output=True, text=True)
    assert r.returncode == 0, "\n".join(l for l in r.stdout.splitlines() if not l.startswith("ok"))


def test_in_effect_bounds():
    rule = {"effective_from": "2024-01-01", "effective_to": "2025-01-01"}
    assert not in_effect(rule, date(2023, 12, 31))
    assert in_effect(rule, date(2024, 1, 1))
    assert in_effect(rule, date(2024, 12, 31))
    assert not in_effect(rule, date(2025, 1, 1))
    assert in_effect({}, date(1990, 1, 1))


def test_in_place_edit_is_caught(tmp_path, monkeypatch):
    """Negative control: change a published rule's number without a new version. Lock and golden must both fail."""
    import os
    import shutil
    import yaml
    from open_perpetual_care.golden import evaluate

    data = tmp_path / "states"
    shutil.copytree(ROOT / "data" / "states", data)
    rec = yaml.safe_load((data / "TX.yaml").read_text())
    rule = next(r for r in rec["perpetual_care"]["deposits"] if r["item"] == "ground")
    rule["percent"] = rule["percent"] + 1
    (data / "TX.yaml").write_text(yaml.safe_dump(rec, sort_keys=False))

    env = dict(os.environ, OPC_DATA_DIR=str(data))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "lock.py")], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "changed in place" in r.stdout

    gold = json.loads((ROOT / "tests" / "golden" / "TX.json").read_text())[0]
    assert evaluate(rec, gold["case"]) != gold["expect"]


def test_new_version_leaves_past_answers_alone():
    """CA's 2024 change is a new version: a 2023 sale still uses the 2023 rule."""
    from open_perpetual_care import Sale, load_state, perpetual_care
    st = load_state("CA")
    r23 = perpetual_care(st, [Sale("ground", "5000", received=date(2023, 8, 1))])
    r24 = perpetual_care(st, [Sale("ground", "5000", received=date(2024, 3, 1))])
    assert str(r23.total) == "300.00" and r23.lines[0].trace["rule"] == "ca-grave@2023-01-01"
    assert str(r24.total) == "500.00" and r24.lines[0].trace["rule"] == "ca-grave@2024-01-01"


def test_unknown_start_is_open_and_warned():
    from datetime import date
    from open_perpetual_care.calc import in_effect, perpetual_care, Sale
    from open_perpetual_care.data import all_states
    assert in_effect({"effective_from": "unknown"}, date(1990, 1, 1))
    wy = all_states()["WY"]
    res = perpetual_care(wy, [Sale(item="crypt", price=10000, received=date(2026, 12, 1))], as_of=date(2026, 12, 15))
    assert any("before we confirmed" in w for w in res.warnings)
    # After the date we read the rules in force, there's nothing to warn about.
    later = perpetual_care(wy, [Sale(item="crypt", price=10000, received=date(2027, 1, 4))], as_of=date(2027, 1, 15))
    assert not any("before we confirmed" in w for w in later.warnings)


def test_prior_version_unknown_falls_back_with_warning():
    from datetime import date
    from open_perpetual_care.calc import in_effect, perpetual_care, Sale
    from open_perpetual_care.data import all_states
    rule = {"effective_from": "2015-05-21"}
    assert not in_effect(rule, date(2014, 1, 1))
    assert in_effect({**rule, "prior_version": "unknown"}, date(2014, 1, 1))
    nj = all_states()["NJ"]
    old = perpetual_care(nj, [Sale(item="ground", price=4000, received=date(2014, 3, 1))], as_of=date(2014, 6, 1))
    assert old.total > 0
    assert any("we don't have the earlier version" in w for w in old.warnings)
    new = perpetual_care(nj, [Sale(item="ground", price=4000, received=date(2026, 3, 1))], as_of=date(2026, 6, 1))
    assert new.total == old.total
    assert not any("we don't have the earlier version" in w for w in new.warnings)
