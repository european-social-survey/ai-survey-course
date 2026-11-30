#!/usr/bin/env python3
"""Content checks run in CI (CLAUDE.md sections 5.2, 6.1, 7.1, 7.4, 8.5).

1. Forbidden strings in learner-facing pages (.qmd, readings) outside the annexes:
   - ESS round numbers ("Round 11", "ESS11"): the round is a parameter kept in the Data Annex;
   - names of LLM products and model families: they belong in the Model Registry only;
   - platform names left over from Coursera;
   - exclamation marks in prose and marketing vocabulary.
2. Full addresses of the course repository or website in pages and notebooks
   (they must come from the Quarto profile through shortcodes).
3. Time budget: sum of `time-minutes` per module, printed for the record.

Usage: python scripts/check_content.py [--profile ess]   (exit code 1 on any finding)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN = {
    "ESS round number (use 'the latest available round'; number lives in the Data Annex)":
        r"\b(?:ESS\s?\d{1,2}\b|[Rr]ound\s+\d{1,2}\b)",
    "LLM product or model family name (Model Registry only)":
        r"\b(?:GPT-?\d|ChatGPT|Claude|Gemini|Gemma|Llama\s?\d|Mistral|Mixtral|Qwen|Phi-\d|DeepSeek|Nemotron|Copilot)\b",
    "Coursera platform term": r"\b(?:Coursera|Peer-Reviewed Assignment|Course Builder)\b",
    "marketing vocabulary": r"\b(?:revolutionary|groundbreaking|game-changing|cutting-edge|unique opportunity|fascinating)\b",
}
EXCLAMATION = re.compile(r"[A-Za-z)\]]!(?:\s|$)")
ADDRESS = re.compile(r"(?:github\.com|github\.io|colab\.research\.google\.com/github|notebooks\.gesis\.org/binder)/[A-Za-z0-9_.-]+", re.I)
ALLOWED_ADDRESS = re.compile(r"colab\.research\.google\.com/assets|github\.com/(?:quarto-dev|astral-sh)", re.I)


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def pages():
    for p in ROOT.rglob("*.qmd"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in ("_site", ".quarto", "_extensions"):
            continue
        yield p, rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default="dev")
    a = ap.parse_args()
    findings = []
    for p, rel in pages():
        text = p.read_text(encoding="utf-8")
        prose = strip_code(text)
        in_annex = rel.parts[0] == "annexes"
        for label, rx in FORBIDDEN.items():
            if in_annex and ("round" in label or "LLM" in label):
                continue
            for m in re.finditer(rx, prose):
                findings.append(f"{rel}: {label}: '{m.group(0)}'")
        for m in EXCLAMATION.finditer(prose):
            findings.append(f"{rel}: exclamation mark: '...{prose[max(0, m.start()-30):m.end()]}'")
        for m in ADDRESS.finditer(text):
            if not ALLOWED_ADDRESS.search(m.group(0)):
                findings.append(f"{rel}: full address in content (use a shortcode): {m.group(0)}")
    if a.profile == "ess":
        dev = (ROOT / "_quarto-dev.yml").read_text(encoding="utf-8")
        owner = re.search(r'gh-owner:\s*"([^"]+)"', dev).group(1)
        for p in list((ROOT / "_site").rglob("*.html")) + list((ROOT / "notebooks").rglob("*.ipynb")):
            if owner in p.read_text(encoding="utf-8", errors="ignore"):
                findings.append(f"{p.relative_to(ROOT)}: working-account identifier '{owner}' in an ESS build")
    # time budget
    for mod in sorted((ROOT / "modules").glob("m*")):
        total = 0
        for p in mod.glob("*.qmd"):
            if p.name == "index.qmd":
                continue
            m = re.search(r"^time-minutes:\s*(\d+)", p.read_text(encoding="utf-8"), re.M)
            total += int(m.group(1)) if m else 0
        print(f"{mod.name}: {total // 60} h {total % 60} min (lessons + assignment, open path)")
    for f in findings:
        print("FAIL", f)
    print(f"{len(findings)} finding(s)")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
