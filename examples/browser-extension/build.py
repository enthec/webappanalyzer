"""Build an unpacked extension from the checkout's metadata fingerprints."""

import json
from pathlib import Path
import shutil
import sys


def build(destination):
    source = Path(__file__).resolve().parent
    shards = source.parents[1] / "src" / "technologies"
    rules = {}
    for shard in sorted(shards.glob("*.json")):
        for name, technology in json.loads(shard.read_text(encoding="utf-8")).items():
            for key, pattern in technology.get("meta", {}).items():
                rules.setdefault(key.lower(), []).append([name, pattern])
    destination.mkdir(parents=True, exist_ok=False)
    for filename in ("manifest.json", "popup.html", "popup.js", "match.js"):
        shutil.copyfile(source / filename, destination / filename)
    (destination / "rules.json").write_text(json.dumps(rules), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python build.py NEW_OUTPUT_DIRECTORY")
    build(Path(sys.argv[1]))
