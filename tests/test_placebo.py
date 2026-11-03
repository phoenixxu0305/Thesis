"""
Analysis C placebo tests (pending Prof. Ma's approval): the raw files pass the
validation rules, the panel is extended without touching the existing products,
and the comparison follows the pre-specified rule. Run:  pytest -q
"""
import importlib

import numpy as np
import pandas as pd
import pytest

import config as C
import io_utils as io

analysis_c = importlib.import_module("06_analysis_c")
analysis_b = importlib.import_module("05_analysis_b")

KEYS = [k for k, v in C.COMTRADE_PRODUCTS.items() if v[2] == "placebo"]
ORIGINAL_ROWS = 17_935


@pytest.fixture(scope="module")
def raw():
    return pd.concat([io.load_comtrade(k) for k in KEYS], ignore_index=True)


@pytest.fixture(scope="module")
def imp():
    return pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")


@pytest.fixture(scope="module")
def cmp(imp):
    both = imp[imp["hs6"].isin([*analysis_c.PRODUCTS, *analysis_c.PLACEBOS])]
    return analysis_c.placebo_comparison(both.copy())


def _rows(world, china):
    """Small panel: {month: (value, weight)} for the W00 and China rows."""
    out = []
    for flag, data in (("is_world", world), ("is_china", china)):
        for ym, (v, wt) in data.items():
            out.append(dict(reporterISO="DEU", hs6="854449", ym=ym, value=v,
                            weight=wt, is_world=flag == "is_world",
                            is_china=flag == "is_china",
                            isNetWgtEstimated=False))
    return pd.DataFrame(out)


# --- raw file validation --------------------------------------------------
def test_placebo_codes_are_the_pre_specified_ones():
    assert C.PLACEBO_HS6 == ["854442", "854449"]
    assert list(analysis_c.PRODUCTS) == ["900110", "854470"]


def test_file_contents_match_assigned_code(raw):
    assert (raw["cmdCode"] == raw["hs6"]).all()


def test_48_months_for_each_reporter_and_code(raw):
    n = raw.groupby(["reporterISO", "hs6"])["ym"].nunique()
    assert len(n) == 8 and (n == 48).all()


def test_imports_only(raw):
    assert set(raw["flowCode"]) == {"M"}


def test_w00_present_once_each_month(raw):
    n = raw[raw["is_world"]].groupby(["reporterISO", "hs6", "ym"]).size()
    assert len(n) == 8 * 48 and (n == 1).all()


def test_partner_sums_match_w00(raw):
    g = raw.groupby(["reporterISO", "hs6", "ym", "is_world"])["primaryValue"].sum()
    g = g.unstack("is_world")
    assert ((g[False] - g[True]).abs() / g[True]).max() < 1e-6


def test_no_duplicates(raw):
    assert not raw.duplicated(["reporterISO", "hs6", "partnerISO", "ym"]).any()


def test_totals_only_no_hidden_breakdowns(raw):
    assert set(raw["partner2ISO"]) == {"W00"}
    assert set(raw["motCode"]) == {"0"} and set(raw["customsCode"]) == {"C00"}


def test_h5_in_2021_and_h6_after(raw):
    assert (raw.loc[raw["refYear"] == 2021, "classificationCode"] == "H5").all()
    assert (raw.loc[raw["refYear"] > 2021, "classificationCode"] == "H6").all()


def test_h5_and_h6_descriptions_identical(raw):
    d = raw.groupby("hs6")["cmdDesc"].nunique()
    assert (d == 1).all()


# --- panel ----------------------------------------------------------------
def test_panel_keeps_window_and_adds_only_placebos(imp):
    assert len(imp[~imp["hs6"].isin(C.PLACEBO_HS6)]) == ORIGINAL_ROWS
    pl = imp[imp["hs6"].isin(C.PLACEBO_HS6)]
    assert pl["ym"].max() == 202411  # December 2024 is in the file, not the window
    assert (pl.groupby(["reporterISO", "hs6"])["ym"].nunique() == 47).all()


