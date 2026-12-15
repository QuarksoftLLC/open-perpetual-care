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
