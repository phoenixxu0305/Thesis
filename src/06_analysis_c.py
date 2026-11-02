"""
06_analysis_c.py  (Phase 6, descriptive)

Optical fibre check. Repeats the share, volume and unit-value description for
optical fibre (HS 900110) and fibre cable (HS 854470), by importer, around the
August 2023 controls. The link to the metals result runs through germanium,
which goes into optical fibre.

This is descriptive and deliberately cautious. Fibre prices are not observed
directly, so a flat chart would not prove there was no effect, and a moving chart
would not prove the controls caused it. Language here avoids causal claims.

Placebo comparison (pending Prof. Ma's approval). The pre-specified placebos are
854442 and 854449, insulated conductors up to 1000 V, which Phoenix treats as
copper cable with no germanium. Both are reported whatever they show. The rule
for "fibre looks different" was fixed before the side-by-side table was computed:
for an importer, a fibre code stands out only if the absolute change in China's
value share is larger than that of both placebos. It is a description, with no
test or inference behind it.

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
PLACEBOS = {"854442": "Insulated conductors up to 1000 V, with connectors",
            "854449": "Insulated conductors up to 1000 V, no connectors"}
REPORTERS = C.REPORTERS
PRE = (io.WINDOW_START_YM, io.ym_int(*C.PRE_END.split("-")))
POST = (io.EVENT_YM, io.WINDOW_END_YM)
MONTHS = {"pre": 31, "post": 16}
# Last 12 pre months, to show whether a pre/post change was already under way.
LAST12 = (202208, io.ym_int(*C.PRE_END.split("-")))
PLACEHOLDER_THETA = None  # germanium share of fibre cost: TODO, awaiting source

# Slots 1-4 of the dataviz palette (validated on adjacent pairs). Placebos are
# also dashed and every line is labelled, so identity is never colour alone.
SERIES_STYLE = {"900110": dict(color="#2a78d6", ls="-", lw=2.2, name="900110 optical fibre"),
                "854470": dict(color="#eb6834", ls="-", lw=2.2, name="854470 fibre cable"),
                "854442": dict(color="#1baf7a", ls="--", lw=1.8, name="854442 placebo, connectors"),
                "854449": dict(color="#eda100", ls="--", lw=1.8, name="854449 placebo, no connectors")}
REPORTER_NAMES = {"DEU": "Germany", "JPN": "Japan", "KOR": "South Korea",
                  "USA": "the United States"}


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
            # Unit values use only months with a W00 weight, or the value from
            # weightless months would inflate them (DEU 854449 has nine such).
            wt = w[w["is_world"] & (w["weight"] > 0)]
            ww = wt["weight"].sum()
            # world unit value excluding estimated-weight world rows
            wne = wt[~wt["isNetWgtEstimated"]]
            uv_ne = (wne["value"].sum() / wne["weight"].sum()
                     if wne["weight"].sum() > 0 else np.nan)
            rows.append(dict(
                reporterISO=rep, hs6=hs6, period=label,
                share_value=cv / wv if wv > 0 else np.nan,
                world_value_usd_m=wv / 1e6,
                world_uv=wt["value"].sum() / ww if ww > 0 else np.nan,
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


def weight_shares(p: pd.DataFrame) -> pd.DataFrame:
    """Secondary measure: pre/post China weight share, on months where both the
    W00 and China weights exist, and again without estimated weights."""
    w = p[p["is_world"]].set_index(["reporterISO", "hs6", "ym"])
    c = p[p["is_china"]].set_index(["reporterISO", "hs6", "ym"])
    m = pd.DataFrame({"ww": w["weight"], "cw": c["weight"],
                      "est": w["isNetWgtEstimated"] | c["isNetWgtEstimated"]})
    m = m[(m["ww"] > 0) & (m["cw"] > 0)].reset_index()
    rows = []
    for rep in sorted(p["reporterISO"].unique()):
        for hs6 in sorted(p["hs6"].unique()):
            g = m[(m["reporterISO"] == rep) & (m["hs6"] == hs6)]
            r = dict(reporterISO=rep, hs6=hs6)
            for suf, d in {"": g, "_excl_est": g[~g["est"]]}.items():
                pre = d[d["ym"].between(*PRE)]
                post = d[d["ym"].between(*POST)]
                sp = pre["cw"].sum() / pre["ww"].sum() if len(pre) else np.nan
                sq = post["cw"].sum() / post["ww"].sum() if len(post) else np.nan
                r[f"d_share_weight{suf}_pp"] = 100 * (sq - sp)
                r[f"n_months_pre{suf}"] = len(pre)
                r[f"n_months_post{suf}"] = len(post)
            rows.append(r)
    return pd.DataFrame(rows)


def placebo_comparison(p: pd.DataFrame) -> pd.DataFrame:
    """One row per importer and code: value share pre, post and change (the
    headline), the change against the last 12 pre months, monthly import value,
    the secondary weight-share change, and the stands-out rule for fibre."""
    pp = prepost(p)
    pp["world_usd_m_per_month_pre"] = pp["world_value_usd_m_pre"] / MONTHS["pre"]
    pp["world_usd_m_per_month_post"] = pp["world_value_usd_m_post"] / MONTHS["post"]
    last = p[p["ym"].between(*LAST12)]
    wv = last[last["is_world"]].groupby(["reporterISO", "hs6"])["value"].sum()
    cv = last[last["is_china"]].groupby(["reporterISO", "hs6"])["value"].sum()
    pp = pp.merge((cv / wv).rename("share_value_last12").reset_index(),
                  on=["reporterISO", "hs6"])
    pp["d_share_vs_last12_pp"] = 100 * (pp["share_value_post"] - pp["share_value_last12"])
    pre = (p[p["ym"].between(*PRE)].pipe(shares_and_volumes)
           .groupby(["reporterISO", "hs6"])["share_value"].std())
    pp = pp.merge((100 * pre).rename("pre_monthly_sd_pp").reset_index(),
                  on=["reporterISO", "hs6"])
    pp = pp.merge(weight_shares(p), on=["reporterISO", "hs6"])
    pp["group"] = np.where(pp["hs6"].isin(PLACEBOS), "placebo", "fibre")

    bench = (pp[pp["group"] == "placebo"].assign(a=lambda d: d["d_share_pp"].abs())
             .groupby("reporterISO")["a"].max())
    pp["stands_out"] = ((pp["group"] == "fibre")
                        & (pp["d_share_pp"].abs() > pp["reporterISO"].map(bench)))
    return pp.sort_values(["reporterISO", "group", "hs6"]).reset_index(drop=True)


def placebo_figures(ts: pd.DataFrame) -> list[Path]:
    """One figure per importer: fibre and placebo shares on the same axes."""
    event = pd.Timestamp(C.EFFECTIVE_DATE)
    hs_break = pd.Timestamp(C.HS_BREAK_MONTH + "-01")
    paths = []
    for rep in REPORTERS:
        d = ts[ts["reporterISO"] == rep].copy()
        d["date"] = _date(d["ym"])
        fig, ax = plt.subplots(figsize=(11, 5.6))
        ends = []
        for hs6, st in SERIES_STYLE.items():
            g = d[d["hs6"] == hs6]
            ax.plot(g["date"], 100 * g["share_value_ma3"], color=st["color"],
                    ls=st["ls"], lw=st["lw"], label=st["name"])
            ends.append([100 * g["share_value_ma3"].iloc[-1], st["name"]])
        top = 1.12 * 100 * d["share_value_ma3"].max()
        ax.set_ylim(0, top)
        # Direct labels at the line ends, pushed apart where lines finish close.
        ends.sort()
        gap = 0.05 * top
        ypos = [ends[0][0]]
        for y, _ in ends[1:]:
            ypos.append(max(y, ypos[-1] + gap))
        last_date = d["date"].max()
        for y, (_, name) in zip(ypos, ends):
            ax.annotate(name, (last_date, y), xytext=(8, 0),
                        textcoords="offset points", va="center", fontsize=9,
                        color="#0b0b0b", annotation_clip=False)
        ax.axvline(event, color="#0b0b0b", lw=1.2)
        ax.axvline(hs_break, color="#898781", lw=1.2)
        ax.annotate("Controls effective, Aug 2023", (event, top), xytext=(5, -4),
                    textcoords="offset points", ha="left", va="top", fontsize=9)
        ax.annotate("H5 to H6 label change, Jan 2022", (hs_break, top), xytext=(5, -4),
                    textcoords="offset points", ha="left", va="top", fontsize=9,
                    color="#52514e")
        ax.set_title(f"China's share of imports into {REPORTER_NAMES[rep]}: "
                     "fibre and placebo products\n"
                     "Share of import value, trailing 3-month average. "
                     "Placebo pending Prof. Ma's approval.", fontsize=12)
        ax.set_ylabel("China share of import value (%)")
        ax.set_xlabel("Month")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e5e0", lw=.8)
        ax.set_axisbelow(True)
        fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=4,
                   frameon=False, fontsize=9)
        fig.tight_layout(rect=(0, 0.05, 0.83, 1))
        pth = C.OUT_FIGURES / f"06_placebo_{rep}.png"
        fig.savefig(pth, dpi=150)
        plt.close(fig)
        paths.append(pth)
    return paths


def _fmt_placebo_md(cmp: pd.DataFrame) -> str:
    codes = list(SERIES_STYLE)
    head = cmp.pivot(index="reporterISO", columns="hs6", values="d_share_pp")[codes]
    head = head.round(1).reset_index()
    levels = cmp.assign(
        pre_post=lambda d: (100 * d["share_value_pre"]).map("{:.1f}".format) + " to "
        + (100 * d["share_value_post"]).map("{:.1f}".format)
    ).pivot(index="reporterISO", columns="hs6", values="pre_post")[codes].reset_index()
    last12 = cmp.pivot(index="reporterISO", columns="hs6",
                       values="d_share_vs_last12_pp")[codes].round(1).reset_index()
    wt = cmp.pivot(index="reporterISO", columns="hs6",
                   values="d_share_weight_pp")[codes].round(1).reset_index()
    rule = cmp.loc[cmp["group"] == "fibre",
                   ["reporterISO", "hs6", "d_share_pp", "stands_out"]].round(1)
    sd = cmp.pivot(index="reporterISO", columns="hs6",
                   values="pre_monthly_sd_pp")[codes].round(1).reset_index()
    val = cmp.assign(
        usd_m=lambda d: d["world_usd_m_per_month_pre"].map("{:.1f}".format) + " to "
        + d["world_usd_m_per_month_post"].map("{:.1f}".format)
    ).pivot(index="reporterISO", columns="hs6", values="usd_m")[codes].reset_index()
    return ("### Analysis C: fibre vs placebo, change in China's share of imports\n\n"
            "PENDING PROF. MA'S APPROVAL. Descriptive, with no inference. Pre = "
            "2021-01 to 2023-07, post = 2023-08 to 2024-11. Fibre is 900110 and "
            "854470; placebos are 854442 and 854449.\n\n"
            "**Headline: change in value share, percentage points, post minus pre**\n\n"
            + head.to_markdown(index=False) + "\n\n"
            "**Value share, percent, pre to post**\n\n"
            + levels.to_markdown(index=False) + "\n\n"
            "**Does fibre stand out?** A fibre code stands out only if its absolute "
            "change is larger than that of both placebos for that importer.\n\n"
            + rule.to_markdown(index=False) + "\n\n"
            "**Value share, post minus the last 12 pre months (2022-08 to 2023-07), "
            "percentage points.** A much smaller number than the headline means "
            "most of the change came before the event.\n\n"
            + last12.to_markdown(index=False) + "\n\n"
            "**Pre-period standard deviation of the monthly value share, percentage "
            "points.** A guide to how much a series moves anyway.\n\n"
            + sd.to_markdown(index=False) + "\n\n"
            "**World imports, million USD per month, pre to post.** Fibre markets "
            "are much smaller than the placebo markets, so their shares can swing "
            "more for that reason alone.\n\n"
            + val.to_markdown(index=False) + "\n\n"
            "**Secondary: change in weight share, percentage points.** Only months "
            "with both a W00 and a China weight. US fibre has no W00 weight in "
            "any month, so it is blank. Month counts and a version without "
            "estimated weights are in the CSV.\n\n"
            + wt.to_markdown(index=False) + "\n")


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
            "Descriptive. Fibre prices are not observed, so these numbers describe "
            "what happened, not what the controls caused. A placebo comparison, "
            "pending Prof. Ma's approval, is in `analysis_c_placebo_comparison`. "
            "World import values are period totals (pre 31 months, post 16 "
            "months), so do not compare them directly. `world_uv` is world import value per kg; weights are often "
            "estimated for fibre, so read unit values with care (an "
            "estimated-weight-excluded version is in the CSV).\n\n"
            + show[cols].to_markdown(index=False) + "\n\n"
            "**Germanium share of fibre cost (theta):** PLACEHOLDER. No verified "
            "figure yet; awaiting a source from Prof. Ma. The pass-through "
            "sketch is not evaluated until then.\n")


def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)
    C.OUT_FIGURES.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")
    p = panel[panel["hs6"].isin(PRODUCTS)].copy()

    ts = shares_and_volumes(p)
    ts.to_csv(C.OUT_TABLES / "analysis_c_fibre_timeseries.csv", index=False)

    pp = prepost(p)
    pp.to_csv(C.OUT_TABLES / "analysis_c_fibre_prepost.csv", index=False)
    (C.OUT_TABLES / "analysis_c_fibre_prepost.md").write_text(_fmt_md(pp))

    figs = share_figures(ts)

    both = panel[panel["hs6"].isin([*PRODUCTS, *PLACEBOS])].copy()
    ts_both = shares_and_volumes(both)
    ts_both.to_csv(C.OUT_TABLES / "analysis_c_placebo_timeseries.csv", index=False)
    cmp = placebo_comparison(both)
    cmp.to_csv(C.OUT_TABLES / "analysis_c_placebo_comparison.csv", index=False)
    (C.OUT_TABLES / "analysis_c_placebo_comparison.md").write_text(_fmt_placebo_md(cmp))
    figs += placebo_figures(ts_both)

    show = pp.copy()
    show["pre%"] = (100 * show["share_value_pre"]).round(1)
    show["post%"] = (100 * show["share_value_post"]).round(1)
    show["chg_pp"] = show["d_share_pp"].round(1)
    print("China fibre import share (value), pre vs post:")
    print(show[["hs6", "reporterISO", "pre%", "post%", "chg_pp"]].to_string(index=False))
    print("\n" + _fmt_placebo_md(cmp))
    print(f"\nWrote 4 tables and {len(figs)} figures. "
          "Germanium-fibre-cost figure left as a labelled placeholder.")


if __name__ == "__main__":
    main()
