"""
Germanium share of bare fibre cost (theta): recomputes from the sourced inputs
in config, the implied cost changes equal theta x the price rise, and gaps in
sources are flagged. Run:  pytest -q
"""
import pandas as pd
import pytest

import config as C

T = C.OUT_TABLES
V = {k: d["value"] for k, d in C.THETA_INPUTS.items()}


@pytest.fixture(scope="module")
def theta():
    return pd.read_csv(T / "analysis_c_theta.csv").set_index(
        ["ge_base", "fibre_price", "case"])["theta"]


def test_inputs_as_sourced():
    assert (V["ge_use_t"], V["ge_production_t"]) == (173.0, 140.0)
    assert (V["fibre_share_low"], V["fibre_share_high"]) == (0.23, 0.33)
    assert (V["fibre_km_low_m"], V["fibre_km_high_m"]) == (480.0, 537.0)
    assert V["ge_price_usd_kg"] == 1294.0
    assert (V["fibre_price_usd_fkm"], V["fibre_price_alt_usd_fkm"]) == (3.65, 4.50)
    for d in C.THETA_INPUTS.values():
        assert d["source"] and d["where"]


def test_theta_recomputes_from_inputs(theta):
    p = V["ge_price_usd_kg"] / 1000           # US$ per gram
    for base, tonnes in [("use_173t", 173), ("production_140t_sensitivity", 140)]:
        for lab, fp in [("fibre_3.65", 3.65), ("fibre_4.50", 4.50)]:
            lo = tonnes * 0.23 / 537 * p / fp
            hi = tonnes * 0.33 / 480 * p / fp
            ce = tonnes * 0.28 / 508.5 * p / fp
            assert theta[(base, lab, "low")] == pytest.approx(lo, abs=1e-4)
            assert theta[(base, lab, "high")] == pytest.approx(hi, abs=1e-4)
            assert theta[(base, lab, "central")] == pytest.approx(ce, abs=1e-4)
            assert lo < ce < hi


def test_headline_values(theta):
    assert theta[("use_173t", "fibre_3.65", "central")] == pytest.approx(0.0338, abs=1e-4)
    assert theta[("use_173t", "fibre_3.65", "low")] == pytest.approx(0.0263, abs=1e-4)
    assert theta[("use_173t", "fibre_3.65", "high")] == pytest.approx(0.0422, abs=1e-4)


def test_passthrough_is_theta_times_rise(theta):
    pt = pd.read_csv(T / "analysis_c_theta_passthrough.csv")
    assert list(pt["ge_price_rise_pct"]) == [25, 50, 100]
    for _, r in pt.iterrows():
        for case in ["low", "central", "high"]:
            for lab in ["fibre_3.65", "fibre_4.50"]:
                want = 100 * theta[("use_173t", lab, case)] * r["ge_price_rise_pct"] / 100
                assert r[f"{case}_{lab}_pct"] == pytest.approx(want, abs=0.01)


def test_unverified_inputs_flagged():
    src = pd.read_csv(T / "analysis_c_theta_sources.csv").set_index("input")
    assert set(src.index[~src["verified"]]) == {"ge_use_t", "fibre_share_low",
                                                 "fibre_share_high"}
    md = (T / "analysis_c_theta.md").read_text()
    assert "Unverified inputs" in md and "temporary version" in md
    assert "Retrieved December 14, 2026" in src.loc["ge_use_t", "source"]
    assert "mineralinfo.fr" in src.loc["ge_use_t", "source"]
