"""The published site data must not name people (CONTRIBUTING rule)."""
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "site" / "data.json"


def test_site_data_names_no_people():
    text = DATA.read_text()
    for name in ("Wendy", "Dave's", "Dave''s"):
        assert name not in text, f"site/data.json still names {name!r}"
