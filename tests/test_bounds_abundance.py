"""
Price bounds, comparison-group table, importer unit values and the abundance
control (2026-11-04 request). Run:  pytest -q

The abundance mechanics test uses made-up shares inside the test only. They are
never written to any output and are not data.
"""
import importlib.util

import numpy as np
import pandas as pd
import pytest

import config as C
import io_utils as io

TABLES = C.OUT_TABLES


def _load(name):
    spec = importlib.util.spec_from_file_location(name, C.ROOT / "src" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def A():
    return _load("04_analysis_a")


@pytest.fixture(scope="module")
def panel(A):
    return A.analysis_panel()


# --- 1. price bounds --------------------------------------------------------
def test_bounds_use_only_jan2021_to_jul2023(A):
    b = A.price_bounds().set_index("hs8")
    ce = io.load_china_exports(window_only=False)
    pre = ce[ce["ym"].between(202101, 202307) & (ce["quantity"] > 0)]
    for hs8, g in pre.groupby("hs8"):
        if hs8 in C.EXCLUDE_HS8:
            continue
        assert b.loc[hs8, "uv_p05"] == pytest.approx(g["unit_value"].quantile(.05), abs=.01)
        assert b.loc[hs8, "uv_p95"] == pytest.approx(g["unit_value"].quantile(.95), abs=.01)
        assert b.loc[hs8, "uv_p05"] < b.loc[hs8, "uv_p95"]


def test_zero_quantity_rows_counted(A):
    b = A.price_bounds()
    # 108 in-window rows with value > 0 and quantity = 0, 4 of them germanium oxide
    assert b["n_zero_qty_rows"].sum() == 104


def test_bounded_unit_values_are_ordered(A, panel):
    bp = A.bounded_panel(panel, A.price_bounds())
    rec = bp["log_unit_value"].notna()
    assert (bp.loc[rec, "log_unit_value_low"] <= bp.loc[rec, "log_unit_value_high"] + 1e-12).all()
    assert (bp.loc[rec, "log_unit_value_high"] <= bp.loc[rec, "log_unit_value"] + 1e-12).all()
    # months with no exports stay missing in every variant
    zero = bp["value"] == 0
    assert bp.loc[zero, ["log_unit_value", "log_unit_value_low",
                         "log_unit_value_high"]].isna().all().all()
    # exactly one product-month gains a unit value: Ge unwrought, October 2024
    new = bp[~rec & bp["log_unit_value_low"].notna()]
    assert list(zip(new["hs8"], new["ym"])) == [("81129210", 202410)]


def test_price_bounds_table():
    t = pd.read_csv(TABLES / "analysis_a_price_bounds.csv")
    base = pd.read_csv(TABLES / "analysis_a_baseline.csv")
    assert len(t) == 9
    assert (t["band_low"] <= t["band_high"]).all()
    for comp, g in t.groupby("comparison"):
        rec = g.loc[g["variant"] == "as_recorded", "beta"].iloc[0]
        b = base[(base["comparison"] == comp) & (base["outcome"] == "log_unit_value")]
        assert rec == pytest.approx(b["beta"].iloc[0], abs=1e-4)
    assert (t["n_missing_no_exports"] == 33).all()


# --- 2. comparison groups ---------------------------------------------------
def test_by_comparison_matches_baseline_and_keeps_both():
    t = pd.read_csv(TABLES / "analysis_a_by_comparison.csv")
    base = pd.read_csv(TABLES / "analysis_a_baseline.csv")
    assert set(t["comparison"]) == {"both", "indium", "magnesium"}
    m = t.merge(base, on=["comparison", "outcome", "estimator"], suffixes=("", "_b"))
    assert len(m) == 15
    assert np.allclose(m["beta"], m["beta_b"], atol=1e-4)
    assert dict(t.groupby("comparison")["n_perm"].first()) == {
        "both": 35, "indium": 15, "magnesium": 5}
    both = t[t["comparison"] == "both"]
    assert (both["p_ri"].values == m[m["comparison"] == "both"]["p_ri_b"].values).all()


# --- 1b. importer unit values -----------------------------------------------
def test_importer_unit_values():
    uv = pd.read_csv(TABLES / "analysis_b_unit_values.csv", dtype={"hs6": str})
    assert set(uv["hs6"]) == {"811292", "811299", "810411"}
    assert set(uv["partner"]) == {"world", "china"}
    assert len(uv) == 3 * 4 * 2
    assert (uv["n_months_excl_est_pre"] <= uv["n_months_pre"]).all()
    assert (uv["n_months_pre"] <= 31).all() and (uv["n_months_post"] <= 16).all()
    # no estimated-weight months left means no unit value, not a zero
    none_left = uv["n_months_excl_est_pre"] == 0
    assert uv.loc[none_left, "uv_excl_est_pre"].isna().all()


# --- 3. abundance -------------------------------------------------------------
def test_metal_characteristics_never_invents():
    mc = pd.read_csv(TABLES / "metal_characteristics.csv")
    assert set(mc["metal"]) == {"germanium", "gallium", "magnesium", "indium"}
    assert mc["source"].notna().all()
    ok = mc["status"] == "ok"
    assert mc.loc[ok, ["china_production", "world_production", "page"]].notna().all().all()
    assert mc.loc[~ok, "china_share_world_production"].isna().all()
    assert mc.loc[ok, "china_share_world_production"].between(0, 1).all()
    assert mc["reserves_note"].str.startswith("Not reported").all()
    assert mc["page"].notna().all()


def test_usgs_values_as_transcribed():
    """Guards the transcription against the supplied USGS pages."""
    mc = pd.read_csv(TABLES / "metal_characteristics.csv").set_index("metal")
    expect = {"gallium": (600_000, 610_000, 2022), "magnesium": (933_300, 1_050_000, 2022),
              "indium": (670_000, 999_000, 2022), "germanium": (95_000, 140_000, 2020)}
    for metal, (china, world, year) in expect.items():
        assert mc.loc[metal, "china_production"] == china
        assert mc.loc[metal, "world_production"] == world
        assert mc.loc[metal, "year"] == year
        assert mc.loc[metal, "status"] == "ok"
    assert mc.loc["germanium", "china_share_world_production"] == pytest.approx(0.6786, abs=1e-4)
    assert "2020" in mc.loc["germanium", "note"]


def test_abundance_output_matches_status():
    mc = pd.read_csv(TABLES / "metal_characteristics.csv")
    ab = pd.read_csv(TABLES / "analysis_a_abundance.csv")
    if (mc["status"] == "TODO").any():
        assert list(ab.columns) == ["status"]
        assert ab["status"].iloc[0].startswith("not run")
    else:
        assert set(ab["abundance_control"]) == {"with", "without"}
        assert set(ab["version"]) == {"main_usgs", "sensitivity_germanium_0.60"}
        years = ab.groupby("version")["share_years"].first()
        assert "germanium 2020" in years["main_usgs"]
        assert "germanium 2022 (USITC, secondary)" in years["sensitivity_germanium_0.60"]
        # the without rows are the baseline, unchanged, in both versions
        base = pd.read_csv(TABLES / "analysis_a_baseline.csv")
        w = ab[ab["abundance_control"] == "without"].merge(
            base, on=["comparison", "outcome", "estimator"], suffixes=("", "_b"))
        assert len(w) == 30
        assert np.allclose(w["beta"], w["beta_b"], atol=1e-4)
        assert ab.loc[ab["abundance_control"] == "with", "beta_abund_post"].notna().all()


def test_abundance_variation_reported():
    v = pd.read_csv(TABLES / "analysis_a_abundance_variation.csv")
    assert len(v) == 6
    assert (v["n_distinct_values"] >= 3).all()
    assert (v["abundance_sd_across_products"] > 0).all()
    assert v["corr_raw"].between(-1, 1).all() and v["corr_after_fe"].between(-1, 1).all()


def test_abundance_mechanics_with_made_up_shares(A, panel):
    """Made-up shares, test only. 'without' must equal the baseline, and if
    Abundance only separates treated from comparison metals it is collinear
    with Treated x Post after fixed effects."""
    fake = {"germanium": .6, "gallium": .9, "magnesium": .8, "indium": .5}
    res, var = A.run_abundance(panel, fake)
    base = pd.read_csv(TABLES / "analysis_a_baseline.csv")
    w = res[res["abundance_control"] == "without"].merge(
        base, on=["comparison", "outcome", "estimator"], suffixes=("", "_b"))
    assert np.allclose(w["beta"], w["beta_b"], atol=1e-4)
    assert res.loc[res["abundance_control"] == "with", "beta_abund_post"].notna().all()
    assert (var["corr_after_fe"].abs() < 1).all()

    collinear = {"germanium": .9, "gallium": .9, "magnesium": .5, "indium": .5}
    _, var2 = A.run_abundance(panel, collinear)
    assert np.allclose(var2["corr_after_fe"].abs(), 1)


def test_abundance_refuses_missing_values(A, panel):
    res, _ = A.run_abundance(panel, {"germanium": .5, "gallium": None,
                                     "magnesium": .5, "indium": .5})
    assert res["status"].iloc[0] == ("not run: USGS share is TODO for gallium "
                                     "in metal_characteristics.csv")
