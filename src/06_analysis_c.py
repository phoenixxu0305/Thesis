"""
06_analysis_c.py  (Phase 6, descriptive)

Optical fibre check. Repeats the share, volume and unit-value description for
optical fibre (HS 900110) and fibre cable (HS 854470), by importer, around the
August 2023 controls. The link to the metals result runs through germanium,
which goes into optical fibre.

This is descriptive and deliberately cautious. There is no comparison group and
fibre prices are not observed directly, so a flat chart would not prove there was
no effect, and a moving chart would not prove the controls caused it. Language
here avoids causal claims.

The proposal's pass-through sketch, d ln P_fibre ~= theta_Ge * d ln P_Ge, needs
theta_Ge, germanium's share of fibre cost. That figure is left as a labelled
placeholder until Prof. Ma supplies a source. No number is invented.

Weights for fibre are often estimated, so unit values (value / weight) are shown
with and without estimated-weight rows, and trade value is the primary measure.

Run:  python src/06_analysis_c.py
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

PRODUCTS = {"900110": "Optical fibres and bundles",
            "854470": "Insulated conductors / optical fibre cable"}
REPORTERS = C.REPORTERS
PRE = (io.WINDOW_START_YM, io.ym_int(*C.PRE_END.split("-")))
POST = (io.EVENT_YM, io.WINDOW_END_YM)
PLACEHOLDER_THETA = None  # germanium share of fibre cost: TODO, awaiting source


def _date(ym):
    return pd.to_datetime(ym.astype(str), format="%Y%m")


def shares_and_volumes(p: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (rep, hs6, ym), g in p.groupby(["reporterISO", "hs6", "ym"]):
        wv = g.loc[g["is_world"], "value"].sum()
        cv = g.loc[g["is_china"], "value"].sum()
        ww = g.loc[g["is_world"], "weight"].sum()
        cw = g.loc[g["is_china"], "weight"].sum()
        rows.append(dict(reporterISO=rep, hs6=hs6, ym=ym,
                         world_value=wv, china_value=cv,
                         share_value=cv / wv if wv > 0 else np.nan,
                         world_uv=wv / ww if ww > 0 else np.nan,
                         china_uv=cv / cw if cw > 0 else np.nan))
    ts = pd.DataFrame(rows).sort_values(["hs6", "reporterISO", "ym"])
    ts["share_value_ma3"] = (ts.groupby(["hs6", "reporterISO"])["share_value"]
                             .transform(lambda s: s.rolling(3, min_periods=1).mean()))
    return ts


def prepost(p: pd.DataFrame) -> pd.DataFrame:
    """Pre/post China value share, world import value, and world unit value
    (with and without estimated weights)."""
    rows = []
    for (rep, hs6), g in p.groupby(["reporterISO", "hs6"]):
        for label, (lo, hi) in {"pre": PRE, "post": POST}.items():
            w = g[(g["ym"] >= lo) & (g["ym"] <= hi)]
            wv = w.loc[w["is_world"], "value"].sum()
            cv = w.loc[w["is_china"], "value"].sum()
            ww = w.loc[w["is_world"], "weight"].sum()
            # world unit value excluding estimated-weight world rows
            wne = w[w["is_world"] & (~w["isNetWgtEstimated"])]
            uv_ne = (wne["value"].sum() / wne["weight"].sum()
                     if wne["weight"].sum() > 0 else np.nan)
            rows.append(dict(
                reporterISO=rep, hs6=hs6, period=label,
                share_value=cv / wv if wv > 0 else np.nan,
                world_value_usd_m=wv / 1e6,
                world_uv=wv / ww if ww > 0 else np.nan,
                world_uv_excl_est=uv_ne))
    long = pd.DataFrame(rows)
    wide = long.pivot(index=["reporterISO", "hs6"], columns="period")
    wide.columns = [f"{a}_{b}" for a, b in wide.columns]
    wide = wide.reset_index()
    wide["d_share_pp"] = 100 * (wide["share_value_post"] - wide["share_value_pre"])
    return wide.sort_values(["hs6", "reporterISO"])


def share_figures(ts: pd.DataFrame) -> list[Path]:
    event = pd.Timestamp(C.EFFECTIVE_DATE)
    rush = pd.Timestamp(C.RUSH_MONTH + "-01")
    paths = []
    for hs6, label in PRODUCTS.items():
        d = ts[ts["hs6"] == hs6].copy()
        d["date"] = _date(d["ym"])
        fig, ax = plt.subplots(figsize=(11, 5))
        for rep in REPORTERS:
            g = d[d["reporterISO"] == rep]
            ax.plot(g["date"], 100 * g["share_value"], lw=.8, alpha=.3)
            ax.plot(g["date"], 100 * g["share_value_ma3"], lw=1.8, label=rep)
        ax.axvline(event, color="k", ls="--", lw=1)
        ax.axvline(rush, color="grey", ls=":", lw=1)
        # HS classification label change sits at 2021/2022 (H5 -> H6), scope
        # continuous for these headings; mark it for transparency.
        ax.axvline(pd.Timestamp("2022-01-01"), color="C3", ls="-", lw=.6, alpha=.5)
        ax.set_title(f"China's share of imports: {hs6} {label}\n"
                     "thin = monthly, thick = 3-month average (dashed = Aug 2023; "
                     "dotted = July 2023; red = H5->H6 label change)")
        ax.set_ylabel("China share of import value (%)")
        ax.set_xlabel("month")
        ax.set_ylim(0, 100)
        ax.legend(title="importer", ncol=4, fontsize=9)
        fig.tight_layout()
        pth = C.OUT_FIGURES / f"06_share_{hs6}.png"
        fig.savefig(pth, dpi=150)
        plt.close(fig)
        paths.append(pth)
    return paths


def _fmt_md(pp: pd.DataFrame) -> str:
    show = pp.copy()
    for c in ["share_value_pre", "share_value_post"]:
        show[c] = (100 * show[c]).round(1)
    for c in ["world_value_usd_m_pre", "world_value_usd_m_post",
              "world_uv_pre", "world_uv_post"]:
        show[c] = show[c].round(1)
    cols = ["hs6", "reporterISO", "share_value_pre", "share_value_post",
            "d_share_pp", "world_value_usd_m_pre", "world_value_usd_m_post",
            "world_uv_pre", "world_uv_post"]
    return ("### Analysis C: optical fibre, China share / volume / unit value, "
            "pre vs post\n\n"
            "Descriptive. No comparison group, and fibre prices are not observed, "
            "so these numbers describe what happened, not what the controls "
            "caused. `world_uv` is world import value per kg; weights are often "
            "estimated for fibre, so read unit values with care (an "
            "estimated-weight-excluded version is in the CSV).\n\n"
            + show[cols].to_markdown(index=False) + "\n\n"
            "**Germanium share of fibre cost (theta):** PLACEHOLDER. No verified "
            "figure yet; awaiting a source from Prof. Ma. The pass-through "
            "sketch is not evaluated until then.\n")


def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)
    C.OUT_FIGURES.mkdir(parents=True, exist_ok=True)
    p = pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")
    p = p[p["hs6"].isin(PRODUCTS)].copy()

    ts = shares_and_volumes(p)
    ts.to_csv(C.OUT_TABLES / "analysis_c_fibre_timeseries.csv", index=False)

    pp = prepost(p)
    pp.to_csv(C.OUT_TABLES / "analysis_c_fibre_prepost.csv", index=False)
    (C.OUT_TABLES / "analysis_c_fibre_prepost.md").write_text(_fmt_md(pp))

    figs = share_figures(ts)

    show = pp.copy()
    show["pre%"] = (100 * show["share_value_pre"]).round(1)
    show["post%"] = (100 * show["share_value_post"]).round(1)
    show["chg_pp"] = show["d_share_pp"].round(1)
    print("China fibre import share (value), pre vs post:")
    print(show[["hs6", "reporterISO", "pre%", "post%", "chg_pp"]].to_string(index=False))
    print(f"\nWrote 2 tables and {len(figs)} figures. "
          "Germanium-fibre-cost figure left as a labelled placeholder.")


if __name__ == "__main__":
    main()
