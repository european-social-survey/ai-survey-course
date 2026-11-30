"""Every course notebook runs end to end on synthetic data (CLAUDE.md 6.4, O3).

Notebooks are executed with DATA_SOURCE="synthetic". Notebooks for Module 3
Paths A and B are skipped when tagged `requires-gpu` or `requires-account`.
No notebook exists yet (production stage D2); the test then passes with a skip.
"""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted(p for p in (ROOT / "notebooks").rglob("*.ipynb") if "specs" not in p.parts)


@pytest.mark.skipif(not NOTEBOOKS, reason="no notebooks yet (stage D2)")
@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: str(p.relative_to(ROOT)))
def test_notebook_runs(path, monkeypatch):
    nbformat = pytest.importorskip("nbformat")
    from nbclient import NotebookClient

    nb = nbformat.read(path, as_version=4)
    tags = set(nb.metadata.get("tags", []))
    if tags & {"requires-gpu", "requires-account"}:
        pytest.skip("needs GPU or an external account")
    monkeypatch.setenv("COURSE_DATA_SOURCE", "synthetic")
    NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}}).execute()


def test_config_cell_tag():
    for path in NOTEBOOKS:
        data = json.loads(path.read_text(encoding="utf-8"))
        tags = [t for c in data["cells"] for t in c.get("metadata", {}).get("tags", [])]
        assert "course-config" in tags, f"{path}: no cell tagged course-config"
