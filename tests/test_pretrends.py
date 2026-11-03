"""
Analysis A pre-period test by comparison group: leads cover exactly January
2021 to May 2023, July 2023 stays outside the test, and randomization uses every
treated-label assignment. Run:  pytest -q
"""
from math import comb

import pandas as pd
import pytest

import config as C

TABLES = C.OUT_TABLES


@pytest.fixture(scope="module")
def coefs():
    return pd.read_csv(TABLES / "analysis_a_pretrend_coefs.csv")


@pytest.fixture(scope="module")
def tests():
    return pd.read_csv(TABLES / "analysis_a_pretrend_tests.csv")


def test_each_comparison_and_outcome_is_run(tests):
    assert set(tests["comparison"]) == {"magnesium", "indium", "both"}
    assert len(tests) == 3 * 5


def test_leads_are_january_2021_to_may_2023(coefs, tests):
    months = [p.year * 100 + p.month for p in pd.period_range("2021-01", "2023-05", freq="M")]
    assert len(months) == 29
    assert (tests["n_leads"] == 29).all()
    for _, g in coefs.groupby(["comparison", "outcome"]):
        leads = sorted(g.loc[g["ym"] <= 202305, "ym"])
        assert leads == months
        assert g["ym"].max() == 202307           # July shown, not tested
        assert (g.loc[g["ym"] == 202306, "beta"] == 0).all()


def test_randomization_uses_every_assignment(tests):
    for _, r in tests.iterrows():
        assert r["n_perm"] == comb(r["n_products"], len(C.TREATED_HS8))
