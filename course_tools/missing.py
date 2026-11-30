"""ESS missing-value codes.

ESS files mark non-substantive answers with codes that depend on the field width
of the variable: 6/7/8/9 for one-digit items, 66/77/88/99 for two-digit items,
and 666/777/888/999 (or longer) for wider fields. The meaning is the same:
6 not applicable, 7 refusal, 8 don't know, 9 no answer.

The variable-by-variable dictionary used in the labs (`CODES`) is built in
Lab M1L2 from the codebook of the round named in the Data Annex. This module
only provides the pattern and a recoding helper that keeps the type of missingness.
"""
from __future__ import annotations

import pandas as pd

ESS_MISSING_CODES = {
    1: {6: "not applicable", 7: "refusal", 8: "don't know", 9: "no answer"},
    2: {66: "not applicable", 77: "refusal", 88: "don't know", 99: "no answer"},
    3: {666: "not applicable", 777: "refusal", 888: "don't know", 999: "no answer"},
}


def recode_missing(s: pd.Series, codes: dict[int, str]) -> tuple[pd.Series, pd.Series]:
    """Return (values with codes set to missing, reason for missingness).

    `codes` maps each missing-value code of this variable to its meaning, for example
    ``{77: "refusal", 88: "don't know", 99: "no answer"}``.
    """
    reason = s.map(codes).astype("string")
    values = s.mask(s.isin(list(codes)))
    return values, reason
