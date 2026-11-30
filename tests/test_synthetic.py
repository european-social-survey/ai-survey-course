"""The synthetic file keeps the ESS structure that the notebooks rely on."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["idno", "cntry", "essround", "dweight", "pspwght", "pweight", "anweight", "stratum", "psu",
            "gndr", "agea", "eduyrs", "eisced", "polintr", "vote", "imsmetn",
            "trstprl", "trstlgl", "trstplt", "stfdem", "ppltrust", "imbgeco"]


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(ROOT / "data" / "synthetic" / "ess_synthetic.csv")


def test_columns(df):
    assert set(REQUIRED) <= set(df.columns)


def test_missing_codes_present(df):
    assert df["trstprl"].isin([77, 88, 99]).any()
    assert df["polintr"].isin([7, 8, 9]).any()


def test_pweight_constant_within_country_round(df):
    assert (df.groupby(["cntry", "essround"])["pweight"].nunique() == 1).all()


def test_anweight_is_product(df):
    assert ((df["anweight"] - df["pspwght"] * df["pweight"]).abs() < 1e-5).all()


def test_several_psus_per_stratum(df):
    assert (df.groupby(["cntry", "essround", "stratum"])["psu"].nunique() >= 2).all()
