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
                rules = {}
                for entry in dom:
                    selector, separator, tags = entry.partition(r"\;")
                    rule = {"exists": separator + tags}
                    if selector in rules and rules[selector] != rule:
                        raise ValueError(f"{name}: conflicting existence rules for {selector!r}")
                    rules[selector] = rule
                technology["dom"] = rules
            catalog[name] = technology
    return catalog


if __name__ == "__main__":
    directory = Path(__file__).resolve().parents[1] / "src" / "technologies"
    json.dump(export_catalog(directory), sys.stdout, indent=2)
    print()
