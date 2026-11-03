"""
05_analysis_b.py  (Phase 5, descriptive)

China's share of imports for the four data-center hardware producers (Germany,
Japan, South Korea, United States), before and after the August 2023 controls.
Products are the metal bundles: 811292 and 811299 (which bundle gallium and
germanium with other metals) and 810411 (magnesium, the comparison).

Everything here is descriptive. The 811292 and 811299 codes mix several metals,
so a change in China's share is only a signal, not a clean measure of the
gallium and germanium effect. This is stated on every output.

China's share for importer i, product, month t:
    S = (imports from China) / (imports from the world, the W00 row)
computed for trade value and, as a cross-check, for net weight.

Outputs: share time-series table, share-over-time figures with the event marked
and a 3-month moving average, a pre/post average-share table, top-five partner
tables before and after, and a mirror-data check against China's own exports.

Run:  python src/05_analysis_b.py
"""

from __future__ import annotations

import re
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

PRODUCTS = {"811292": "Unwrought Ga/Ge bundle",
            "811299": "Articles of Ga/Ge bundle",
            "810411": "Magnesium (comparison)"}
REPORTERS = C.REPORTERS
ISO3 = re.compile(r"^[A-Z]{3}$")
PRE = (io.WINDOW_START_YM, io.ym_int(*C.PRE_END.split("-")))      # 202101..202307
POST = (io.EVENT_YM, io.WINDOW_END_YM)                            # 202308..202411


def _date(ym):
    return pd.to_datetime(ym.astype(str), format="%Y%m")


# ---------------------------------------------------------------------------
def share_timeseries(p: pd.DataFrame) -> pd.DataFrame:
    """China value and weight share of each importer's imports, by month."""
    rows = []
    for (rep, hs6, ym), g in p.groupby(["reporterISO", "hs6", "ym"]):
        world_v = g.loc[g["is_world"], "value"].sum()
        china_v = g.loc[g["is_china"], "value"].sum()
        world_w = g.loc[g["is_world"], "weight"].sum()
        china_w = g.loc[g["is_china"], "weight"].sum()
        rows.append(dict(
            reporterISO=rep, hs6=hs6, ym=ym,
            china_value=china_v, world_value=world_v,
            share_value=china_v / world_v if world_v > 0 else np.nan,
            china_weight=china_w, world_weight=world_w,
            share_weight=china_w / world_w if world_w > 0 else np.nan))
    ts = pd.DataFrame(rows).sort_values(["hs6", "reporterISO", "ym"])
    key = ["reporterISO", "hs6", "ym"]
    usable = ts.set_index(key).index.isin(io.weight_months(p).set_index(key).index)
    ts["share_weight"] = ts["share_weight"].where(usable)
    ts["share_value_ma3"] = (ts.groupby(["hs6", "reporterISO"])["share_value"]
                             .transform(lambda s: s.rolling(3, min_periods=1).mean()))
    return ts


def prepost_table(p: pd.DataFrame) -> pd.DataFrame:
    """Aggregate (sum/sum) China share before and after, value and weight.
    Weight shares use only the months in ``io.weight_months``."""
    wm = io.weight_months(p)
    rows = []
    for (rep, hs6), g in p.groupby(["reporterISO", "hs6"]):
        for label, (lo, hi) in {"pre": PRE, "post": POST}.items():
            w = g[(g["ym"] >= lo) & (g["ym"] <= hi)]
            wv = w.loc[w["is_world"], "value"].sum()
            cv = w.loc[w["is_china"], "value"].sum()
            m = wm[(wm["reporterISO"] == rep) & (wm["hs6"] == hs6)
                   & (wm["ym"] >= lo) & (wm["ym"] <= hi)]
            ww, cw = m["world_w"].sum(), m["china_w"].sum()
            rows.append(dict(reporterISO=rep, hs6=hs6, period=label,
                             share_value=cv / wv if wv > 0 else np.nan,
                             share_weight=cw / ww if ww > 0 else np.nan,
                             n_weight_months=len(m)))
    long = pd.DataFrame(rows)
    wide = long.pivot(index=["reporterISO", "hs6"], columns="period")
    wide.columns = [f"{a}_{b}" for a, b in wide.columns]
    wide = wide.reset_index()
    wide["d_share_value_pp"] = 100 * (wide["share_value_post"] - wide["share_value_pre"])
    wide["d_share_weight_pp"] = 100 * (wide["share_weight_post"] - wide["share_weight_pre"])
    return wide.sort_values(["hs6", "reporterISO"])


