#!/usr/bin/env python3
"""Pin rule-version logic fingerprints in data/rules.lock.json.

  python3 scripts/lock.py                  check (exit 1 on any drift)
  python3 scripts/lock.py --add            add NEW version keys only; refuses to change existing ones
  python3 scripts/lock.py --correct KEY --note "why"
                                            re-pin one existing version after fixing OUR transcription
                                            error (not a change in the law). Logged to CHANGELOG.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from open_perpetual_care.data import all_states  # noqa: E402
from open_perpetual_care.versions import fingerprints  # noqa: E402

LOCK = ROOT / "data" / "rules.lock.json"


def diff(old: dict, new: dict) -> tuple[list, list, list]:
    added = [k for k in new if k not in old]
    removed = [k for k in old if k not in new]
    changed = [k for k in new if k in old and old[k] != new[k]]
    return added, removed, changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--add", action="store_true")
    ap.add_argument("--correct")
    ap.add_argument("--note")
    ap.add_argument("--baseline", action="store_true", help="allow undated new rules (pre-publication only)")
    ap.add_argument("--rebaseline", action="store_true",
                    help="re-pin everything after a fingerprint FORMAT change; needs --note, logged to CHANGELOG")
    a = ap.parse_args()
    old = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    new = fingerprints(all_states())
    added, removed, changed = diff(old, new)
    if a.rebaseline:
        if not a.note:
            print("--rebaseline needs --note"); return 2
        LOCK.write_text(json.dumps(new, indent=1) + "\n")
        log = ROOT / "CHANGELOG.md"
        log.write_text(log.read_text().replace("## Corrections\n",
                       f"## Corrections\n- {date.today().isoformat()} LOCK REBASELINE ({len(new)} versions): {a.note}\n", 1))
        print(f"rebaselined {len(new)} versions"); return 0
    if a.correct:
        if not a.note:
            print("--correct needs --note"); return 2
        if a.correct not in changed and a.correct not in removed:
            print(f"{a.correct} has not changed"); return 2
        if a.correct in new:
            old[a.correct] = new[a.correct]
        else:
            old.pop(a.correct)
        LOCK.write_text(json.dumps(dict(sorted(old.items())), indent=1) + "\n")
        log = ROOT / "CHANGELOG.md"
        entry = f"- {date.today().isoformat()} CORRECTION {a.correct}: {a.note}\n"
        text = log.read_text()
        log.write_text(text.replace("## Corrections\n", "## Corrections\n" + entry, 1))
        print("corrected", a.correct); return 0
    if a.add:
        locked_states = {k.split("/")[0] for k in old}
        undated = [k for k in added if k.split("/")[0] in locked_states and k.endswith("@base")
                   and "/meta/" not in k]
        if undated and not a.baseline:
            print("Refusing: new rule(s) in an already published state with no effective_from. An undated rule\n"
                  "applies to every past date and silently changes old answers. Give it an effective_from,\n"
                  "or pass --baseline if it is a pre-publication fix:")
            for k in undated:
                print("  ", k)
            return 1
        if changed or removed:
            print("Refusing: existing versions changed or removed. Add a new version (new effective_from)\n"
                  "or use --correct KEY --note for a transcription fix:")
            for k in changed + removed:
                print("  ", k)
            return 1
        for k in added:
            old[k] = new[k]
        LOCK.write_text(json.dumps(dict(sorted(old.items())), indent=1) + "\n")
        print(f"added {len(added)} version(s)"); return 0
    bad = False
    for label, keys in (("changed in place", changed), ("removed", removed), ("not yet locked", added)):
        if keys:
            bad = True
            print(f"{len(keys)} rule version(s) {label}:")
            for k in keys[:30]:
                print("  ", k)
    print("lock ok" if not bad else "lock FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
