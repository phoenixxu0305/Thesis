"""
04_analysis_a.py  (Phase 4, main analysis)

Event study and difference-in-differences of China's HS8 exports, controlled
gallium and germanium codes against comparison metals (magnesium, indium).

Why two estimators. The controlled codes fall to exactly zero in the months
right after August 2023 (verified in Phase 2). The log specification in the PRD
drops those zero months, so on its own it misses the central fact of the episode.
We therefore report the log OLS model the PRD specifies AND a Poisson (PPML)
model on levels, which keeps the zeros. PPML is treated as a co-headline, not a
footnote.

Inference. There are only seven products, so cluster-robust standard errors are
unreliable. We report them, but lean on randomization inference: we re-assign the
"treated" label to every possible set of four of the seven products (C(7,4) = 35
assignments, enumerated exactly) and compare the observed coefficient with that
null distribution. This is exact and needs no large-sample assumption.

Specifications (PRD Phase 4):
  1. Baseline DiD:  Y_pt = b (Treated_p x Post_t) + a_p + g_t + e_pt
  2. Event study:   Y_pt = sum_k b_k (Treated_p x Month_k) + a_p + g_t + e_pt
                    reference month June 2023 (k = -2), before the July rush.
  3. Destination:   product x destination x month, a_pd + g_dt (more controls).

Run:  python src/04_analysis_a.py
"""

from __future__ import annotations

import sys
import warnings
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pyfixest as pf  # noqa: E402

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import io_utils as io  # noqa: E402

np.random.seed(C.RANDOM_SEED)
REF_MONTH = int(C.EVENT_STUDY_REF_MONTH.replace("-", ""))  # 202306
COMPARISONS = {
    "magnesium": ["81041100"],
    "indium": ["81129230", "81129930"],
    "both": ["81041100", "81129230", "81129930"],
}
TREATED = C.TREATED_HS8


# ---------------------------------------------------------------------------
def analysis_panel() -> pd.DataFrame:
    d = pd.read_parquet(C.DATA_PROCESSED / "china_product_month.parquet")
    d = d[d["group"] != "exclude"].copy()           # drop germanium oxide
    d["treated_post"] = d["treated"] * d["post"]
    return d


def _fit(data, outcome, estimator, rhs="treated_post",
         fe="hs8 + ym", cluster="hs8"):
    formula = f"{outcome} ~ {rhs} | {fe}"
    if estimator == "ols":
        return pf.feols(formula, data=data, vcov={"CRV1": cluster})
    return pf.fepois(formula, data=data, vcov={"CRV1": cluster})


def _pct(beta: float) -> float:
    return 100 * (np.exp(beta) - 1)


# ---------------------------------------------------------------------------
# Randomization inference: reassign the treated label across products.
# ---------------------------------------------------------------------------
def ri_pvalue(data, outcome, estimator, products, n_treated=4) -> tuple[float, int]:
    treated_set = frozenset(TREATED)
    obs_beta = None
    betas = []
    for combo in combinations(sorted(products), n_treated):
        d = data.copy()
        d["t"] = d["hs8"].isin(combo).astype(int)
        d["tp"] = d["t"] * d["post"]
        try:
            m = _fit(d, outcome, estimator, rhs="tp")
            b = float(m.coef()["tp"])
        except Exception:
            b = np.nan
        betas.append(b)
        if frozenset(combo) == treated_set:
            obs_beta = b
    betas = np.array([b for b in betas if np.isfinite(b)])
    if obs_beta is None or not np.isfinite(obs_beta) or len(betas) == 0:
        return np.nan, len(betas)
    p = float(np.mean(np.abs(betas) >= abs(obs_beta) - 1e-12))
    return p, len(betas)


# ---------------------------------------------------------------------------
# 1 + 2 baseline DiD
# ---------------------------------------------------------------------------
def run_baseline(d: pd.DataFrame) -> pd.DataFrame:
    specs = [("log_value", "ols"), ("log_quantity", "ols"),
             ("log_unit_value", "ols"), ("value", "ppml"), ("quantity", "ppml")]
    rows = []
    for comp_name, comp_codes in COMPARISONS.items():
        sub = d[d["hs8"].isin(TREATED + comp_codes)].copy()
        products = sorted(sub["hs8"].unique())
        for outcome, est in specs:
            try:
                m = _fit(sub, outcome, est)
                beta = float(m.coef()["treated_post"])
                se = float(m.se()["treated_post"])
                pcl = float(m.pvalue()["treated_post"])
                nobs = int(m._N)
            except Exception as e:  # pragma: no cover
                rows.append(dict(comparison=comp_name, outcome=outcome,
                                 estimator=est, note=f"failed: {e}"))
                continue
            # RI only on the full comparison set (35 permutations) for the headline
            if comp_name == "both":
                p_ri, nperm = ri_pvalue(sub, outcome, est, products)
            else:
                p_ri, nperm = (np.nan, len(list(combinations(products, 4))))
            rows.append(dict(
                comparison=comp_name, outcome=outcome, estimator=est,
                beta=round(beta, 4), se_cluster=round(se, 4),
                p_cluster=round(pcl, 4),
                p_ri=round(p_ri, 4) if np.isfinite(p_ri) else np.nan,
                pct_effect=round(_pct(beta), 1),
                N=nobs, n_products=len(products), n_perm=nperm))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3 destination version
