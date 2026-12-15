"""Load state records from the dataset."""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import yaml
from datetime import date as _date


def _norm(x):
    """YAML turns unquoted 2024-01-01 into a date; the engines expect ISO strings."""
    if isinstance(x, dict):
        return {k: _norm(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_norm(v) for v in x]
    if isinstance(x, _date):
        return x.isoformat()
    return x


def data_dir() -> Path:
    """data/states in a source checkout, or the copy bundled in the package, or $OPC_DATA_DIR."""
    env = os.environ.get("OPC_DATA_DIR")
    if env:
        return Path(env)
    here = Path(__file__).resolve()
    repo = here.parents[2] / "data" / "states"
    if repo.is_dir():
        return repo
    return here.parent / "states"


@lru_cache(maxsize=None)
def load_state(code: str) -> dict:
    path = data_dir() / f"{code.upper()}.yaml"
    if not path.exists():
        raise KeyError(f"No record for state {code!r}")
    return _norm(yaml.safe_load(path.read_text()))


def list_states() -> list[str]:
    return sorted(p.stem for p in data_dir().glob("*.yaml"))


def all_states() -> dict[str, dict]:
    return {c: load_state(c) for c in list_states()}


def export_json(path: str | Path) -> int:
    recs = all_states()
    Path(path).write_text(json.dumps(recs, indent=1, sort_keys=True))
    return len(recs)
