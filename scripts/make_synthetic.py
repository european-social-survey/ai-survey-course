#!/usr/bin/env python3
"""Generate synthetic data with the structure of an ESS integrated file.

The file reproduces variable names, value ranges, missing-value codes, and the
structure of weights and sample design (country, stratum, PSU, design and
post-stratification weights, population weight). It does NOT reproduce the
distributions or relationships of real ESS data. Results computed on it have no
substantive meaning. Uses: automated tests of notebooks, and the first steps of
Lesson 1.1 (CLAUDE.md 6.4).

Output: data/synthetic/ess_synthetic.csv, data/demo/demo_survey.csv
Usage:  python scripts/make_synthetic.py [--n-per-country 600] [--seed 2026]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
COUNTRIES = ["AT", "CZ", "DE", "ES", "FI", "HU", "PL", "PT"]  # labels only; no real data
ROUNDS = [1, 2]  # synthetic rounds, not ESS round numbers

# variable: (low, high, missing codes with their share of answers)
SCALE_0_10 = ["trstprl", "trstlgl", "trstplt", "stfdem", "ppltrust", "imbgeco"]
MISSING_2 = {77: 0.01, 88: 0.03, 99: 0.005}
MISSING_1 = {7: 0.01, 8: 0.02, 9: 0.005}


def with_missing(values: np.ndarray, codes: dict[int, float], rng) -> np.ndarray:
    out = values.astype(int).copy()
    u = rng.random(len(out))
    edge = 0.0
    for code, share in codes.items():
        out[(u >= edge) & (u < edge + share)] = code
        edge += share
    return out


def make(n_per_country: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frames = []
    idno = 1
    for r in ROUNDS:
        for c in COUNTRIES:
            n = n_per_country
            strata = rng.integers(1, 9, n)
            psu = strata * 100 + rng.integers(1, 13, n)  # several PSUs per stratum
            dweight = np.round(rng.lognormal(0, 0.25, n), 6)
            pspwght = np.round(dweight * rng.lognormal(0, 0.15, n), 6)
            pweight = np.round(rng.uniform(0.3, 3.0), 6)  # constant within country
            latent = rng.normal(0, 1, n)
            d = {
                "idno": np.arange(idno, idno + n),
                "cntry": c,
                "essround": r,
                "dweight": dweight,
                "pspwght": pspwght,
                "pweight": pweight,
                "stratum": strata,
                "psu": psu,
                "gndr": with_missing(rng.integers(1, 3, n), {9: 0.002}, rng),
                "agea": with_missing(rng.integers(15, 91, n), {999: 0.005}, rng),
                "eduyrs": with_missing(np.clip(rng.normal(13, 3.5, n), 0, 30), MISSING_2, rng),
                "eisced": with_missing(rng.integers(1, 8, n), {55: 0.005, 77: 0.005, 88: 0.005, 99: 0.002}, rng),
                "domicil": with_missing(rng.integers(1, 6, n), MISSING_1, rng),
                "polintr": with_missing(rng.integers(1, 5, n), MISSING_1, rng),
                "health": with_missing(rng.integers(1, 6, n), MISSING_1, rng),
                "vote": with_missing(rng.choice([1, 2, 3], n, p=[0.7, 0.22, 0.08]), MISSING_1, rng),
                "imsmetn": with_missing(rng.integers(1, 5, n), MISSING_1, rng),
            }
            for v in SCALE_0_10:
                base = np.clip(np.round(5 + 1.8 * latent + rng.normal(0, 1.6, n)), 0, 10)
                d[v] = with_missing(base, MISSING_2, rng)
            frames.append(pd.DataFrame(d))
            idno += n
    df = pd.concat(frames, ignore_index=True)
    df["anweight"] = np.round(df["pspwght"] * df["pweight"], 6)
    return df


def make_demo(seed: int) -> pd.DataFrame:
    """Small non-ESS demonstration file for Lab M1L1."""
    rng = np.random.default_rng(seed + 1)
    regions = ["North", "South", "East", "West"]
    n = 200
    region = rng.choice(regions, n)
    shift = pd.Series(region).map({"North": 0.6, "South": -0.4, "East": -0.2, "West": 0.3}).to_numpy()
    return pd.DataFrame({
        "respondent": np.arange(1, n + 1),
        "region": region,
        "age": rng.integers(18, 85, n),
        "trust_score": np.clip(np.round(5 + shift + rng.normal(0, 2, n), 1), 0, 10),
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-per-country", type=int, default=600)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    out = ROOT / "data" / "synthetic"
    out.mkdir(parents=True, exist_ok=True)
    df = make(a.n_per_country, a.seed)
    df.to_csv(out / "ess_synthetic.csv", index=False)
    demo = ROOT / "data" / "demo"
    demo.mkdir(parents=True, exist_ok=True)
    make_demo(a.seed).to_csv(demo / "demo_survey.csv", index=False)
    print(f"ess_synthetic.csv: {len(df)} rows, {df.shape[1]} columns; demo_survey.csv: 200 rows")


if __name__ == "__main__":
    main()
