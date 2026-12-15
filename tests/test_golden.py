"""Every pinned answer must come out the same from the Python engine AND the JS engine (site/engine.js).

A rule edited in place changes a past answer and fails here and in the lock test. A change in the law
is a new rule version (new effective_from), which leaves answers before that date alone.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from open_perpetual_care.data import all_states
from open_perpetual_care.golden import evaluate

ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT / "tests" / "golden"
STATES = all_states()
FILES = sorted(GOLD.glob("[A-Z][A-Z].json"))


def _cases():
    for f in FILES:
        for i, item in enumerate(json.loads(f.read_text())):
            yield pytest.param(f.stem, item, id=f"{f.stem}-{i}-{item['case']['name']}")


def test_every_state_has_golden():
    assert {f.stem for f in FILES} == set(STATES), "run scripts/golden.py to pin new states"


@pytest.mark.parametrize("code,item", list(_cases()))
def test_python_matches_golden(code, item):
    assert evaluate(STATES[code], item["case"]) == item["expect"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_js_matches_golden():
    cases, expects = [], []
    for f in FILES:
        for item in json.loads(f.read_text()):
            cases.append({"state": f.stem, "case": item["case"]})
            expects.append((f.stem, item["case"]["name"], item["expect"]))
    proc = subprocess.run(["node", str(ROOT / "tests" / "golden_runner.js")],
                          input=json.dumps({"states": STATES, "cases": cases}, default=str),
                          capture_output=True, text=True, check=True)
    got = json.loads(proc.stdout)
    bad = [(s, n) for (s, n, exp), g in zip(expects, got) if g != exp]
    for (s, n, exp), g in zip(expects, got):
        if g != exp:
            for k in exp:
                if exp[k] != g.get(k):
                    print(s, n, k, "\n  py:", json.dumps(exp[k])[:600], "\n  js:", json.dumps(g.get(k))[:600])
                    break
            break
    assert not bad, f"JS engine disagrees with golden for {bad[:10]}"