# ---------------------------------------------------------------------------
def build_balanced_destination() -> pd.DataFrame:
    """Balance over (hs8, iso3) pairs that ever trade, filling zeros, so the
    destination PPML captures the extensive-margin collapse while the
    destination-by-month fixed effects absorb local demand. OLS-log still drops
    the zeros (intensive margin)."""
    dd = pd.read_parquet(C.DATA_PROCESSED / "china_product_dest_month.parquet")
    dd = dd[dd["group"] != "exclude"].copy()
    months = [p.year * 100 + p.month
              for p in pd.period_range(C.SAMPLE_START, C.SAMPLE_END, freq="M")]
    pairs = dd[["hs8", "iso3"]].drop_duplicates()
    grid = pairs.merge(pd.DataFrame({"ym": months}), how="cross")
    bal = grid.merge(dd[["hs8", "iso3", "ym", "value", "quantity"]],
                     on=["hs8", "iso3", "ym"], how="left")
    bal[["value", "quantity"]] = bal[["value", "quantity"]].fillna(0)
    bal["treated"] = bal["hs8"].isin(TREATED).astype(int)
    bal["post"] = (bal["ym"] >= io.EVENT_YM).astype(int)
    bal["treated_post"] = bal["treated"] * bal["post"]
    bal["log_value"] = np.where(bal["value"] > 0, np.log(bal["value"].where(bal["value"] > 0)), np.nan)
    bal["log_quantity"] = np.where(bal["quantity"] > 0, np.log(bal["quantity"].where(bal["quantity"] > 0)), np.nan)
    uv = np.where(bal["quantity"] > 0, bal["value"] / bal["quantity"], np.nan)
    bal["log_unit_value"] = np.where(uv > 0, np.log(uv), np.nan)
    return bal


def run_destination() -> pd.DataFrame:
    dd = build_balanced_destination()
    rows = []
    for outcome, est in [("log_value", "ols"), ("log_quantity", "ols"),
                         ("log_unit_value", "ols"), ("value", "ppml"),
                         ("quantity", "ppml")]:
        try:
            m = _fit(dd, outcome, est, fe="hs8^iso3 + iso3^ym", cluster="hs8")
            rows.append(dict(
                outcome=outcome, estimator=est,
                beta=round(float(m.coef()["treated_post"]), 4),
                se_cluster=round(float(m.se()["treated_post"]), 4),
                p_cluster=round(float(m.pvalue()["treated_post"]), 4),
                pct_effect=round(_pct(float(m.coef()["treated_post"])), 1),
                N=int(m._N)))
        except Exception as e:  # pragma: no cover
            rows.append(dict(outcome=outcome, estimator=est, note=f"failed: {e}"))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Event study (figures)
# ---------------------------------------------------------------------------
def _event_coefs(data, outcome, estimator):
    m = _fit(data, outcome, estimator,
             rhs=f"i(ym, treated, ref={REF_MONTH})")
    cf, se = m.coef(), m.se()
    try:
        ci = m.confint()
        lo, hi = ci.iloc[:, 0], ci.iloc[:, 1]
    except Exception:
        lo, hi = cf - 1.96 * se, cf + 1.96 * se
    recs = []
    for term in cf.index:
        if "ym::" not in term:
            continue
        ym = int(term.split("ym::")[1].split(":")[0])
        recs.append(dict(ym=ym, beta=cf[term], lo=lo[term], hi=hi[term]))
    out = pd.DataFrame(recs).sort_values("ym")
    # add reference month at 0
    out = pd.concat([out, pd.DataFrame([dict(ym=REF_MONTH, beta=0, lo=0, hi=0)])])
    out = out.sort_values("ym")
    out["date"] = pd.to_datetime(out["ym"].astype(str), format="%Y%m")
    return out


