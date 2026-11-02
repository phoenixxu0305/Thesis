"""
Phase 2 panel tests (PRD: no duplicate keys, correct date range, totals
reconcile with raw files). Run:  pytest -q
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import config as C
import io_utils as io

PROC = C.DATA_PROCESSED
WIN_START, WIN_END = io.WINDOW_START_YM, io.WINDOW_END_YM


@pytest.fixture(scope="module")
def p1():
    return pd.read_parquet(PROC / "china_product_month.parquet")


@pytest.fixture(scope="module")
def p2():
    return pd.read_parquet(PROC / "china_product_dest_month.parquet")


@pytest.fixture(scope="module")
def imp():
    return pd.read_parquet(PROC / "importer_panel.parquet")


@pytest.fixture(scope="module")
def raw_china():
    return io.load_china_exports(window_only=True)


# --- keys -----------------------------------------------------------------
def test_p1_no_duplicate_keys(p1):
    assert not p1.duplicated(["hs8", "ym"]).any()


def test_p1_is_balanced(p1):
    assert len(p1) == len(C.HS8_MAPPING) * 47
    assert p1["ym"].nunique() == 47
    assert p1["hs8"].nunique() == len(C.HS8_MAPPING)


def test_p2_no_duplicate_keys(p2):
    assert not p2.duplicated(["hs8", "iso3", "ym"]).any()


def test_imp_no_duplicate_keys(imp):
    assert not imp.duplicated(
        ["reporterISO", "hs6", "partnerISO", "ym"]).any()


# --- date range -----------------------------------------------------------
@pytest.mark.parametrize("name", ["p1", "p2", "imp"])
def test_date_range(name, request):
    df = request.getfixturevalue(name)
    assert df["ym"].min() >= WIN_START
    assert df["ym"].max() <= WIN_END


# --- totals reconcile with raw -------------------------------------------
def test_p1_value_reconciles(p1, raw_china):
    assert abs(p1["value"].sum() - raw_china["value"].sum()) < 1


def test_p2_value_reconciles(p2, raw_china):
    assert abs(p2["value"].sum() - raw_china["value"].sum()) < 1


def test_p1_quantity_reconciles(p1, raw_china):
    assert abs(p1["quantity"].sum() - raw_china["quantity"].sum()) < 1


def test_imp_world_reconciles(imp):
    raw = io.load_all_comtrade(window_only=True)
    raw_world = raw[raw["is_world"]]["primaryValue"].sum()
    assert abs(imp[imp["is_world"]]["value"].sum() - raw_world) < 1


# --- zero / log rule ------------------------------------------------------
def test_logs_nan_iff_nonpositive(p1):
    pos = p1["value"] > 0
    assert p1.loc[~pos, "log_value"].isna().all()
    assert p1.loc[pos, "log_value"].notna().all()


def test_unit_value_only_when_qty_positive(p1):
    assert p1.loc[p1["quantity"] <= 0, "unit_value"].isna().all()


def test_post_flag_matches_event(p1):
    assert (p1.loc[p1["ym"] >= io.EVENT_YM, "post"] == 1).all()
    assert (p1.loc[p1["ym"] < io.EVENT_YM, "post"] == 0).all()


def test_event_time_k_zero_at_event(p1):
    assert (p1.loc[p1["ym"] == io.EVENT_YM, "k"] == 0).all()
    assert (p1.loc[p1["ym"] == 202307, "k"] == -1).all()


# --- data-integrity guard: Aug 2023 zeros are a real stop, not a gap -------
def test_august2023_zeros_are_real(p1):
    """August 2023 must be a genuine controlled-export stop: all four treated
    codes exactly zero, while the month is populated for the comparison codes
    (proving the month exists and is not simply missing)."""
    aug = p1[p1["ym"] == 202308]
    treated = aug[aug["group"] == "treated"]
    comparison = aug[aug["group"].str.startswith("comparison")]
    assert (treated["value"] == 0).all(), "treated codes should be zero in Aug 2023"
    assert (comparison["value"] > 0).any(), \
        "comparison codes must have value in Aug 2023, else it is a data gap"


def test_us_treated_exports_stop_is_real():
    """China's controlled Ga/Ge exports to the US are zero across the whole
    post period, while the US still imports comparison/excluded codes from China
    in that period (so the US is present in the data, not missing)."""
    d = pd.read_parquet(PROC / "china_product_dest_month.parquet")
    us_post = d[(d["iso3"] == "USA") & (d["ym"] >= io.EVENT_YM)]
    treated = us_post[us_post["group"] == "treated"]
    non_treated = us_post[us_post["group"] != "treated"]
    assert treated["value"].sum() == 0, "US treated Ga/Ge imports should be zero post"
    assert non_treated["value"].sum() > 0, \
        "US must still import non-treated codes post, else it is a data gap"


def test_august2023_is_the_only_month_all_treated_codes_are_zero(p1):
    """Unwrought germanium is often zero, so one zero code proves little. The
    month is unusual because all four are zero together, and only then."""
    t = p1[p1["group"] == "treated"]
    all_zero = t.groupby("ym")["value"].sum().eq(0)
    assert all_zero[all_zero].index.tolist() == [202308]
