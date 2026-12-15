#!/usr/bin/env python3
"""List rule versions added, closed or corrected between two git refs (default: previous commit and HEAD).

  python3 scripts/changes.py [OLD_REF] [NEW_REF] [--state NY] [--json]

This is the feed for rule-change alerts: each new version key is one change someone in that state should hear about.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from open_perpetual_care.data import _norm  # noqa: E402
from open_perpetual_care.versions import iter_versions  # noqa: E402


def states_at(ref: str) -> dict[str, dict]:
    files = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", ref, "data/states/"],
                           capture_output=True, text=True, check=True).stdout.split()
    out = {}
    for f in files:
        if f.endswith(".yaml"):
            txt = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{f}"], capture_output=True, text=True, check=True).stdout
            rec = _norm(yaml.safe_load(txt))
            out[rec["state"]] = rec
    return out


def versions(states: dict) -> dict[str, dict]:
    return {k: r for st in states.values() for k, r, _ in iter_versions(st)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("old", nargs="?", default="HEAD~1")
    ap.add_argument("new", nargs="?", default="HEAD")
    ap.add_argument("--state")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    old, new = versions(states_at(a.old)), versions(states_at(a.new))
    rows = []
    for k, r in new.items():
        if k not in old:
            rows.append({"change": "new_version", "key": k, "effective_from": r.get("effective_from"),
                         "text": r.get("description") or r.get("text") or r.get("name"), "note": r.get("change_note"), "source": r.get("source")})
        elif old[k].get("effective_to") != r.get("effective_to"):
            rows.append({"change": "closed", "key": k, "effective_to": r.get("effective_to"), "note": r.get("change_note")})
        elif {x: old[k].get(x) for x in r if x not in ("retrieved", "verified", "source")} != \
             {x: r.get(x) for x in r if x not in ("retrieved", "verified", "source")}:
            rows.append({"change": "edited", "key": k, "note": r.get("change_note")})
    for k in old:
        if k not in new:
            rows.append({"change": "removed", "key": k})
    if a.state:
        rows = [r for r in rows if r["key"].startswith(a.state.upper() + "/")]
    if a.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            print(f"{r['change']:<12} {r['key']}  {r.get('text') or r.get('note') or ''}")
        print(f"{len(rows)} change(s) between {a.old} and {a.new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
