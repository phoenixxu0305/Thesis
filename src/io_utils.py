"""
io_utils.py
Readers for the two raw data families. Centralised so every script parses the
files the same way, and so the one real parsing trap lives in exactly one place.

The parsing trap: the raw Comtrade CSVs have 47 header columns but 48 fields per
data row (a trailing comma). If read naively, pandas treats the first column as
an index and silently shifts every column left by one. We therefore read with
``index_col=False`` and ``encoding='utf-8-sig'`` (the files carry a BOM), then
drop the empty trailing column.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402


# ---------------------------------------------------------------------------
# Month helpers
# ---------------------------------------------------------------------------
def ym_int(year, month) -> int:
    """Year and month to an integer yyyymm (e.g. 2023, 8 -> 202308)."""
    return int(year) * 100 + int(month)


WINDOW_START_YM = ym_int(*C.SAMPLE_START.split("-"))   # 202101
WINDOW_END_YM = ym_int(*C.SAMPLE_END.split("-"))       # 202411
EVENT_YM = ym_int(*C.EVENT_MONTH.split("-"))           # 202308


def in_window(ym: "pd.Series | int"):
    """Boolean mask (or bool) for months inside the thesis window."""
    return (ym >= WINDOW_START_YM) & (ym <= WINDOW_END_YM)


def event_time_k(ym: pd.Series) -> pd.Series:
    """Months since the event month (August 2023 = 0)."""
    y = ym // 100
    m = ym % 100
    ey, em = EVENT_YM // 100, EVENT_YM % 100
    return (y - ey) * 12 + (m - em)


# ---------------------------------------------------------------------------
# Comtrade importer files
# ---------------------------------------------------------------------------
_COMTRADE_NUMERIC = ["netWgt", "grossWgt", "cifvalue", "primaryValue", "qty"]
_COMTRADE_BOOL = ["isNetWgtEstimated", "isQtyEstimated", "isReported",
                  "isAggregate"]


def _to_bool(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().map(
        {"true": True, "false": False})


def load_comtrade(product_key: str, window_only: bool = False) -> pd.DataFrame:
    """Load and stack all yearly files for one Comtrade product key.

    Returns a tidy frame with typed numeric and boolean columns, an integer
    ``ym`` month, and ``is_world`` / ``is_china`` partner flags. Rows are not
    filtered or deduplicated here; the audit and cleaning steps decide that.
    """
    paths = C.raw_files_for(product_key)
    frames = []
    for p in paths:
        if not p.exists():
            continue
        df = pd.read_csv(p, encoding="utf-8-sig", index_col=False, dtype=str)
        df = df.loc[:, [c for c in df.columns if not str(c).startswith("Unnamed")]]
        df["source_file"] = p.name
        frames.append(df)
    if not frames:
        raise FileNotFoundError(f"No raw files found for product '{product_key}'")
    out = pd.concat(frames, ignore_index=True)

    for col in _COMTRADE_NUMERIC:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    for col in _COMTRADE_BOOL:
        if col in out.columns:
            out[col] = _to_bool(out[col])

    out["refYear"] = out["refYear"].astype(int)
    out["refMonth"] = out["refMonth"].astype(int)
    out["ym"] = out["refYear"] * 100 + out["refMonth"]
    out["product_key"] = product_key
    out["hs6"] = C.COMTRADE_PRODUCTS[product_key][0]
    out["is_world"] = out["partnerISO"].eq(C.WORLD_PARTNER) | \
        out["partnerCode"].astype(str).eq("0")
    out["is_china"] = out["partnerISO"].eq(C.CHINA_PARTNER)

    if window_only:
        out = out[in_window(out["ym"])].copy()
    return out


def load_all_comtrade(window_only: bool = False) -> pd.DataFrame:
    """Stack every Comtrade product into one frame."""
    return pd.concat(
        [load_comtrade(k, window_only=window_only) for k in C.COMTRADE_PRODUCTS],
        ignore_index=True,
    )


def weight_months(p: pd.DataFrame) -> pd.DataFrame:
    """Reporter-product-months usable for a China weight share.

    W00 must have a weight, and China must either have a weight or have no row
    at all. No row is a true zero. A China row with a blank weight is unknown,
    so that month is left out rather than counted as zero.
    """
    idx = ["reporterISO", "hs6", "ym"]
    w = p[p["is_world"]].set_index(idx)
    c = p[p["is_china"]].set_index(idx)
    m = pd.DataFrame({"world_w": w["weight"], "est": w["isNetWgtEstimated"]})
    china_w = c["weight"].reindex(m.index)
    china_est = c["isNetWgtEstimated"].reindex(m.index)
    has_row = m.index.isin(c.index)
    keep = (m["world_w"] > 0) & (~has_row | (china_w > 0))
    m["china_w"] = china_w.where(has_row, 0.0)
    m["est"] = m["est"] | china_est.where(has_row, False).astype(bool)
    return m[keep].reset_index()


# ---------------------------------------------------------------------------
# China HS8 export extract
# ---------------------------------------------------------------------------
def load_china_exports(window_only: bool = False) -> pd.DataFrame:
    """Load China's HS8 export extract with group labels attached.

    Adds ``ym``, event time ``k``, the ``metal`` / ``group`` labels from the
    config mapping, and an implied unit value (value / quantity, NaN where
    quantity is not positive). Unit values are a convenience column for the
    audit only; the PRD forbids trusting them until units are confirmed.
    """
    path = C.DATA_RAW / C.CHINA_EXPORT_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"China export file not found: {path}\n"
            "Export it from Stata into data/raw/ (see README)."
        )
    df = pd.read_csv(path, dtype={"hs8": str, "iso3": str})
    df["ym"] = df["year"] * 100 + df["month"]
    df["k"] = event_time_k(df["ym"])
    mapping = C.HS8_MAPPING
    df["metal"] = df["hs8"].map(lambda h: mapping.get(h, ("unknown",))[0])
    df["group"] = df["hs8"].map(
        lambda h: mapping[h][1] if h in mapping else "unknown")
    df["unit_value"] = np.where(df["quantity"] > 0,
                                df["value"] / df["quantity"], np.nan)
    if window_only:
        df = df[in_window(df["ym"])].copy()
    return df
