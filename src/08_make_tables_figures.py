"""
08_make_tables_figures.py  (Phase 8)

Thesis-ready figures and tables in one consistent style, written to
output/thesis/. Every item is built from tables that steps 01 to 07 write, or
from the processed panels, so `run_all.py` regenerates all of output/ in one
go. Nothing here estimates a new specification, except the event-study
coefficients for Figure 2, which reuse the Analysis A function unchanged.

Figures (PNG at 300 dpi and PDF):
  fig1_china_exports       China's monthly exports, controlled vs comparison
  fig2_event_study         Event study, four outcomes, both comparisons
  fig3_import_shares       China's share of importers' 811292 / 811299 imports
  fig4_fibre_placebo       Fibre vs placebo China shares, by importer
  fig5_robustness          Log quantity and log value across robustness checks

Tables (Markdown and LaTeX booktabs):
  tab1_baseline            Baseline DiD by comparison group
  tab2_price_bounds        Unit-value DiD with price bounds
  tab3_abundance           With and without Abundance x Post
  tab4_robustness          Robustness checks
  tab5_import_shares       China's share of imports, pre vs post
  tab6_china_exports       China's controlled exports to the four importers
  tab7_fibre_placebo       Fibre vs placebo
  tab8_ge_fibre_cost       Germanium share of fibre cost and implied cost change

output/thesis/INDEX.md lists each item with the script and CSV it comes from.

Run:  python src/08_make_tables_figures.py   (after 01 to 07)
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

OUT = C.OUTPUT / "thesis"
T = C.OUT_TABLES


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# Style: one place, used by every figure
# ---------------------------------------------------------------------------
BLUE, ORANGE, GREEN, AMBER = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, GREY, GRID = "#0b0b0b", "#898781", "#e6e5e0"
REPORTER_NAMES = {"DEU": "Germany", "JPN": "Japan", "KOR": "South Korea",
                  "USA": "United States"}
REPORTER_STYLE = {"DEU": (BLUE, "-"), "JPN": (ORANGE, "--"),
                  "KOR": (GREEN, "-."), "USA": (AMBER, ":")}
EVENT = pd.Timestamp(C.EFFECTIVE_DATE)
RUSH = pd.Timestamp(C.RUSH_MONTH + "-01")

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID,
    "grid.linewidth": .8, "axes.axisbelow": True,
    "axes.edgecolor": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
    "savefig.dpi": 300, "savefig.bbox": "tight",
})


def _date(ym: pd.Series) -> pd.Series:
    return pd.to_datetime(ym.astype(int).astype(str), format="%Y%m")


def _events(ax, label=True):
    """July 2023 announcement (dotted) and August 2023 controls (dashed)."""
    ax.axvline(RUSH, color=GREY, ls=":", lw=1.1)
    ax.axvline(EVENT, color=INK, ls="--", lw=1.1)
    if label:
        top = ax.get_ylim()[1]
        ax.annotate("Announced\n3 Jul 2023", (RUSH, top), xytext=(-4, -2),
                    textcoords="offset points", ha="right", va="top",
                    fontsize=8, color=GREY)
        ax.annotate("Controls effective\n1 Aug 2023", (EVENT, top), xytext=(4, -2),
                    textcoords="offset points", ha="left", va="top", fontsize=8)


def _date_axis(ax):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_xlim(pd.Timestamp("2020-12-15"), pd.Timestamp("2024-12-15"))


def _save(fig, name) -> list[Path]:
    paths = [OUT / f"{name}.png", OUT / f"{name}.pdf"]
    fig.savefig(paths[0])
    # No creation date, so an unchanged PDF is byte-identical between runs
    fig.savefig(paths[1], metadata={"CreationDate": None})
    plt.close(fig)
    return paths


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def fig1_china_exports() -> list[Path]:
    d = pd.read_parquet(C.DATA_PROCESSED / "china_product_month.parquet")
    d = d[d["group"] != "exclude"]
    g = d.groupby(["metal", "ym"])["value"].sum().unstack(0) / 1e6
    g.index = _date(pd.Series(g.index))
    fig, (a, b) = plt.subplots(2, 1, figsize=(6.5, 5.6), sharex=True)
    a.plot(g.index, g["gallium"], color=BLUE, lw=1.8, label="Gallium (2 codes)")
    a.plot(g.index, g["germanium"], color=ORANGE, lw=1.8, ls="--",
           label="Germanium (2 codes)")
    a.set_title("A. Controlled metals")
    a.set_ylabel("Export value (US\\$ million)")
    a.legend(loc="upper left", frameon=False)
    a.set_ylim(0, None)
    _events(a)
    b.plot(g.index, g["magnesium"], color=GREEN, lw=1.8, label="Magnesium")
    b.plot(g.index, g["indium"], color=AMBER, lw=1.8, ls="--", label="Indium (2 codes)")
    b.set_title("B. Comparison metals")
    b.set_ylabel("Export value (US\\$ million)")
    b.legend(loc="upper left", frameon=False)
    b.set_ylim(0, None)
    _events(b, label=False)
    b.set_xlabel("Month")
    _date_axis(b)
    fig.suptitle("Figure 1. China's monthly exports, January 2021 to November 2024",
                 x=0.02, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.02, -0.01, "Source: China customs HS8 export data, summed over "
             "destinations. Note the different vertical scales.", fontsize=8,
             color=GREY)
    fig.tight_layout()
    return _save(fig, "fig1_china_exports")


def fig2_event_study(A) -> list[Path]:
    d = A.analysis_panel()
    sub = d[d["hs8"].isin(A.TREATED + A.COMPARISONS["both"])].copy()
    panels = [("log_quantity", "ols", "A. Log export quantity (OLS)"),
              ("log_value", "ols", "B. Log export value (OLS)"),
              ("log_unit_value", "ols", "C. Log unit value (OLS)"),
              ("value", "ppml", "D. Export value in levels (PPML)")]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6), sharex=True)
    for ax, (outcome, est, title) in zip(axes.flat, panels):
        co = A._event_coefs(sub, outcome, est)
        clipped = 0
        if est == "ppml":
            keep = co["beta"].between(-6, 6)
            clipped = int((~keep).sum())
            co = co[keep]
        # Reindex to every month so a month without an estimate breaks the line
        # instead of being bridged (log panels have none for August 2023).
        full = pd.date_range("2021-01-01", "2024-11-01", freq="MS")
        co = co.set_index("date").reindex(full)
        co["date"] = co.index
        co["ym"] = co.index.year * 100 + co.index.month
        ax.axhline(0, color=INK, lw=.7)
        ax.fill_between(co["date"], co["lo"], co["hi"], color=BLUE, alpha=.18, lw=0)
        ax.plot(co["date"], co["beta"], color=BLUE, lw=1.4, marker="o", ms=2.5)
        ref = co[co["ym"] == A.REF_MONTH]
        ax.plot(ref["date"], ref["beta"], "o", ms=5, mfc="white", mec=INK)
        _events(ax, label=False)
        ax.set_title(title)
        if clipped:
            ax.annotate(f"{clipped} month(s) outside ±6 not shown",
                        (0.02, 0.04), xycoords="axes fraction", fontsize=7.5,
                        color=GREY)
        _date_axis(ax)
        ax.tick_params(axis="x", rotation=0)
    for ax in axes[:, 0]:
        ax.set_ylabel("Treated × month coefficient")
    for ax in axes[1]:
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.set_xlabel("Month")
    fig.suptitle("Figure 2. Event study: controlled gallium and germanium vs "
                 "magnesium and indium", x=0.02, ha="left", fontsize=11,
                 fontweight="bold")
    fig.text(0.02, -0.03,
             "Product and month fixed effects. Reference month June 2023 (open "
             "circle). Shaded: 95% cluster-robust intervals by product; with 7 "
             "products these are too narrow,\nso read significance from the "
             "randomization p-values in Table 1. Dotted line: announcement; "
             "dashed line: controls effective.\nGaps: no estimate. In A to C, "
             "August 2023 has none because all four treated codes exported "
             "nothing (logs drop zeros).", fontsize=8, color=GREY)
    fig.tight_layout()
    return _save(fig, "fig2_event_study")


def fig3_import_shares() -> list[Path]:
    ts = pd.read_csv(T / "analysis_b_share_timeseries.csv", dtype={"hs6": str})
    ts["date"] = _date(ts["ym"])
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)
    titles = {"811292": "A. Unwrought (HS 811292)", "811299": "B. Articles (HS 811299)"}
    for ax, (hs6, title) in zip(axes, titles.items()):
        g = ts[ts["hs6"] == hs6]
        for rep, (col, ls) in REPORTER_STYLE.items():
            r = g[g["reporterISO"] == rep]
            ax.plot(r["date"], 100 * r["share_value_ma3"], color=col, ls=ls,
                    lw=1.6, label=REPORTER_NAMES[rep])
        ax.set_ylim(0, 105)
        _events(ax, label=False)
        ax.set_title(title)
        ax.set_xlabel("Month")
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[0].set_ylabel("China's share of import value (%)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4,
               frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle("Figure 3. China's share of imports of gallium-germanium "
                 "bundles, by importer", x=0.02, ha="left", fontsize=11,
                 fontweight="bold")
    fig.text(0.02, -0.14,
             "Source: UN Comtrade, reporter imports. Trailing 3-month average. "
             "Both codes also contain indium, niobium and vanadium.\nDotted line: "
             "announcement; dashed line: controls effective.", fontsize=8,
             color=GREY)
    fig.tight_layout()
    return _save(fig, "fig3_import_shares")


def fig4_fibre_placebo() -> list[Path]:
    ts = pd.read_csv(T / "analysis_c_placebo_timeseries.csv", dtype={"hs6": str})
    ts["date"] = _date(ts["ym"])
    series = {"900110": (BLUE, "-", 1.8, "Optical fibre (900110)"),
              "854470": (ORANGE, "-", 1.8, "Fibre cable (854470)"),
              "854442": (GREY, "--", 1.2, "Placebo: copper cable, connectors (854442)"),
              "854449": (INK, ":", 1.2, "Placebo: copper cable, no connectors (854449)")}
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), sharex=True)
    for ax, rep in zip(axes.flat, C.REPORTERS):
        g = ts[ts["reporterISO"] == rep]
        for hs6, (col, ls, lw, name) in series.items():
            r = g[g["hs6"] == hs6]
            ax.plot(r["date"], 100 * r["share_value_ma3"], color=col, ls=ls,
                    lw=lw, label=name)
        ax.set_ylim(0, None)
        ax.axvline(EVENT, color=INK, ls="--", lw=1.1)
        ax.set_title(REPORTER_NAMES[rep])
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for ax in axes[:, 0]:
        ax.set_ylabel("China's share of\nimport value (%)")
    for ax in axes[1]:
        ax.set_xlabel("Month")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center",
               ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.07))
    fig.suptitle("Figure 4. China's share of fibre imports against copper-cable "
                 "placebos", x=0.02, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.02, -0.12,
             "Source: UN Comtrade. Trailing 3-month average. Dashed line: controls "
             "effective. Placebo choice pending Prof. Ma's approval. Descriptive only.",
             fontsize=8, color=GREY)
    fig.tight_layout()
    return _save(fig, "fig4_fibre_placebo")


ROB_LABELS = {"baseline": "Baseline", "excl_july2023": "Exclude July 2023",
              "event_july2023": "Event month July 2023"}


def _rob_label(r) -> str:
    if r["check"] == "drop_one":
        hs8 = r["detail"].split()[1]
        metal, _, fam = C.HS8_MAPPING[hs8]
        return f"Drop {fam} {metal}"
    return ROB_LABELS[r["check"]]


def fig5_robustness() -> list[Path]:
    t = pd.read_csv(T / "robustness_analysis_a.csv")
    t = t[t["outcome"].isin(["log_quantity", "log_value"])].copy()
    t["label"] = t.apply(_rob_label, axis=1)
    order = list(dict.fromkeys(t["label"]))
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.8), sharey=True,
                             gridspec_kw={"wspace": 0.35})
    for ax, (outcome, title) in zip(axes, [("log_quantity", "A. Log quantity"),
                                           ("log_value", "B. Log value")]):
        g = t[t["outcome"] == outcome].set_index("label").reindex(order)
        y = np.arange(len(order))[::-1]
        base = g.loc["Baseline", "beta"]
        ax.axvline(0, color=INK, lw=.7)
        ax.axvline(base, color=GREY, ls="--", lw=.9)
        ax.errorbar(g["beta"], y, xerr=1.96 * g["se_cluster"], fmt="o",
                    color=BLUE, ms=4, lw=1, capsize=0)
        # p-values in a column at the right edge, clear of the markers
        trans = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
        for yi, p in zip(y, g["p_ri"]):
            ax.text(1.01, yi, f"p = {p:.3f}", transform=trans, va="center",
                    ha="left", fontsize=7.5, color=GREY)
        ax.set_yticks(y)
        ax.set_yticklabels(order)
        ax.set_title(title)
        ax.set_xlabel("Coefficient on Treated × Post")
        ax.grid(axis="x", color=GRID)
        ax.grid(axis="y", visible=False)
    fig.suptitle("Figure 5. Robustness of the baseline estimate", x=0.02,
                 ha="left", fontsize=11, fontweight="bold")
    fig.text(0.02, -0.06,
             "Bars: 95% cluster-robust intervals (too narrow with 7 products). "
             "p: exact randomization p-value. Dashed line: baseline.",
             fontsize=8, color=GREY)
    fig.tight_layout()
    return _save(fig, "fig5_robustness")


# ---------------------------------------------------------------------------
# Tables: Markdown and LaTeX
# ---------------------------------------------------------------------------
def _tex_escape(s) -> str:
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
                 ("_", r"\_"), ("#", r"\#"), ("$", r"\$")]:
        s = s.replace(a, b)
    return s.replace("×", r"$\times$").replace("−", "$-$")


def _to_latex(df: pd.DataFrame, caption: str, label: str, note: str) -> str:
    align = "l" + "r" * (df.shape[1] - 1)
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             # LaTeX numbers tables itself, so drop the "Table N. " prefix
             rf"\caption{{{_tex_escape(caption.split('. ', 1)[-1])}}}",
             rf"\label{{{label}}}",
             rf"\begin{{tabular}}{{{align}}}", r"\toprule",
             " & ".join(_tex_escape(c) for c in df.columns) + r" \\", r"\midrule"]
    for _, row in df.iterrows():
        lines.append(" & ".join(_tex_escape("" if pd.isna(v) else v) for v in row) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}",
              rf"\par\smallskip\parbox{{\linewidth}}{{\footnotesize {_tex_escape(note)}}}",
              r"\end{table}", ""]
    return "\n".join(lines)


def _write_table(df: pd.DataFrame, name: str, caption: str, note: str) -> list[Path]:
    md = "\n".join([f"**{caption}**", "", df.to_markdown(index=False), "", note, ""])
    p_md, p_tex = OUT / f"{name}.md", OUT / f"{name}.tex"
    p_md.write_text(md)
    p_tex.write_text(_to_latex(df, caption, f"tab:{name}", note))
    return [p_md, p_tex]


OUTCOME_LABELS = {"log_value": "Log value (OLS)", "log_quantity": "Log quantity (OLS)",
                  "log_unit_value": "Log unit value (OLS)", "value": "Value (PPML)",
                  "quantity": "Quantity (PPML)", "log1p_value": "Log(1+value) (OLS)",
                  "log1p_quantity": "Log(1+quantity) (OLS)"}


def _cell(b, se=None, p=None) -> str:
    s = f"{b:+.3f}"
    if se is not None and pd.notna(se):
        s += f" ({se:.3f})"
    if p is not None and pd.notna(p):
        s += f" [{p:.3f}]"
    return s.replace("-", "−")


def tab1_baseline() -> list[Path]:
    t = pd.read_csv(T / "analysis_a_by_comparison.csv")
    t["cell"] = [_cell(b, s, p) for b, s, p in zip(t["beta"], t["se_cluster"], t["p_ri"])]
    w = t.pivot(index=["outcome", "estimator"], columns="comparison", values="cell")
    w = w.reindex([(o, e) for o, e in [("log_quantity", "ols"), ("log_value", "ols"),
                                       ("log_unit_value", "ols"), ("value", "ppml"),
                                       ("quantity", "ppml")]]).reset_index()
    n = t.groupby("comparison")["n_perm"].first()
    df = pd.DataFrame({
        "Outcome": w["outcome"].map(OUTCOME_LABELS),
        "Mg + In (main)": w["both"], "Indium only": w["indium"],
        "Magnesium only": w["magnesium"]})
    df.loc[len(df)] = ["Randomization assignments", n["both"], n["indium"], n["magnesium"]]
    return _write_table(
        df, "tab1_baseline",
        "Table 1. Effect of the controls on China's exports: baseline DiD by comparison group",
        "Coefficient on Treated × Post with product and month fixed effects. "
        "Cluster-robust SE by product in parentheses; exact randomization "
        "p-value in brackets (smallest possible: 0.029, 0.067, 0.200). "
        "Treated: four gallium and germanium HS8 codes. Monthly, January 2021 "
        "to November 2024. Source: src/04_analysis_a.py, analysis_a_by_comparison.csv.")


def tab2_price_bounds() -> list[Path]:
    t = pd.read_csv(T / "analysis_a_price_bounds.csv")
    t["cell"] = [_cell(b, s, p) for b, s, p in zip(t["beta"], t["se_cluster"], t["p_ri"])]
    w = t.pivot(index="comparison", columns="variant", values="cell").reindex(
        ["both", "indium", "magnesium"])
    df = pd.DataFrame({
        "Comparison": ["Mg + In (main)", "Indium only", "Magnesium only"],
        "As recorded": w["as_recorded"].values,
        "Low price bound (p5)": w["low_price_bound"].values,
        "High price bound (p95)": w["high_price_bound"].values})
    return _write_table(
        df, "tab2_price_bounds",
        "Table 2. Unit-value DiD with price bounds for rows with value but no quantity",
        "104 destination rows with value > 0 and quantity = 0 are given a quantity "
        "at each code's 5th and 95th percentile unit value, January 2021 to July "
        "2023. 33 product-months with no exports stay missing. Log unit value, "
        "OLS; SE in parentheses, randomization p in brackets. Source: "
        "src/04_analysis_a.py, analysis_a_price_bounds.csv.")


def tab3_abundance() -> list[Path]:
    t = pd.read_csv(T / "analysis_a_abundance.csv")
    v = pd.read_csv(T / "analysis_a_abundance_variation.csv")
    t = t[t["comparison"] == "both"]
    rows = []
    order = ["log_quantity", "log_value", "log_unit_value", "value", "quantity"]
    t = t.assign(_o=t["outcome"].map(order.index)).sort_values("_o", kind="stable")
    for (o, e), g in t.groupby(["outcome", "estimator"], sort=False):
        r = {"Outcome": OUTCOME_LABELS[o]}
        for ver, lab in [("main_usgs", "USGS"), ("sensitivity_germanium_0.60", "Ge = 0.60")]:
            for ctl, cl in [("without", "without"), ("with", "with")]:
                x = g[(g["version"] == ver) & (g["abundance_control"] == ctl)].iloc[0]
                if ver == "sensitivity_germanium_0.60" and ctl == "without":
                    continue
                r[f"{cl} control" if ver == "main_usgs" else f"with control ({lab})"] = \
                    _cell(x["beta"], p=x["p_ri"])
        rows.append(r)
    df = pd.DataFrame(rows)
    vb = v[v["comparison"] == "both"].set_index("version")
    note = (
        "Treated × Post coefficient, comparison Mg + In, randomization p in "
        "brackets. Abundance is China's share of world production: gallium 0.984, "
        "magnesium 0.889, indium 0.671 (2022) and germanium 0.679 (2020, latest "
        "USGS year); sensitivity sets germanium to 0.60 (USITC 2024, secondary). "
        f"Correlation of Abundance × Post with Treated × Post after fixed effects: "
        f"{vb.loc['main_usgs', 'corr_after_fe']:.2f} (USGS), "
        f"{vb.loc['sensitivity_germanium_0.60', 'corr_after_fe']:.2f} (Ge = 0.60). "
        "Source: src/04_analysis_a.py, analysis_a_abundance.csv; shares and pages "
        "in metal_characteristics.csv.")
    return _write_table(df, "tab3_abundance",
                        "Table 3. Baseline DiD with and without an abundance control", note)


def tab4_robustness() -> list[Path]:
    t = pd.read_csv(T / "robustness_analysis_a.csv")
    t["label"] = t.apply(lambda r: "Log(1 + x)" if r["check"] == "log1p"
                         else _rob_label(r), axis=1)
    t["cell"] = [_cell(b, p=p) for b, p in zip(t["beta"], t["p_ri"])]
    t["col"] = t["outcome"].replace({"log1p_value": "log_value",
                                     "log1p_quantity": "log_quantity"})
    w = t.pivot(index="label", columns="col", values="cell")
    w = w.reindex(list(dict.fromkeys(t["label"])))
    cols = ["log_quantity", "log_value", "log_unit_value", "value", "quantity"]
    df = w[cols].reset_index().rename(columns={"label": "Check", **{
        c: OUTCOME_LABELS[c] for c in cols}}).fillna("")
    return _write_table(
        df, "tab4_robustness", "Table 4. Robustness of the baseline DiD",
        "Coefficient on Treated × Post, comparison Mg + In, exact randomization "
        "p in brackets (35 assignments; 20 when a treated code is dropped, 15 "
        "when a comparison code is dropped). The log(1 + x) row reports log(1 + "
        "value) and log(1 + quantity) in the log columns; it depends on units. "
        "Source: src/07_robustness.py, robustness_analysis_a.csv.")


def tab5_import_shares() -> list[Path]:
    t = pd.read_csv(T / "analysis_b_prepost_shares.csv", dtype={"hs6": str})
    names = {"811292": "811292 Unwrought bundle", "811299": "811299 Articles bundle",
             "810411": "810411 Magnesium (comparison)"}
    df = pd.DataFrame({
        "Product": t["hs6"].map(names), "Importer": t["reporterISO"].map(REPORTER_NAMES),
        "Pre (%)": (100 * t["share_value_pre"]).round(1),
        "Post (%)": (100 * t["share_value_post"]).round(1),
        "Change (pp)": t["d_share_value_pp"].round(1)})
    order = {k: i for i, k in enumerate(names)}
    df = df.iloc[t["hs6"].map(order).argsort(kind="stable")]
    return _write_table(
        df, "tab5_import_shares",
        "Table 5. China's share of importers' imports, before and after the controls",
        "Share of import value from China in imports from the world, summed over "
        "each period. Pre: January 2021 to July 2023 (31 months); post: August "
        "2023 to November 2024 (16). 811292 and 811299 also contain indium, "
        "niobium and vanadium. Source: src/05_analysis_b.py, "
        "analysis_b_prepost_shares.csv.")


def tab6_china_exports() -> list[Path]:
    t = pd.read_csv(T / "analysis_b_china_exports_to_importers.csv")
    df = pd.DataFrame({
        "Destination": t["iso3"].map(REPORTER_NAMES),
        "Pre, US$m per month": t["pre_usd_m_per_month"].round(3),
        "Post, US$m per month": t["post_usd_m_per_month"].round(3),
        "Change per month (%)": t["pct_change_per_month"].round(1),
        "Months with exports, pre": t["active_months_pre"].astype(int).astype(str) + " of 31",
        "Months with exports, post": t["active_months_post"].astype(int).astype(str) + " of 16"})
    return _write_table(
        df, "tab6_china_exports",
        "Table 6. China's exports of the controlled codes to the four importers",
        "Sum of the four controlled gallium and germanium HS8 codes, China customs "
        "data. Per-month averages, because the periods differ in length. Source: "
        "src/05_analysis_b.py, analysis_b_china_exports_to_importers.csv.")


def tab7_fibre_placebo() -> list[Path]:
    t = pd.read_csv(T / "robustness_fibre_placebo.csv", dtype={"hs6": str})
    names = {"900110": "Optical fibre", "854470": "Fibre cable",
             "854442": "Placebo, connectors", "854449": "Placebo, no connectors"}
    df = pd.DataFrame({
        "Importer": t["reporterISO"].map(REPORTER_NAMES),
        "Product": t["hs6"] + " " + t["hs6"].map(names),
        "Pre (%)": (100 * t["share_value_pre"]).round(1),
        "Post (%)": (100 * t["share_value_post"]).round(1),
        "Change (pp)": t["d_share_pp"].round(1),
        "Stands out": np.where(t["group"] == "fibre",
                               np.where(t["stands_out"], "yes", "no"), "")})
    return _write_table(
        df, "tab7_fibre_placebo",
        "Table 7. China's share of fibre imports against copper-cable placebos",
        "Share of import value from China. A fibre product stands out if its "
        "change is larger in absolute size than both placebos' for that importer "
        "(rule fixed before computing). Descriptive, no test. Placebo choice "
        "pending Prof. Ma's approval. Source: src/06_analysis_c.py, "
        "src/07_robustness.py, robustness_fibre_placebo.csv.")



def tab8_ge_fibre_cost() -> list[Path]:
    th = pd.read_csv(T / "analysis_c_theta.csv")
    th = th[th["ge_base"] == "use_173t"]
    rows = []
    for price, lab in [("fibre_3.65", "$3.65 (mid-2023)"), ("fibre_4.50", "$4.50 (July 2022)")]:
        g = th[th["fibre_price"] == price].set_index("case")
        r = {"Bare fibre price per fibre-km": lab,
             "Ge share of cost, central": f"{100 * g.loc['central', 'theta']:.1f}%",
             "Range": f"{100 * g.loc['low', 'theta']:.1f} to {100 * g.loc['high', 'theta']:.1f}%"}
        for rise in C.GE_PRICE_RISES:
            r[f"Fibre cost if Ge +{round(100 * rise)}%"] = \
                f"+{100 * g.loc['central', 'theta'] * rise:.1f}%"
        rows.append(r)
    sens = pd.read_csv(T / "analysis_c_theta.csv")
    s = sens[(sens["ge_base"] == "production_140t_sensitivity")
             & (sens["fibre_price"] == "fibre_3.65") & (sens["case"] == "central")]["theta"].iloc[0]
    return _write_table(
        pd.DataFrame(rows), "tab8_ge_fibre_cost",
        "Table 8. Germanium's share of bare optical fibre cost and the implied cost change",
        "Share = germanium per fibre-km x germanium price / bare fibre price. "
        "Germanium per fibre-km = 173 t world use in 2020 (BRGM, 2023) x fibre share "
        "of use (23%, SCRREEN3, n.d.; 33%, BRGM, 2023) / world fibre demand "
        "(480M fibre-km in 2019, CRU, 2020; 537M in 2023, CRU via STL, 2025). "
        "Germanium metal price $1,294/kg, 2022 (USGS, 2025). Range pairs the low "
        "share with high volume and vice versa. Cost changes use the central share "
        "and hold other costs fixed; they are an accounting identity, not an "
        "estimated price response. Bare fibre (HS 900110) only. Inputs combine "
        "2018 to 2023. With 140 t primary production instead of 173 t use, the "
        f"central share at $3.65 is {100 * s:.1f}%. Source: src/06_analysis_c.py, "
        "analysis_c_theta.csv; sources in analysis_c_theta_sources.csv.")


INDEX = [
    ("fig1_china_exports", "processed panel china_product_month.parquet", "02_clean"),
    ("fig2_event_study", "Analysis A event-study coefficients (both comparisons)", "04_analysis_a"),
    ("fig3_import_shares", "analysis_b_share_timeseries.csv", "05_analysis_b"),
    ("fig4_fibre_placebo", "analysis_c_placebo_timeseries.csv", "06_analysis_c"),
    ("fig5_robustness", "robustness_analysis_a.csv", "07_robustness"),
    ("tab1_baseline", "analysis_a_by_comparison.csv", "04_analysis_a"),
    ("tab2_price_bounds", "analysis_a_price_bounds.csv", "04_analysis_a"),
    ("tab3_abundance", "analysis_a_abundance.csv, analysis_a_abundance_variation.csv", "04_analysis_a"),
    ("tab4_robustness", "robustness_analysis_a.csv", "07_robustness"),
    ("tab5_import_shares", "analysis_b_prepost_shares.csv", "05_analysis_b"),
    ("tab6_china_exports", "analysis_b_china_exports_to_importers.csv", "05_analysis_b"),
    ("tab7_fibre_placebo", "robustness_fibre_placebo.csv", "06_analysis_c, 07_robustness"),
    ("tab8_ge_fibre_cost", "analysis_c_theta.csv, analysis_c_theta_sources.csv", "06_analysis_c"),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    A = _load("04_analysis_a")
    paths = []
    paths += fig1_china_exports()
    paths += fig2_event_study(A)
    paths += fig3_import_shares()
    paths += fig4_fibre_placebo()
    paths += fig5_robustness()
    for f in [tab1_baseline, tab2_price_bounds, tab3_abundance, tab4_robustness,
              tab5_import_shares, tab6_china_exports, tab7_fibre_placebo,
              tab8_ge_fibre_cost]:
        paths += f()
    idx = ["# Thesis figures and tables", "",
           "Generated by `src/08_make_tables_figures.py`. Do not edit by hand; "
           "rerun `run_all.py`.", "",
           "| Item | Built from | Script |", "|---|---|---|"]
    idx += [f"| `{n}` | {src} | `src/{s}.py` |" for n, src, s in INDEX]
    (OUT / "INDEX.md").write_text("\n".join(idx) + "\n")
    print(f"Wrote {len(paths)} files to {OUT}")


if __name__ == "__main__":
    main()