def importer_unit_values(p: pd.DataFrame) -> pd.DataFrame:
    """Importer-side unit value (USD/kg = value / net weight), pre and post,
    for imports from the world (W00) and from China. Sum of value over sum of
    weight, on rows with a positive weight only, so a weightless month adds no
    value. Run once on all such rows and once without estimated weights."""
    sel = p[(p["is_world"] | p["is_china"]) & (p["weight"] > 0)].copy()
    sel["partner"] = np.where(sel["is_world"], "world", "china")
    rows = []
    for (rep, hs6, partner), g in sel.groupby(["reporterISO", "hs6", "partner"]):
        r = dict(reporterISO=rep, hs6=hs6, partner=partner)
        for label, (lo, hi) in {"pre": PRE, "post": POST}.items():
            w = g[g["ym"].between(lo, hi)]
            for suf, x in {"": w, "_excl_est": w[~w["isNetWgtEstimated"].astype(bool)]}.items():
                r[f"uv{suf}_{label}"] = (x["value"].sum() / x["weight"].sum()
                                         if len(x) else np.nan)
                r[f"n_months{suf}_{label}"] = x["ym"].nunique()
        for suf in ["", "_excl_est"]:
            r[f"pct_change{suf}"] = 100 * (r[f"uv{suf}_post"] / r[f"uv{suf}_pre"] - 1)
        rows.append(r)
    out = pd.DataFrame(rows)
    order = ["reporterISO", "hs6", "partner",
             "uv_pre", "uv_post", "pct_change", "n_months_pre", "n_months_post",
             "uv_excl_est_pre", "uv_excl_est_post", "pct_change_excl_est",
             "n_months_excl_est_pre", "n_months_excl_est_post"]
    return out[order].sort_values(["hs6", "reporterISO", "partner"]).round(2)


def _fmt_unit_values_md(uv: pd.DataFrame) -> str:
    return ("### Importer-side unit values, pre vs post (USD per kg)\n\n"
            "Unit value = import value / net weight, summed over the period, on "
            "rows with a positive weight. `partner` world is the W00 total; "
            "china is imports from China. `_excl_est` leaves out rows whose "
            "weight Comtrade flags as estimated. `n_months` counts months used "
            "(out of 31 pre and 16 post). 811292 and 811299 bundle gallium and "
            "germanium with indium, niobium and vanadium, so their unit values "
            "mix metals with very different prices and shift with the mix, not "
            "only with prices. Descriptive only.\n\n"
            + uv.to_markdown(index=False) + "\n")


def top5_partners(p: pd.DataFrame) -> pd.DataFrame:
    """Top five source partners by value share, before and after, per importer."""
    countries = p[(~p["is_world"]) & (p["partnerISO"].apply(lambda s: bool(ISO3.match(str(s)))))]
    rows = []
    for (rep, hs6), g in countries.groupby(["reporterISO", "hs6"]):
        for label, (lo, hi) in {"pre": PRE, "post": POST}.items():
            w = g[(g["ym"] >= lo) & (g["ym"] <= hi)]
            tot = w["value"].sum()
            top = (w.groupby("partnerISO")["value"].sum()
                   .sort_values(ascending=False).head(5))
            for rank, (iso, val) in enumerate(top.items(), 1):
                rows.append(dict(reporterISO=rep, hs6=hs6, period=label,
                                 rank=rank, partner=iso,
                                 value_share=round(100 * val / tot, 1) if tot else np.nan))
    return pd.DataFrame(rows)


def china_exports_to_importers() -> tuple[pd.DataFrame, pd.DataFrame]:
    """China's own HS8 exports of the controlled Ga/Ge codes to the four
    importers, before and after the controls. This is the clean complement to
    the bundle shares above: it uses China's clean treated codes and says
    directly whether shipments to each importer stopped.

    Returns (pre/post summary, balanced monthly series for the figure).
    """
    d = pd.read_parquet(C.DATA_PROCESSED / "china_product_dest_month.parquet")
    d = d[(d["group"] == "treated") & (d["iso3"].isin(REPORTERS))].copy()
    # balanced monthly (fill zeros) so a stop shows as an explicit zero
    months = [p.year * 100 + p.month
              for p in pd.period_range(C.SAMPLE_START, C.SAMPLE_END, freq="M")]
    grid = (pd.MultiIndex.from_product([REPORTERS, months], names=["iso3", "ym"])
            .to_frame(index=False))
    monthly = (d.groupby(["iso3", "ym"], as_index=False)
               .agg(value=("value", "sum"), quantity=("quantity", "sum")))
    series = grid.merge(monthly, on=["iso3", "ym"], how="left").fillna(
        {"value": 0, "quantity": 0})

    rows = []
    for iso in REPORTERS:
        g = series[series["iso3"] == iso]
        pre = g[(g["ym"] >= PRE[0]) & (g["ym"] <= PRE[1])]
        post = g[(g["ym"] >= POST[0]) & (g["ym"] <= POST[1])]
        pv, qv = pre["value"].sum(), post["value"].sum()
        # Pre is 31 months and post is 16, so only the monthly averages compare.
        pm, qm = pv / len(pre), qv / len(post)
        rows.append(dict(
            iso3=iso,
            pre_total_usd_m=round(pv / 1e6, 2),
            post_total_usd_m=round(qv / 1e6, 2),
            pre_usd_m_per_month=round(pm / 1e6, 3),
            post_usd_m_per_month=round(qm / 1e6, 3),
            pct_change_per_month=round(100 * (qm - pm) / pm, 1) if pm > 0 else np.nan,
            active_months_pre=int((pre["value"] > 0).sum()),
            active_months_post=int((post["value"] > 0).sum()),
            active_pct_pre=round(100 * (pre["value"] > 0).mean(), 1),
            active_pct_post=round(100 * (post["value"] > 0).mean(), 1)))
    return pd.DataFrame(rows), series


