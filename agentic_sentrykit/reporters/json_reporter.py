"""JSON report generator."""

import json
from pathlib import Path
from typing import Dict, Any


def write_json(result: Dict[str, Any], path: Path) -> None:
    """Write findings to JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