# --- comparison -----------------------------------------------------------
def test_comparison_reports_all_importers_and_codes(cmp):
    assert len(cmp) == 16
    assert cmp["d_share_pp"].notna().all()


def test_headline_recomputes_from_panel(imp, cmp):
    d = imp[(imp["reporterISO"] == "USA") & (imp["hs6"] == "854442") & (imp["post"] == 1)]
    share = d.loc[d["is_china"], "value"].sum() / d.loc[d["is_world"], "value"].sum()
    row = cmp[(cmp["reporterISO"] == "USA") & (cmp["hs6"] == "854442")].iloc[0]
    assert row["share_value_post"] == pytest.approx(share)


def test_stands_out_needs_a_larger_change_than_both_placebos(cmp):
    for rep, g in cmp.groupby("reporterISO"):
        limit = g.loc[g["group"] == "placebo", "d_share_pp"].abs().max()
        for _, r in g[g["group"] == "fibre"].iterrows():
            assert r["stands_out"] == (abs(r["d_share_pp"]) > limit)
    assert not cmp.loc[cmp["group"] == "placebo", "stands_out"].any()


def test_weight_share_skips_months_without_w00_weight():
    world = {202101: (100.0, 10.0), 202102: (100.0, np.nan),
             202308: (100.0, 10.0)}
    china = {202101: (10.0, 2.0), 202102: (10.0, 5.0), 202308: (10.0, 1.0)}
    r = analysis_c.weight_shares(_rows(world, china)).iloc[0]
    assert r["n_months_pre"] == 1 and r["n_months_post"] == 1
    assert r["d_share_weight_pp"] == pytest.approx(-10.0)  # 20% to 10%


def test_unit_value_skips_months_without_w00_weight():
    world = {202101: (100.0, 10.0), 202102: (900.0, 0.0), 202308: (50.0, 10.0)}
    china = {202101: (10.0, 2.0), 202102: (10.0, 2.0), 202308: (10.0, 1.0)}
    r = analysis_c.prepost(_rows(world, china)).iloc[0]
    assert r["world_uv_pre"] == pytest.approx(10.0)


# --- check A: pre and post have different lengths --------------------------
def test_china_export_changes_are_per_month():
    ex, _ = analysis_b.china_exports_to_importers()
    r = ex[ex["iso3"] == "KOR"].iloc[0]
    assert r["pre_usd_m_per_month"] == pytest.approx(r["pre_total_usd_m"] / 31, abs=1e-3)
    assert r["post_usd_m_per_month"] == pytest.approx(r["post_total_usd_m"] / 16, abs=1e-3)
    assert "pct_change" not in ex.columns
    assert r["active_pct_post"] == pytest.approx(100 * r["active_months_post"] / 16, abs=.05)


def test_period_lengths_match_the_window():
    n = len(pd.period_range(C.SAMPLE_START, C.PRE_END, freq="M"))
    m = len(pd.period_range(C.POST_START, C.SAMPLE_END, freq="M"))
    assert C.PERIOD_MONTHS == {"pre": n, "post": m}


# --- weight shares --------------------------------------------------------
def test_weight_months_keeps_true_zeros_and_drops_unknowns():
    world = {202101: (100.0, 10.0), 202102: (100.0, 10.0), 202103: (100.0, np.nan)}
    china = {202101: (10.0, np.nan), 202103: (10.0, 5.0)}  # 202102: no China row
    m = io.weight_months(_rows(world, china))
    assert m["ym"].tolist() == [202102]
    assert m["china_w"].iloc[0] == 0


def test_analysis_b_weight_shares_are_possible(imp):
    bundle = imp[imp["hs6"].isin(analysis_b.PRODUCTS)]
    pp = analysis_b.prepost_table(bundle)
    ts = analysis_b.share_timeseries(bundle)
    assert pp[["share_weight_pre", "share_weight_post"]].max().max() <= 1
    assert ts["share_weight"].max() <= 1
    kor = pp[(pp["reporterISO"] == "KOR") & (pp["hs6"] == "810411")].iloc[0]
    assert kor["share_weight_pre"] == pytest.approx(0.998, abs=.001)
