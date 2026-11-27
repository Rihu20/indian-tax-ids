"""Load bundled JSON data files (state codes, ID rules)."""

from __future__ import annotations

import json
from functools import lru_cache
from importlib import resources
from typing import Any, Dict


@lru_cache(maxsize=None)
def load_json(name: str) -> Dict[str, Any]:
    """Return the parsed contents of ``data/<name>`` shipped with the package."""
    text = resources.files("indian_tax_ids").joinpath("data").joinpath(name).read_text(encoding="utf-8")
    return json.loads(text)


def state_codes() -> Dict[str, Dict[str, str]]:
    """GST state code -> {name, type, alpha}."""
    return load_json("state_codes.json")["codes"]


def id_rules() -> Dict[str, Any]:
    """Regex patterns and lookup tables for each ID type."""
    return load_json("id_rules.json")
