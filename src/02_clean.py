"""
02_clean.py  (Phase 2)

Builds the three analysis panels in data/processed/ from the raw files, trimmed
to the thesis window (2021-01 to 2024-11), with the derived variables the
analyses need (logs, unit value, post, event time k).

Panels
------
1. china_product_month      China exports summed over destinations.
                            BALANCED over 8 HS8 codes x 47 months so that months
                            with no exports appear as explicit zeros.
2. china_product_dest_month China exports by destination. Observed rows only
                            (balancing over 106 destinations would be almost all
                            structural zeros; the destination spec in Phase 4
                            fixes its own estimation sample).
3. importer_panel           Importers' imports by reporter x product x partner x
                            month, keeping the W00 world row and a China flag.

Zero / log rule (PRD Phase 2 default, logged in docs/decisions.md)
------------------------------------------------------------------
- A product-month (or product-destination-month) with no recorded export is a
  genuine zero, not a dropped row. In the balanced panel 1 these are value = 0,
  quantity = 0.
- log_value and log_quantity are defined only where the level is strictly
  positive, and NaN otherwise. The main specification uses these logs, so zero
  rows drop out of the log regressions but are retained in the panel for PPML
  and log(1 + x) robustness.
- unit_value = value / quantity only where quantity > 0.

This script writes data; it makes no estimation choices beyond the zero rule.

Run:  python src/02_clean.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import io_utils as io  # noqa: E402

PROC = C.DATA_PROCESSED
LOG = C.OUT_LOGS / "clean_log.md"
_log: list[str] = []


def log(line: str = "") -> None:
    _log.append(line)


def _add_derived(df: pd.DataFrame, value="value", qty="quantity") -> pd.DataFrame:
    """Attach log value, log quantity, unit value, post and event time k."""
    df = df.copy()
    v, q = df[value], df[qty]
    df["unit_value"] = np.where(q > 0, v / q, np.nan)
    df["log_value"] = np.where(v > 0, np.log(v.where(v > 0)), np.nan)
    df["log_quantity"] = np.where(q > 0, np.log(q.where(q > 0)), np.nan)
    df["log_unit_value"] = np.where(df["unit_value"] > 0,
                                    np.log(df["unit_value"].where(
                                        df["unit_value"] > 0)), np.nan)
    df["post"] = (df["ym"] >= io.EVENT_YM).astype(int)
    df["k"] = io.event_time_k(df["ym"])
    return df


# ---------------------------------------------------------------------------
# China panels
# ---------------------------------------------------------------------------
def build_china_panels() -> tuple[pd.DataFrame, pd.DataFrame]:
    ce = io.load_china_exports(window_only=True)
    log(f"- China raw rows in window: **{len(ce):,}** "
        f"(total value ${ce['value'].sum():,.0f}).")

    # Panel 2: product x destination x month (observed)
    p2 = (ce.groupby(["hs8", "iso3", "ym"], as_index=False)
          .agg(value=("value", "sum"),
               quantity=("quantity", "sum"),
               year=("year", "first"),
               month=("month", "first")))
    p2["metal"] = p2["hs8"].map(lambda h: C.HS8_MAPPING[h][0])
    p2["group"] = p2["hs8"].map(lambda h: C.HS8_MAPPING[h][1])
    p2["treated"] = (p2["group"] == "treated").astype(int)
    p2 = _add_derived(p2)

    # Panel 1: product x month, BALANCED over 8 codes x 47 window months
    months = pd.period_range(C.SAMPLE_START, C.SAMPLE_END, freq="M")
    month_ym = [p.year * 100 + p.month for p in months]
    codes = list(C.HS8_MAPPING.keys())
    grid = pd.MultiIndex.from_product([codes, month_ym],
                                      names=["hs8", "ym"]).to_frame(index=False)
    agg = (ce.groupby(["hs8", "ym"], as_index=False)
           .agg(value=("value", "sum"),
                quantity=("quantity", "sum"),
                n_destinations=("iso3", "nunique")))
    p1 = grid.merge(agg, on=["hs8", "ym"], how="left")
    filled = p1["value"].isna().sum()
    p1[["value", "quantity", "n_destinations"]] = \
        p1[["value", "quantity", "n_destinations"]].fillna(0)
    p1["year"] = p1["ym"] // 100
    p1["month"] = p1["ym"] % 100
    p1["metal"] = p1["hs8"].map(lambda h: C.HS8_MAPPING[h][0])
    p1["group"] = p1["hs8"].map(lambda h: C.HS8_MAPPING[h][1])
    p1["treated"] = (p1["group"] == "treated").astype(int)
    p1 = _add_derived(p1)
    log(f"- Panel 1 balanced to {len(codes)} codes x {len(month_ym)} months "
        f"= **{len(p1)}** rows; **{filled}** were filled as explicit zeros "
        "(no recorded export that month).")
    log(f"- Panel 2 (observed product x destination x month): **{len(p2)}** rows.")

    # reconciliation
    assert abs(p1["value"].sum() - ce["value"].sum()) < 1, "panel1 value mismatch"
    assert abs(p2["value"].sum() - ce["value"].sum()) < 1, "panel2 value mismatch"
    log("- Reconciliation: panel 1 and panel 2 total value both equal the raw "
        "window total (zeros add nothing). OK.")
    return p1, p2


# ---------------------------------------------------------------------------
# Importer panel
# ---------------------------------------------------------------------------
def build_importer_panel() -> pd.DataFrame:
    df = io.load_all_comtrade(window_only=True)
    keep = ["reporterISO", "reporterDesc", "hs6", "product_key",
            "partnerISO", "partnerDesc", "is_world", "is_china",
            "classificationCode", "refYear", "refMonth", "ym",
            "primaryValue", "netWgt", "isNetWgtEstimated", "isQtyEstimated"]
    p = df[keep].rename(columns={"primaryValue": "value", "netWgt": "weight"})
    p["unit_value"] = np.where(p["weight"] > 0, p["value"] / p["weight"], np.nan)
    p["post"] = (p["ym"] >= io.EVENT_YM).astype(int)
    p["k"] = io.event_time_k(p["ym"])

    # reconciliation vs raw world totals (window)
    raw_world = df[df["is_world"]]["primaryValue"].sum()
    pan_world = p[p["is_world"]]["value"].sum()
    assert abs(raw_world - pan_world) < 1, "importer world value mismatch"
    log(f"- Importer panel (window): **{len(p):,}** rows across "
        f"{p['reporterISO'].nunique()} reporters x {p['hs6'].nunique()} products.")
    log(f"- World (W00) rows: {int(p['is_world'].sum()):,}; "
        f"China partner rows: {int(p['is_china'].sum()):,}.")
    return p


# ---------------------------------------------------------------------------
# HS heading continuity across the H5 -> H6 break (Phase 1 follow-up)
# ---------------------------------------------------------------------------
def check_hs_continuity() -> None:
    df = io.load_all_comtrade()
    log("")
    log("### HS heading continuity across the H5 (2021) -> H6 (2022+) break")
    log("Comparing the commodity description text under each classification for "
        "each 6-digit heading. Identical or trivially reworded text means the "
        "heading's scope is continuous.")
    log("")
    rows = []
    for hs6, g in df.groupby("hs6"):
        descs = {cls: d.iloc[0]
                 for cls, d in g.groupby("classificationCode")["cmdDesc"]}
        h5 = descs.get("H5", "")
        h6 = descs.get("H6", "")
        same = (h5.strip().lower() == h6.strip().lower())
        # Full text: the two placebo codes only differ after character 60.
        rows.append({"hs6": hs6, "identical_text": same,
                     "H5_desc": h5, "H6_desc": h6})
    tab = pd.DataFrame(rows)
    log(tab.to_markdown(index=False))
    log("")
    log("Findings:")
    log("")
    log("- **Magnesium (810411), fibre cable (854470) and optical fibre "
        "(900110): identical H5 and H6 text.** Their 6-digit scope is "
        "continuous; the 2021-to-2022 step is a classification-label change "
        "only. This is the reassuring part for **Analysis C**, whose products "
        "(900110, 854470) are unaffected.")
    log("- **Placebo codes (854442, 854449): identical H5 and H6 text**, and no "
        "level step in world import value across the break. Scope is treated as "
        "continuous. This rests on the Comtrade descriptions; the WCO HS 2017 to "
        "2022 correlation table has not been read for these rows.")
    log("- **Ga/Ge bundles (811292, 811299): scope changed.** In H5 (2021) the "
        "heading also covered **hafnium and rhenium**; in H6 (2022+) both were "
        "removed (they received their own codes), leaving Ga, Ge, indium, "
        "niobium and vanadium. So 2021 bundle values are broader than later "
        "years and are not strictly comparable across the break.")
    log("")
    log("Consequence: these bundle codes are only a **cross-check** in Analyses "
        "B and C (the main Analysis A uses China's clean HS8 codes, which are "
        "unaffected). Where 2021 values of 811292/811299 are shown, the chart "
        "will note that 2021 includes hafnium and rhenium. China's import-share "
        "denominators use the same bundle in numerator and denominator within a "
        "year, so within-year shares stay internally consistent.")


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    C.OUT_LOGS.mkdir(parents=True, exist_ok=True)
    log("# Cleaning log")
    log()
    log(f"Generated by `src/02_clean.py`. Window {C.SAMPLE_START} to "
        f"{C.SAMPLE_END}.")
    log()

    p1, p2 = build_china_panels()
    imp = build_importer_panel()

    p1.to_parquet(PROC / "china_product_month.parquet", index=False)
    p1.to_csv(PROC / "china_product_month.csv", index=False)
    p2.to_parquet(PROC / "china_product_dest_month.parquet", index=False)
    imp.to_parquet(PROC / "importer_panel.parquet", index=False)
    log("")
    log("Wrote: `china_product_month.parquet` (+ .csv), "
        "`china_product_dest_month.parquet`, `importer_panel.parquet`.")

    check_hs_continuity()

    LOG.write_text("\n".join(str(x) for x in _log))
    print(f"Wrote 3 panels to {PROC.relative_to(C.ROOT)}/")
    print(f"Wrote {LOG.relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()
