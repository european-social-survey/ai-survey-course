"""Runs scripts/check_content.py as a test."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_content_rules():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_content.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
