#!/usr/bin/env python3
"""One-time and idempotent: give every rule an id and a retrieved date so it can be versioned.

Edits YAML text minimally by round-tripping; run, then review the git diff.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


def fix(path: Path) -> bool:
    rec = yaml.safe_load(path.read_text())
    st, changed = rec["state"].lower(), False
    for sec, tag in (("perpetual_care", "pc"), ("preneed", "pn")):
        body = rec[sec]
        def touch(r: dict, rid: str) -> None:
            nonlocal changed
            if not r.get("id"):
                r["id"] = rid; changed = True
            if not r.get("retrieved"):
                r["retrieved"] = rec["last_reviewed"]; changed = True
        for r in body.get("trust_rules") or []:
            touch(r, f"{st}-{tag}-{r['line'].replace('_', '-')}")
        for r in body.get("deposits") or []:
            touch(r, r.get("id") or f"{st}-{tag}-{r['item']}")
        dl = body.get("deposit_deadline")
        for r in (dl if isinstance(dl, list) else [dl] if dl else []):
            touch(r, f"{st}-{tag}-deposit-deadline")
        for r in body.get("reports") or []:
            touch(r, f"{st}-{tag}-report-{slug(r['name'])}")
        for i, r in enumerate(body.get("penalties") or [], 1):
            touch(r, f"{st}-{tag}-penalty-{i}")
    if changed:
        path.write_text(yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=110))
    return changed


if __name__ == "__main__":
    files = [ROOT / "data" / "states" / f"{a.upper()}.yaml" for a in sys.argv[1:]] or sorted((ROOT / "data" / "states").glob("*.yaml"))
    for f in files:
        print(("updated " if fix(f) else "ok      ") + f.name)
