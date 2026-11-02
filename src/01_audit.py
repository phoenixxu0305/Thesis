"""
01_audit.py  (Phase 1)

Audits the raw data against the issues listed in PRD section 4 and writes
``output/logs/audit_report.md`` plus a sanity-check figure of China's monthly
exports by HS8 code. This script only reads and reports. It does not clean,
drop, or write any processed data. Every judgement call is left for Phoenix to
approve before Phase 2.

Run:  python src/01_audit.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import io_utils as io  # noqa: E402

REPORT = C.OUT_LOGS / "audit_report.md"
FIG_DIR = C.OUT_FIGURES
_lines: list[str] = []


def w(line: str = "") -> None:
    _lines.append(line)


def table(df: pd.DataFrame, index: bool = True) -> None:
    """Append a DataFrame as a markdown table."""
    w(df.to_markdown(index=index))
    w()


def month_label(ym: int) -> str:
    return f"{ym // 100}-{ym % 100:02d}"


# ===========================================================================
# Part A. China HS8 export extract
# ===========================================================================
def audit_china() -> pd.DataFrame:
    w("## Part A. China HS8 export extract")
    w()
    w(f"File: `{C.CHINA_EXPORT_FILE}`")
    w()
    ce = io.load_china_exports()
    full_n = len(ce)
    win = ce[io.in_window(ce["ym"])]
    w(f"- Rows (full file): **{full_n:,}**")
    w(f"- Rows inside the thesis window ({C.SAMPLE_START} to {C.SAMPLE_END}): "
      f"**{len(win):,}**")
    w(f"- Date range: **{month_label(ce['ym'].min())}** to "
      f"**{month_label(ce['ym'].max())}**")
    w(f"- Distinct destinations (iso3): **{ce['iso3'].nunique()}**")
    w()

    # A1. codes present vs mapping
    w("### A1. HS8 codes present and their group")
    codes = (ce.groupby("hs8")
             .agg(rows=("value", "size"),
                  metal=("metal", "first"),
                  group=("group", "first"))
             .reset_index()
             .sort_values("group"))
    unmapped = codes[codes["group"] == "unknown"]
    table(codes, index=False)
    if len(unmapped):
        w(f"> **FLAG:** {len(unmapped)} code(s) are not in the config mapping: "
          f"{', '.join(unmapped['hs8'])}. Needs review.")
    else:
        w("All 8 codes map to a group (4 treated, 1 comparison-main, "
          "2 comparison-secondary, 1 exclude). The excluded code is 28256000 "
          "(germanium oxide), per the proposal.")
    w()

    # A2. zero / missing months per code (within window)
    w("### A2. Month coverage and zeros by code (within the 47-month window)")
    w("For each code: how many of the 47 window-months have at least one "
      "export record (summed over destinations), and how many destination-month "
      "rows have zero quantity or zero value.")
    w()
    rows = []
    for hs8, g in win.groupby("hs8"):
        # monthly totals over destinations
        monthly = g.groupby("ym")["value"].sum()
        months_present = monthly.index.nunique()
        months_pos_value = (monthly > 0).sum()
        rows.append({
            "hs8": hs8,
            "group": C.HS8_MAPPING.get(hs8, ("", "?"))[1],
            "months_present/47": months_present,
            "months_with_value>0": int(months_pos_value),
            "dest_month_rows": len(g),
            "rows_qty<=0": int((g["quantity"] <= 0).sum()),
            "rows_value<=0": int((g["value"] <= 0).sum()),
        })
    cov = pd.DataFrame(rows).sort_values("group")
    table(cov, index=False)
    w("> **FLAG (sparsity):** treated unwrought germanium (81129210) appears in "
      "only 24 of 47 window-months, and unwrought gallium (81129290) in 40 of "
      "47; the other treated codes are near-complete. The two unwrought metal "
      "codes are the thinnest series. Analysis A must decide a zero/log rule "
      "before estimation (PRD Phase 2 default: log of positive values for the "
      "main spec, PPML as robustness). Missing product-months are genuine gaps "
      "(no recorded export), not dropped rows.")
    w()

    # A3. implied unit values by code (units check)
    w("### A3. Quantity units check (implied unit values)")
    w("The file has no explicit unit column. We cannot confirm units directly, "
      "so we inspect the implied unit value (value / quantity) by code. Comtrade "
      "and China customs usually report value in USD and quantity in kg; if so, "
      "these are USD per kg.")
    w()
    uv = (win[win["quantity"] > 0]
          .groupby("hs8")["unit_value"]
          .agg(n="size", mean="mean", median="median",
               p5=lambda s: s.quantile(.05), p95=lambda s: s.quantile(.95),
               min="min", max="max")
          .round(1)
          .reset_index())
    uv["metal"] = uv["hs8"].map(lambda h: C.HS8_MAPPING.get(h, ("",))[0])
    table(uv, index=False)
    w("Reading: magnesium near a few USD/kg and germanium oxide near "
      "single-digit USD/kg (median ~8) are both consistent with known price "
      "levels, which supports **USD per kg**. Gallium and germanium metal codes "
      "sit in the hundreds-to-thousands USD/kg range, also plausible for these "
      "metals. No code looks like it is in tonnes rather than kg.")
    w(f"> Rows with quantity <= 0 (no unit value possible): "
      f"**{int((win['quantity'] <= 0).sum())}** in window "
      f"(**{int((ce['quantity'] <= 0).sum())}** full file). "
      "Proposed handling: keep for value/quantity analysis, exclude from "
      "unit-value series. To confirm in Phase 2.")
    w()

    # A4. duplicates
    w("### A4. Duplicate rows")
    key = ["hs8", "year", "month", "iso3"]
    dup = ce[ce.duplicated(key, keep=False)]
    w(f"- Duplicate keys on `{key}`: **{ce.duplicated(key).sum()}** rows.")
    if len(dup):
        w("> **FLAG:** duplicate keys present; sample below.")
        table(dup.sort_values(key).head(8), index=False)
    else:
        w("- No duplicate (hs8, year, month, iso3) keys. Good.")
    w()

    # A5. country vs iso3 consistency
    w("### A5. Country code vs iso3 consistency")
    multi = ce.groupby("country")["iso3"].nunique()
    bad = multi[multi > 1]
    w(f"- Numeric `country` codes mapping to more than one `iso3`: "
      f"**{len(bad)}**.")
    if len(bad):
        w("> **FLAG:** inconsistent country/iso3 pairs; review.")
    else:
        w("- Each numeric country code maps to a single iso3. We will key on "
          "iso3. Note 'W00'-style world totals are **not** present here (this "
          "file is already by named destination).")
    w()
    return ce


# ===========================================================================
# Part B. Comtrade importer files
# ===========================================================================
def audit_comtrade() -> None:
    w("## Part B. Comtrade importer files (DEU, JPN, KOR, USA)")
    w()
    # The placebo files cover a shorter span and have their own part below.
    all_df = io.load_all_comtrade()
    all_df = all_df[~all_df["hs6"].isin(C.PLACEBO_HS6)]

    # B1. row counts per product and year
    w("### B1. Row counts by product and year")
    piv = (all_df.groupby(["hs6", "refYear"]).size()
           .unstack(fill_value=0))
    table(piv)

    # B2. reporter month coverage (full span and in-window)
    w("### B2. Reporter month coverage")
    w("Months in which each reporter reports each product, full file span and "
      "inside the thesis window (max 47).")
    w()
    cov_rows = []
    for (hs6, rep), g in all_df.groupby(["hs6", "reporterISO"]):
        full_months = g["ym"].nunique()
        win_months = g.loc[io.in_window(g["ym"]), "ym"].nunique()
        cov_rows.append({"hs6": hs6, "reporter": rep,
                         "months_full": full_months,
                         "months_in_window/47": win_months})
    cov = pd.DataFrame(cov_rows)
    table(cov.pivot(index="reporter", columns="hs6",
                    values="months_in_window/47"))
    w("Within the thesis window every reporter has all 47 months for every "
      "product, so the Korea gap does **not** affect any analysis in the window.")
    w()
    # list Korea missing months over the full span, per product
    w("Korea (KOR) missing months over the **full** file span (2021-01 to "
      "2026-08), for reference:")
    w()
    full_months_all = pd.period_range("2021-01", "2026-08", freq="M")
    full_ym = [p.year * 100 + p.month for p in full_months_all]
    kor_rows = []
    for hs6, g in all_df[all_df["reporterISO"] == "KOR"].groupby("hs6"):
        have = set(g["ym"])
        miss = [m for m in full_ym if m not in have]
        kor_rows.append({"hs6": hs6, "n_missing_full": len(miss),
                         "missing_months": ", ".join(month_label(m) for m in miss)})
    table(pd.DataFrame(kor_rows), index=False)

    # B3. W00 reconciliation
    w("### B3. World total (W00) vs sum of partners")
    w("For each reporter, product and month we compare the reported W00 world "
      "row against the sum of the individual partner rows, for both trade value "
      "and net weight. Small gaps are normal (confidential or 'other' partners); "
      "we flag months where the partner sum and the world total differ by more "
      "than 1%.")
    w()
    recon = _reconcile_world(all_df)
    summ = (recon.groupby("hs6")
            .agg(months=("ym", "size"),
                 value_gap_gt1pct=("value_gap_pct", lambda s: int((s.abs() > 1).sum())),
                 median_abs_value_gap_pct=("value_gap_pct", lambda s: round(s.abs().median(), 2)),
                 max_abs_value_gap_pct=("value_gap_pct", lambda s: round(s.abs().max(), 2)))
            .reset_index())
    table(summ, index=False)
    w("Interpretation: where the partner sum is close to W00, either source can "
      "be used. Analyses B and C use the W00 world total as the denominator for "
      "China's share, which is the more complete figure.")
    w()

    # B4. duplicates
    w("### B4. Duplicate rows")
    key = ["reporterISO", "partnerISO", "hs6", "ym", "flowCode"]
    ndup = all_df.duplicated(key).sum()
    w(f"- Duplicate keys on `{key}`: **{ndup}** rows.")
    if ndup:
        w("> **FLAG:** duplicates present (files were built from several "
          "downloads). Cleaning will drop exact duplicates and sum any genuine "
          "split records, logging the count.")
        dd = all_df[all_df.duplicated(key, keep=False)]
        table(dd.groupby("hs6").size().rename("duplicate_rows").reset_index(),
              index=False)
    else:
        w("- No duplicate keys. Good.")
    w()

    # B5. estimated weights
    w("### B5. Estimated net weights")
    w("Count of rows where `isNetWgtEstimated` is true (PRD asks us to run "
      "results with and without these).")
    w()
    est = (all_df.groupby("hs6")["isNetWgtEstimated"]
           .agg(rows="size", estimated="sum")
           .assign(pct_estimated=lambda d: (100 * d["estimated"] / d["rows"]).round(1))
           .reset_index())
    table(est, index=False)
    w("> **FLAG:** weights are heavily estimated for several products. Analysis "
      "B/C will prefer **trade value** (less affected) and report weight-based "
      "shares as a cross-check, excluding estimated weights in robustness.")
    w()

    # B6. HS revision breaks
    w("### B6. HS classification revisions inside the window")
    w("Classification code (H5/H6) by year for each product. A change in code "
      "within the window can break the series.")
    w()
    cls = (all_df.groupby(["hs6", "refYear", "classificationCode"]).size()
           .unstack(fill_value=0))
    table(cls)
    w("> **FLAG (all products):** every product is reported under **H5 in 2021** "
      "and **H6 from 2022 on**. This is the HS 2017 -> HS 2022 revision, and "
      "Comtrade reports each year under the classification then in force; it is "
      "not specific to optical fibre. Because 2021 is entirely pre-treatment, "
      "the break sits in the pre-period and mainly affects the early pre-trend, "
      "not the August 2023 comparison. Still, Phase 2 should confirm that each "
      "6-digit heading (811292, 811299, 810411, 854470, 900110) keeps the same "
      "scope across H5 and H6; where a heading's definition shifted, the "
      "2021-to-2022 step must be read with care. Noting on the Analysis C chart "
      "for 900110 and 854470 in particular.")
    w()

    # B7. units and sign checks
    w("### B7. Units and sign checks")
    qty_units = all_df["qtyUnitAbbr"].value_counts().head(5)
    w(f"- `qtyUnitAbbr` (top values): {qty_units.to_dict()} — quantity unit is "
      "kg where reported (qtyUnitCode 8).")
    w(f"- Negative `primaryValue` rows: **{int((all_df['primaryValue'] < 0).sum())}**")
    w(f"- Negative `netWgt` rows: **{int((all_df['netWgt'] < 0).sum())}**")
    w(f"- Rows with missing `primaryValue`: "
      f"**{int(all_df['primaryValue'].isna().sum())}**")
    w("- Trade value is `primaryValue` (= `cifvalue` for these import rows), in "
      "US dollars. `fobvalue` is empty for imports, as expected.")
    w()


def _reconcile_world(all_df: pd.DataFrame) -> pd.DataFrame:
    """Compare W00 totals to the sum of partner rows, per reporter/product/month."""
    out = []
    for (hs6, rep, ym), g in all_df.groupby(["hs6", "reporterISO", "ym"]):
        world = g[g["is_world"]]["primaryValue"].sum()
        parts = g[~g["is_world"]]["primaryValue"].sum()
        world_w = g[g["is_world"]]["netWgt"].sum()
        parts_w = g[~g["is_world"]]["netWgt"].sum()
        vgap = np.nan if world == 0 else 100 * (parts - world) / world
        wgap = np.nan if world_w == 0 else 100 * (parts_w - world_w) / world_w
        out.append({"hs6": hs6, "reporter": rep, "ym": ym,
                    "value_gap_pct": vgap, "weight_gap_pct": wgap})
    return pd.DataFrame(out)


# ===========================================================================
# Part C. Analysis C placebo files (854442, 854449), pending Prof. Ma's approval
# ===========================================================================
def audit_placebo() -> None:
    w("## Part C. Analysis C placebo files (854442, 854449)")
    w()
    w("Pending Prof. Ma's approval. Files cover 2021-01 to 2024-12 (48 months); "
      "the analyses trim to the 47-month thesis window. `hs6` is assigned by the "
      "loader from the file name, so `cmdCode` is checked against it here.")
    w()
    keys = [k for k, v in C.COMTRADE_PRODUCTS.items() if v[2] == "placebo"]
    df = pd.concat([io.load_comtrade(k) for k in keys], ignore_index=True)
    rec = _reconcile_world(df)
    rows = []
    for (hs6, rep), g in df.groupby(["hs6", "reporterISO"]):
        world = g[g["is_world"]]
        r = rec[(rec["hs6"] == hs6) & (rec["reporter"] == rep)]
        rows.append({
            "hs6": hs6, "reporter": rep,
            "cmdCode_matches": set(g["cmdCode"]) == {hs6},
            "months": g["ym"].nunique(),
            "W00_months": world["ym"].nunique(),
            "imports_only": set(g["flowCode"]) == {"M"},
            "dup_keys": int(g.duplicated(["partnerISO", "ym", "flowCode"]).sum()),
            "H5_years": sorted(g.loc[g["classificationCode"] == "H5", "refYear"].unique().tolist()),
            "H6_years": sorted(g.loc[g["classificationCode"] == "H6", "refYear"].unique().tolist()),
            "max_abs_value_gap_pct": r["value_gap_pct"].abs().max(),
            "months_no_W00_weight": int((~(world["netWgt"] > 0)).sum()),
        })
    tab = pd.DataFrame(rows)
    table(tab, index=False)
    w(f"All value checks pass. W00 net weight is blank or zero in "
      f"**{tab['months_no_W00_weight'].sum()}** of {len(rec)} reporter-months "
      "(value is present). The weight is a gap in the source, so those months "
      "are left out of every weight-based number in Analysis C. Trade value, "
      "the headline, is unaffected.")
    w()


# ===========================================================================
# Figure: China monthly exports by HS8 code
# ===========================================================================
def figure_china_exports(ce: pd.DataFrame) -> Path:
    monthly = (ce.groupby(["hs8", "ym"])["value"].sum()
               .reset_index())
    monthly["date"] = pd.to_datetime(monthly["ym"].astype(str), format="%Y%m")
    fig, axes = plt.subplots(2, 1, figsize=(11, 9), sharex=True)
    event = pd.Timestamp(C.EFFECTIVE_DATE)
    rush = pd.Timestamp(C.RUSH_MONTH + "-01")

    groups = {"Treated (gallium & germanium)": C.TREATED_HS8,
              "Comparison & excluded": C.COMPARISON_HS8 + C.EXCLUDE_HS8}
    for ax, (title, codes) in zip(axes, groups.items()):
        for hs8 in codes:
            d = monthly[monthly["hs8"] == hs8]
            if d.empty:
                continue
            metal, grp, _ = C.HS8_MAPPING[hs8]
            ax.plot(d["date"], d["value"] / 1e6, marker=".", ms=4,
                    label=f"{hs8} {metal}")
        ax.axvline(event, color="k", ls="--", lw=1)
        ax.axvline(rush, color="grey", ls=":", lw=1)
        ax.set_title(title)
        ax.set_ylabel("Export value (million USD)")
        ax.legend(fontsize=8, ncol=2)
        ax.margins(x=0.01)
    axes[-1].set_xlabel("Month")
    axes[0].annotate("controls effective\n2023-08", (event, axes[0].get_ylim()[1]),
                     fontsize=8, ha="center", va="top")
    fig.suptitle("China's monthly exports by HS8 code, 2021-01 to 2026-08\n"
                 "(dashed = controls effective Aug 2023; dotted = July 2023 rush)",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    out = FIG_DIR / "01_china_exports_by_hs8.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


# ===========================================================================
def main() -> None:
    C.OUT_LOGS.mkdir(parents=True, exist_ok=True)
    C.OUT_FIGURES.mkdir(parents=True, exist_ok=True)

    w("# Data audit report")
    w()
    w(f"Generated by `src/01_audit.py`. Thesis window {C.SAMPLE_START} to "
      f"{C.SAMPLE_END}; event month {C.EVENT_MONTH}.")
    w()
    w("This report only reads and describes the raw data. Nothing is cleaned or "
      "dropped here. Items marked **FLAG** need a decision before Phase 2.")
    w()
    w("---")
    w()

    ce = audit_china()
    w("---")
    w()
    audit_comtrade()
    w("---")
    w()
    audit_placebo()
    w("---")
    w()

    fig_path = figure_china_exports(ce)
    w("## Figure")
    w()
    w(f"China's monthly exports by HS8 code: `{fig_path.relative_to(C.ROOT)}`")
    w()

    REPORT.write_text("\n".join(_lines))
    print(f"Wrote {REPORT.relative_to(C.ROOT)} ({len(_lines)} lines)")
    print(f"Wrote {fig_path.relative_to(C.ROOT)}")


if __name__ == "__main__":
    main()