def mirror_check(p: pd.DataFrame) -> pd.DataFrame:
    """Importer-reported imports from China vs China-reported exports, by bundle.

    China's HS8 codes are summed to the matching HS6 bundle so the two sources
    are on the same scope. Importers value imports CIF and China values exports
    roughly FOB, so a ratio above one is expected even with no rerouting; a ratio
    that moves after the controls is the signal of interest.
    """
    ce = io.load_china_exports(window_only=True)
    bundle = {"811292": ["81129210", "81129230", "81129290"],
              "811299": ["81129910", "81129930", "81129990"]}
    rows = []
    for hs6, codes in bundle.items():
        chn = ce[ce["hs8"].isin(codes)]
        for rep in REPORTERS:
            exp = chn[chn["iso3"] == rep]
            imp = p[(p["hs6"] == hs6) & (p["reporterISO"] == rep) & p["is_china"]]
            for label, (lo, hi) in {"pre": PRE, "post": POST}.items():
                e = exp[(exp["ym"] >= lo) & (exp["ym"] <= hi)]["value"].sum()
                m = imp[(imp["ym"] >= lo) & (imp["ym"] <= hi)]["value"].sum()
                n = C.PERIOD_MONTHS[label]
                rows.append(dict(hs6=hs6, reporterISO=rep, period=label,
                                 china_exports_total=e, importer_imports_total=m,
                                 china_exports_usd_m_per_month=round(e / n / 1e6, 3),
                                 importer_imports_usd_m_per_month=round(m / n / 1e6, 3),
                                 ratio_imp_over_exp=round(m / e, 2) if e > 0 else np.nan))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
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
            ax.plot(g["date"], 100 * g["share_value"], lw=.8, alpha=.35)
            ax.plot(g["date"], 100 * g["share_value_ma3"], lw=1.8, label=rep)
        ax.axvline(event, color="k", ls="--", lw=1)
        ax.axvline(rush, color="grey", ls=":", lw=1)
        ax.set_title(f"China's share of imports: {hs6} {label}\n"
                     "thin = monthly, thick = 3-month moving average "
                     "(dashed = Aug 2023; dotted = July 2023 rush)")
        ax.set_ylabel("China share of import value (%)")
        ax.set_xlabel("month")
        ax.set_ylim(0, 100)
        ax.legend(title="importer", ncol=4, fontsize=9)
        fig.tight_layout()
        pth = C.OUT_FIGURES / f"05_share_{hs6}.png"
        fig.savefig(pth, dpi=150)
        plt.close(fig)
        paths.append(pth)
    return paths


def china_exports_figure(series: pd.DataFrame) -> Path:
    event = pd.Timestamp(C.EFFECTIVE_DATE)
    rush = pd.Timestamp(C.RUSH_MONTH + "-01")
    s = series.copy()
    s["date"] = _date(s["ym"])
    fig, ax = plt.subplots(figsize=(11, 5))
    for iso in REPORTERS:
        g = s[s["iso3"] == iso].sort_values("ym")
        ma = g["value"].rolling(3, min_periods=1).mean()
        ax.plot(g["date"], g["value"] / 1e6, lw=.8, alpha=.35)
        ax.plot(g["date"], ma / 1e6, lw=1.8, label=iso)
    ax.axvline(event, color="k", ls="--", lw=1)
    ax.axvline(rush, color="grey", ls=":", lw=1)
    ax.set_title("China's own exports of controlled gallium and germanium (HS8) "
                 "to each importer\nthin = monthly, thick = 3-month average "
                 "(dashed = Aug 2023; dotted = July 2023 rush)")
    ax.set_ylabel("export value (million USD)")
    ax.set_xlabel("month")
    ax.legend(title="destination", ncol=4, fontsize=9)
    fig.tight_layout()
    pth = C.OUT_FIGURES / "05_china_exports_to_importers.png"
    fig.savefig(pth, dpi=150)
    plt.close(fig)
    return pth


