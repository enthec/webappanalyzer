"""Export the catalog as one JSON object with a uniform DOM rule type."""

import json
from pathlib import Path
import sys


def export_catalog(directory):
    catalog = {}
    for path in sorted(directory.glob("*.json")):
        for name, technology in json.loads(path.read_text(encoding="utf-8")).items():
            dom = technology.get("dom")
            if isinstance(dom, str):
                dom = [dom]
            if isinstance(dom, list):
                technology["dom"] = {selector: {"exists": ""} for selector in dom}
            catalog[name] = technology
    return catalog


if __name__ == "__main__":
    directory = Path(__file__).resolve().parents[1] / "src" / "technologies"
    json.dump(export_catalog(directory), sys.stdout, indent=2)
    print()
