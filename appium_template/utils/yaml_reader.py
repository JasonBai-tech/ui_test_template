"""Small YAML reader used for test data files."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=None)
def read_yaml(file_name: str) -> Any:
    """Load a yaml file from the ``data`` directory (cached)."""
    path = DATA_DIR / file_name
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)
