"""Rule version identity, fingerprints and history.

Every rule version (a deposit rule, trust rule, deposit deadline, report or penalty) has a key
``STATE/section/kind/id@effective_from``. Its *logic fingerprint* hashes only the fields that change
an answer (percentages, amounts, deadlines). ``data/rules.lock.json`` pins every fingerprint, so
editing a published version in place fails the tests: a change in the law gets a new version
with its own effective_from; a fix to our own transcription error is an explicit, logged correction.
"""
from __future__ import annotations

import hashlib
import json
from typing import Iterator

LOGIC_FIELDS = {
    "deposits": ("item", "variant", "fund", "percent", "basis", "min_amount", "per_sqft", "flat_amount", "cap",
                 "deposit_deadline", "effective_from", "effective_to", "prior_version"),
    "trust_rules": ("line", "variant", "percent", "wholesale_multiple", "retention", "deposit_deadline",
                    "effective_from", "effective_to", "prior_version"),
    "deposit_deadline": ("kind", "days", "months", "effective_from", "effective_to", "prior_version"),
    "reports": ("name", "due", "effective_from", "effective_to", "prior_version"),
    "penalties": ("per_day", "report_id", "effective_from", "effective_to", "prior_version"),
}
# Section-level fields that change answers (a program switched off, or a fund renamed in every trace).
META_FIELDS = ("status", "program_name")
SECTIONS = ("perpetual_care", "preneed")


def iter_versions(state: dict) -> Iterator[tuple[str, dict, str]]:
    """Yield (key, rule, kind) for every versioned rule in a state record."""
    for sec in SECTIONS:
        body = state.get(sec) or {}
        yield f"{state['state']}/{sec}/meta/section@base", body, "meta"
        for kind in LOGIC_FIELDS:
            val = body.get(kind)
            if val is None:
                continue
            items = val if isinstance(val, list) else [val]
            for r in items:
                ver = r.get("effective_from") or "base"
                yield f"{state['state']}/{sec}/{kind}/{r.get('id', '?')}@{ver}", r, kind


def fingerprint(rule: dict, kind: str) -> str:
    fields = META_FIELDS if kind == "meta" else LOGIC_FIELDS[kind]
    # prior_version only joins the hash when set, so adding it didn't change existing fingerprints.
    logic = {k: rule.get(k) for k in fields if not (k == "prior_version" and rule.get(k) is None)}
    blob = json.dumps(logic, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def fingerprints(states: dict[str, dict]) -> dict[str, str]:
    out: dict[str, str] = {}
    for st in states.values():
        for key, rule, kind in iter_versions(st):
            if key in out:
                raise ValueError(f"duplicate rule version key {key}")
            out[key] = fingerprint(rule, kind)
    return dict(sorted(out.items()))


def timeline(state: dict) -> list[dict]:
    """Every rule version in a state, sorted by effective date, for the site's history view."""
    rows = []
    for key, r, kind in iter_versions(state):
        if kind == "meta":
            continue
        rows.append({
            "key": key, "kind": kind, "id": r.get("id"),
            "effective_from": r.get("effective_from"), "effective_to": r.get("effective_to"),
            "retrieved": r.get("retrieved"), "change_note": r.get("change_note"),
            "text": r.get("description") or r.get("text") or r.get("name"),
            "verified": bool(r.get("verified")), "source": r.get("source"),
        })
    return sorted(rows, key=lambda x: (x["effective_from"] if x["effective_from"] not in (None, "unknown") else "0000", x["key"]))
