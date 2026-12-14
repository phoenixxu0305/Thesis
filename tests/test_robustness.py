"""
Phase 7 robustness checks: the baseline row reproduces Analysis A, each check
changes only what it says, and the timing and placebo facts hold.
Run:  pytest -q
"""
import numpy as np
import pandas as pd
import pytest

import config as C

TABLES = C.OUT_TABLES


@pytest.fixture(scope="module")
def rob():
    return pd.read_csv(TABLES / "robustness_analysis_a.csv", dtype={"detail": str})


def _by(t, check):
    return t[t["check"] == check].set_index(["outcome", "estimator"])


def test_baseline_reproduces_analysis_a(rob):
    base = pd.read_csv(TABLES / "analysis_a_baseline.csv")
    base = base[base["comparison"] == "both"].set_index(["outcome", "estimator"])
    r = _by(rob, "baseline")
    assert len(r) == 5
    assert np.allclose(r["beta"], base.loc[r.index, "beta"], atol=1e-4)
    assert np.allclose(r["p_ri"], base.loc[r.index, "p_ri"], atol=1e-4)


def test_every_check_present(rob):
    counts = rob.groupby("check").size().to_dict()
    assert counts == {"baseline": 5, "log1p": 2, "excl_july2023": 5,
                      "event_july2023": 5, "drop_one": 35}


def test_excl_july_drops_one_month_only(rob):
    base, ex = _by(rob, "baseline"), _by(rob, "excl_july2023")
    lost = base["N"] - ex.loc[base.index, "N"]
    assert ((lost >= 1) & (lost <= 7)).all()     # at most one obs per product


def test_july_event_keeps_sample(rob):
    base, ev = _by(rob, "baseline"), _by(rob, "event_july2023")
    assert (base["N"] == ev.loc[base.index, "N"]).all()


def test_drop_one_permutations(rob):
    d = rob[rob["check"] == "drop_one"]
    assert d["detail"].nunique() == 7
    treated_dropped = d["detail"].str.contains("treated")
    assert (d.loc[treated_dropped, "n_perm"] == 20).all()     # C(6,3)
    assert (d.loc[treated_dropped, "n_treated"] == 3).all()
    assert (d.loc[~treated_dropped, "n_perm"] == 15).all()    # C(6,4)
    assert (d.loc[~treated_dropped, "n_treated"] == 4).all()


def test_drop_magnesium_equals_indium_only(rob):
    byc = pd.read_csv(TABLES / "analysis_a_by_comparison.csv")
    ind = byc[byc["comparison"] == "indium"].set_index(["outcome", "estimator"])
    dm = rob[rob["detail"].str.startswith("drop 81041100", na=False)]
    dm = dm.set_index(["outcome", "estimator"])
    assert np.allclose(dm["beta"], ind.loc[dm.index, "beta"], atol=1e-4)
    assert np.allclose(dm["p_ri"], ind.loc[dm.index, "p_ri"], atol=1e-4)


def test_staggered_timing():
    t = pd.read_csv(TABLES / "robustness_staggered_timing.csv", dtype={"hs8": str})
    tr = t[t["group"] == "treated"]
    assert len(tr) == 4
    assert tr["legal_start"].nunique() == 1
    assert (tr["value_aug2023"] == 0).all()
    assert (t.loc[t["group"] != "treated", "value_aug2023"] > 0).all()
    assert (tr["first_positive_month_from_aug2023"] > 202308).all()


def test_estimated_weight_table():
    w = pd.read_csv(TABLES / "robustness_estimated_weights.csv", dtype={"hs6": str})
    assert len(w) == 5 * 4
    assert (w["n_months_pre_excl_est"] <= w["n_months_pre"]).all()
    none_left = w["n_months_pre_excl_est"] == 0
    assert w.loc[none_left, "d_share_weight_excl_est_pp"].isna().all()


def test_fibre_placebo_matches_analysis_c():
    r = pd.read_csv(TABLES / "robustness_fibre_placebo.csv", dtype={"hs6": str})
    c = pd.read_csv(TABLES / "analysis_c_placebo_comparison.csv", dtype={"hs6": str})
    assert int(r["stands_out"].sum()) == int(c["stands_out"].sum()) == 4
