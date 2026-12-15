#!/usr/bin/env python3
"""Write pinned golden answers to tests/golden/<STATE>.json.

  python3 scripts/golden.py            write files only for states that have none yet
  python3 scripts/golden.py --rebase NY --note "why"
                                       re-pin a state after a NEW rule version legitimately changes an
                                       answer (e.g. a case dated after the new effective_from). Logged
                                       to CHANGELOG.md. Never use it to paper over an in-place edit.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import yaml  # noqa: E402

from open_perpetual_care.data import all_states  # noqa: E402
from open_perpetual_care.golden import STANDARD, evaluate  # noqa: E402

GOLD = ROOT / "tests" / "golden"


def cases_for(code: str) -> list[dict]:
    extra = yaml.safe_load((GOLD / "cases.yaml").read_text()) if (GOLD / "cases.yaml").exists() else {}
    return [STANDARD] + list((extra or {}).get(code, []))


def write(code: str, st: dict) -> None:
    payload = [{"case": c, "expect": evaluate(st, c)} for c in cases_for(code)]
    (GOLD / f"{code}.json").write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebase")
    ap.add_argument("--note")
    a = ap.parse_args()
    states = all_states()
    if a.rebase:
        if not a.note:
            print("--rebase needs --note"); return 2
        code = a.rebase.upper()
        write(code, states[code])
        log = ROOT / "CHANGELOG.md"
        log.write_text(log.read_text().replace("## Golden rebases\n",
                       f"## Golden rebases\n- {date.today().isoformat()} {code}: {a.note}\n", 1))
        print("rebased", code); return 0
    n = 0
    for code, st in states.items():
        f = GOLD / f"{code}.json"
        if f.exists():
            # new hand cases for an existing state are appended, old pins untouched
            have = {json.dumps(x["case"], sort_keys=True) for x in json.loads(f.read_text())}
            old = json.loads(f.read_text())
            new = [{"case": c, "expect": evaluate(st, c)} for c in cases_for(code)
                   if json.dumps(c, sort_keys=True) not in have]
            if new:
                f.write_text(json.dumps(old + new, indent=1, sort_keys=True) + "\n"); n += 1
            continue
        write(code, st); n += 1
    print(f"wrote {n} golden file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
