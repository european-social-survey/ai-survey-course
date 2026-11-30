#!/usr/bin/env python3
"""Write the course configuration cell into every notebook.

The first code cell of each notebook is tagged `course-config`. This script
replaces its source with values from the active Quarto profile
(_quarto-<profile>.yml, `course:` block), so that no notebook contains a
hard-coded repository address (CLAUDE.md 7.4).

Usage: python scripts/sync_config.py [--profile dev|ess] [--check]
  --check  report notebooks that are out of date, change nothing (exit code 1).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = "course-config"


def read_profile(name: str) -> dict:
    """Minimal reader for the `course:` block (flat key: "value" pairs)."""
    text = (ROOT / f"_quarto-{name}.yml").read_text(encoding="utf-8")
    block = re.search(r"^course:\n((?:[ \t]+.*\n?)+)", text, re.M)
    if not block:
        sys.exit(f"No 'course:' block in _quarto-{name}.yml")
    out = {}
    for line in block.group(1).splitlines():
        m = re.match(r'\s+([\w-]+):\s*"?([^"]*)"?\s*$', line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def cell_source(cfg: dict) -> list[str]:
    lines = [
        "# Course configuration: the only place where the repository address appears.\n",
        "# Written by scripts/sync_config.py from the Quarto profile; do not edit by hand.\n",
        f'COURSE_OWNER = "{cfg["gh-owner"]}"\n',
        f'COURSE_REPO = "{cfg["gh-repo"]}"\n',
        f'COURSE_RELEASE = "{cfg["release"]}"\n',
        "import os\n",
        '# "ess": your own ESS download; "synthetic": test data without substantive meaning (used by automated tests)\n',
        'DATA_SOURCE = os.environ.get("COURSE_DATA_SOURCE", "ess")\n',
    ]
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default=os.environ.get("QUARTO_PROFILE", "dev"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    src = cell_source(read_profile(a.profile))
    stale, missing = [], []
    for nb in sorted((ROOT / "notebooks").rglob("*.ipynb")):
        data = json.loads(nb.read_text(encoding="utf-8"))
        cells = [c for c in data.get("cells", []) if TAG in c.get("metadata", {}).get("tags", [])]
        if not cells:
            missing.append(nb)
            continue
        if cells[0]["source"] != src:
            stale.append(nb)
            if not a.check:
                cells[0]["source"] = src
                nb.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for nb in missing:
        print(f"MISSING config cell: {nb.relative_to(ROOT)}")
    for nb in stale:
        print(f"{'STALE' if a.check else 'UPDATED'}: {nb.relative_to(ROOT)}")
    if a.check and (stale or missing):
        sys.exit(1)


if __name__ == "__main__":
    main()