def event_study_figures(d: pd.DataFrame) -> list[Path]:
    sub = d[d["hs8"].isin(TREATED + COMPARISONS["both"])].copy()
    panels = [
        ("value", "ppml", "PPML, export value (levels, keeps zeros)"),
        ("quantity", "ppml", "PPML, export quantity (levels, keeps zeros)"),
        ("log_value", "ols", "OLS, log export value (zeros dropped)"),
        ("log_unit_value", "ols", "OLS, log unit value (price proxy)"),
    ]
    paths = []
    event = pd.Timestamp(C.EFFECTIVE_DATE)
    rush = pd.Timestamp(C.RUSH_MONTH + "-01")
    for outcome, est, title in panels:
        try:
            co = _event_coefs(sub, outcome, est)
        except Exception as e:
            print(f"  event study {outcome}/{est} failed: {e}")
            continue
        # PPML can diverge where all treated are zero in a month (separation);
        # clip the display so one boundary point does not hide the pattern.
        if est == "ppml":
            co = co[co["beta"].between(-6, 6)]
        fig, ax = plt.subplots(figsize=(11, 5))
        ax.axhline(0, color="k", lw=.6)
        ax.axvline(event, color="k", ls="--", lw=1)
        ax.axvline(rush, color="grey", ls=":", lw=1)
        ax.fill_between(co["date"], co["lo"], co["hi"], alpha=.2, color="C0")
        ax.plot(co["date"], co["beta"], marker="o", ms=4, color="C0")
        ax.set_title(f"Event study: treated (Ga, Ge) vs comparison metals\n{title}")
        ax.set_ylabel("coefficient (treated x month), ref = June 2023")
        ax.set_xlabel("month")
        ax.annotate("controls\neffective", (event, ax.get_ylim()[1]),
                    fontsize=8, ha="center", va="top")
        fig.tight_layout()
        p = C.OUT_FIGURES / f"04_es_{outcome}_{est}.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


# ---------------------------------------------------------------------------
def fmt_baseline_md(base: pd.DataFrame) -> str:
    main = base[base["comparison"] == "both"].copy()
    main["effect"] = main.apply(
        lambda r: f"{r['beta']:+.3f} ({r['se_cluster']:.3f})", axis=1)
    show = main[["outcome", "estimator", "effect", "pct_effect",
                 "p_cluster", "p_ri", "N", "n_products"]]
    lines = ["### Baseline DiD, treated vs all comparison metals (magnesium + indium)",
             "",
             "Coefficient on Treated x Post, with cluster-robust SE (by product) "
             "in parentheses. `pct_effect` = 100*(exp(beta)-1). `p_ri` is the "
             "exact randomization-inference p-value over C(7,4)=35 treated-label "
             "reassignments.",
             "",
             show.to_markdown(index=False),
             "",
             "Comparison-group variants (magnesium only, indium only) are in "
             "`analysis_a_baseline.csv`.",
             ""]
    return "\n".join(lines)


def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)
    C.OUT_FIGURES.mkdir(parents=True, exist_ok=True)
    d = analysis_panel()
    print(f"Analysis panel: {len(d)} obs, {d['hs8'].nunique()} products "
          f"({d['treated'].sum() // 47 if True else ''} ...)")

    base = run_baseline(d)
    base.to_csv(C.OUT_TABLES / "analysis_a_baseline.csv", index=False)
    (C.OUT_TABLES / "analysis_a_baseline.md").write_text(fmt_baseline_md(base))

    dest = run_destination()
    dest.to_csv(C.OUT_TABLES / "analysis_a_destination.csv", index=False)
    (C.OUT_TABLES / "analysis_a_destination.md").write_text(
        "### Destination version (product x destination x month, a_pd + g_dt)\n\n"
        "Balanced over (product, destination) pairs that ever trade, with zeros "
        "filled, so the PPML rows capture the extensive-margin collapse while "
        "destination-by-month fixed effects absorb local demand. Identification "
        "comes from destinations that trade both treated and comparison products "
        "in the same month, which is a thin slice, so treat this as a controlled "
        "cross-check of the product-month result, not a more precise estimate.\n\n"
        + dest.to_markdown(index=False) + "\n")

    figs = event_study_figures(d)

    print("\nBaseline (both comparisons):")
    print(base[base.comparison == "both"][
        ["outcome", "estimator", "beta", "se_cluster", "p_cluster", "p_ri",
         "pct_effect", "N"]].to_string(index=False))
    print("\nDestination:")
    print(dest.to_string(index=False))
    print("\nWrote tables to output/tables/ and "
          f"{len(figs)} event-study figures to output/figures/")


if __name__ == "__main__":
    main()
