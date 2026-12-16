#!/usr/bin/env python3
"""Build site/data.json: every state record, its rule-version timeline, and its git history.

The site (site/index.html) loads data.json and site/engine.js. Run after any data change.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from open_perpetual_care.data import all_states  # noqa: E402
from open_perpetual_care.versions import timeline  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
import coverage  # noqa: E402


# The published site names no people (CONTRIBUTING rule). Old commit subjects and diffs still
# carry who read a page in a browser, so the history shown on the site is scrubbed here.
_NAME_SCRUBS = (
    ("Dave''s browser by Wendy", "a browser on request"),
    ("Dave's browser by Wendy", "a browser on request"),
    ("Wendy's browser reads", "Browser reads"),
)


def _scrub(text: str) -> str:
    for old, new in _NAME_SCRUBS:
        text = text.replace(old, new)
    return text


def git_history(code: str) -> list[dict]:
    """Commits that touched data/states/<code>.yaml, newest first, with the lines that changed."""
    path = f"data/states/{code}.yaml"
    try:
        log = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%H%x1f%ad%x1f%s", "--date=short", "--", path],
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    out = []
    for line in log.strip().splitlines():
        sha, day, subject = line.split("\x1f")
        diff = subprocess.run(["git", "-C", str(ROOT), "show", "--format=", "--unified=0", sha, "--", path],
                              capture_output=True, text=True).stdout
        changes = [l for l in diff.splitlines()
                   if (l.startswith("+") or l.startswith("-")) and not l.startswith(("+++", "---"))]
        changes = [_scrub(l) for l in changes]
        out.append({"sha": sha[:10], "date": day, "subject": _scrub(subject),
                    "added": sum(l.startswith("+") for l in changes),
                    "removed": sum(l.startswith("-") for l in changes),
                    "diff": changes[:80]})
    return out


def _coverage_summary() -> dict:
    """The banner numbers and per-state counts. Full gap list stays in data/coverage.json."""
    cov = coverage.build()
    return {"totals": cov["totals"], "fields": cov["fields"], "percent_filled": cov["percent_filled"],
            "states_ready": cov["states_ready"], "start_dates": cov["start_dates"],
            "labels": {f"{p}.{f}": label for p, f, _w, label in coverage.FIELDS},
            "states": {c: {"counts": s["counts"], "fields": s["fields"], "rules": s["rules"], "start_known": s["start_known"]} for c, s in cov["states"].items()}}


def main() -> int:
    states = all_states()
    payload = {
        "states": states,
        "timeline": {c: timeline(s) for c, s in states.items()},
        "history": {c: git_history(c) for c in states},
        "coverage": _coverage_summary(),
    }
    (ROOT / "site" / "data.json").write_text(json.dumps(payload, separators=(",", ":"), default=str))
    print(f"site/data.json: {len(states)} states")
    return 0


if __name__ == "__main__":
    sys.exit(main())