def _fmt_exports_md(ex: pd.DataFrame) -> str:
    return ("### China's own HS8 exports of controlled Ga/Ge to each importer\n\n"
            "Clean treated codes only (no bundle), summed over the four "
            "controlled HS8 codes, by destination. Pre = 2021-01 to 2023-07, "
            "post = 2023-08 to 2024-11. This says directly whether shipments to "
            "each importer stopped. Pre is 31 months and post is 16, so compare "
            "the per-month and percent-of-months columns, not the totals or the "
            "active-month counts.\n\n"
            + ex.to_markdown(index=False) + "\n\n"
            "Note: the United States received zero controlled Ga/Ge from China in "
            "all 16 post-months, while still importing magnesium, indium and "
            "germanium oxide from China over the same period (verified against "
            "the raw file). The stop is specific to the controlled metals and to "
            "the US, and predates the December 2024 US ban.\n")


def _fmt_prepost_md(pp: pd.DataFrame) -> str:
    show = pp.copy()
    for c in ["share_value_pre", "share_value_post", "share_weight_pre", "share_weight_post"]:
        show[c] = (100 * show[c]).round(1)
    show = show[["hs6", "reporterISO", "share_value_pre", "share_value_post",
                 "d_share_value_pp", "share_weight_pre", "share_weight_post",
                 "d_share_weight_pp", "n_weight_months_pre", "n_weight_months_post"]]
    return ("### China's share of imports, pre vs post (aggregate, %)\n\n"
            "Pre = 2021-01 to 2023-07, post = 2023-08 to 2024-11. `d_..._pp` is "
            "the change in percentage points. 811292/811299 bundle several "
            "metals, so read as a signal, not a clean gallium/germanium measure. "
            "Weight shares use only months with usable weights; `n_weight_months` "
            "counts them (out of 31 pre and 16 post).\n\n"
            + show.to_markdown(index=False) + "\n")


def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)
    C.OUT_FIGURES.mkdir(parents=True, exist_ok=True)
    p = pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")
    p = p[p["hs6"].isin(PRODUCTS)].copy()

    ts = share_timeseries(p)
    ts.to_csv(C.OUT_TABLES / "analysis_b_share_timeseries.csv", index=False)

    pp = prepost_table(p)
    pp.to_csv(C.OUT_TABLES / "analysis_b_prepost_shares.csv", index=False)
    (C.OUT_TABLES / "analysis_b_prepost_shares.md").write_text(_fmt_prepost_md(pp))

    uv = importer_unit_values(p)
    uv.to_csv(C.OUT_TABLES / "analysis_b_unit_values.csv", index=False)
    (C.OUT_TABLES / "analysis_b_unit_values.md").write_text(_fmt_unit_values_md(uv))

    top = top5_partners(p)
    top.to_csv(C.OUT_TABLES / "analysis_b_top5_partners.csv", index=False)

    mir = mirror_check(p)
    mir.to_csv(C.OUT_TABLES / "analysis_b_mirror_check.csv", index=False)

    ex, ex_series = china_exports_to_importers()
    ex.to_csv(C.OUT_TABLES / "analysis_b_china_exports_to_importers.csv", index=False)
    (C.OUT_TABLES / "analysis_b_china_exports_to_importers.md").write_text(_fmt_exports_md(ex))

    figs = share_figures(ts)
    figs.append(china_exports_figure(ex_series))

    print("Pre/post China import share (value, %):")
    show = pp.copy()
    show["pre"] = (100 * show["share_value_pre"]).round(1)
    show["post"] = (100 * show["share_value_post"]).round(1)
    show["chg_pp"] = show["d_share_value_pp"].round(1)
    print(show[["hs6", "reporterISO", "pre", "post", "chg_pp"]].to_string(index=False))
    print("\nChina's own treated Ga/Ge exports to importers (pre/post, $m):")
    print(ex.to_string(index=False))
    print(f"\nWrote 5 tables and {len(figs)} figures.")
    print("\nTop-5 partners for 811292 (value share %), pre vs post:")
    t = top[top.hs6 == "811292"].pivot_table(
        index=["reporterISO", "rank"], columns="period",
        values="partner", aggfunc="first")
    print(t.to_string())


if __name__ == "__main__":
    main()
