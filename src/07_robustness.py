"""
07_robustness.py  (Phase 7)

Robustness checks from the PRD, Phase 7. Each one re-runs the baseline
difference-in-differences of Analysis A (treated vs magnesium and indium,
product and month fixed effects, five outcomes) with one thing changed, and
reports the coefficient with its cluster and exact randomization p-values next
to the baseline. Nothing here replaces a main result.

  1. Randomization inference: the baseline row, already reported in Phase 4.
  2. Alternative zero handling: log(1 + x) by OLS. PPML is already a
     co-headline in the baseline.
  3. Excluding the July 2023 rush month.
  4. July 2023 as the event month (anticipation): Post = 1 from July 2023.
  5. Dropping one product at a time (7 runs).
  6. Excluding estimated weights. China's export data have no weights, so this
     applies to the importer-side weight shares and unit values (B and C).
  7. Fibre placebo: the Analysis C comparison against 854442 and 854449,
     pending Prof. Ma's approval.
  8. Staggered timing: when each treated code stopped and resumed.

"Moves" rule, fixed before the checks were run: an estimate moves if its sign
differs from the baseline or its size is less than half or more than double the
baseline. It is a description, not a test.

Run:  python src/07_robustness.py   (after 04, 05 and 06)
"""

from __future__ import annotations

import importlib.util
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import io_utils as io  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load("04_analysis_a")
B = _load("05_analysis_b")
AC = _load("06_analysis_c")

np.random.seed(C.RANDOM_SEED)
TREATED = C.TREATED_HS8
RUSH_YM = int(C.RUSH_MONTH.replace("-", ""))     # 202307
LOG1P = [("log1p_value", "ols"), ("log1p_quantity", "ols")]


# ---------------------------------------------------------------------------
# 1-5: Analysis A specifications
# ---------------------------------------------------------------------------
def _run(data: pd.DataFrame, specs, check: str, detail: str = "") -> list[dict]:
    products = sorted(data["hs8"].unique())
    rows = []
    for outcome, est in specs:
        m = A._fit(data, outcome, est)
        p_ri, nperm = A.ri_pvalue(data, outcome, est, products)
        rows.append(dict(
            check=check, detail=detail, outcome=outcome, estimator=est,
            beta=round(float(m.coef()["treated_post"]), 4),
            se_cluster=round(float(m.se()["treated_post"]), 4),
            p_cluster=round(float(m.pvalue()["treated_post"]), 4),
            p_ri=round(p_ri, 4), n_perm=nperm, N=int(m._N),
            n_products=len(products),
            n_treated=len(set(TREATED) & set(products))))
    return rows


def analysis_a_checks() -> pd.DataFrame:
    d = A.analysis_panel()
    d = d[d["hs8"].isin(TREATED + A.COMPARISONS["both"])].copy()
    d["log1p_value"] = np.log1p(d["value"])
    d["log1p_quantity"] = np.log1p(d["quantity"])
    rows = []
    rows += _run(d, A.SPECS, "baseline", "both comparisons; RI over 35 assignments")
    rows += _run(d, LOG1P, "log1p", "OLS on log(1 + x); keeps zero months")
    rows += _run(d[d["ym"] != RUSH_YM], A.SPECS, "excl_july2023",
                 "July 2023 dropped from the sample")
    alt = d.copy()
    alt["post"] = (alt["ym"] >= RUSH_YM).astype(int)
    alt["treated_post"] = alt["treated"] * alt["post"]
    rows += _run(alt, A.SPECS, "event_july2023", "Post = 1 from July 2023")
    for hs8 in sorted(d["hs8"].unique()):
        metal, group, fam = C.HS8_MAPPING[hs8]
        rows += _run(d[d["hs8"] != hs8], A.SPECS, "drop_one",
                     f"drop {hs8} ({metal}, {fam}, {group})")
    out = pd.DataFrame(rows)

    base = out[out["check"] == "baseline"].set_index(["outcome", "estimator"])["beta"]
    key = list(zip(out["outcome"], out["estimator"]))
    # log1p has no baseline twin; compare it with the log OLS of the same level
    twin = {("log1p_value", "ols"): ("log_value", "ols"),
            ("log1p_quantity", "ols"): ("log_quantity", "ols")}
    b0 = np.array([base[twin.get(k, k)] for k in key])
    out["baseline_beta"] = b0
    out["ratio_to_baseline"] = (out["beta"] / b0).round(2)
    out["moves"] = (np.sign(out["beta"]) != np.sign(b0)) | \
        ~out["ratio_to_baseline"].between(0.5, 2.0)
    out.loc[out["check"] == "baseline", "moves"] = False
    return out


def fmt_a_md(t: pd.DataFrame) -> str:
    t = t.copy()
    t["cell"] = t.apply(lambda r: f"{r['beta']:+.3f} [{r['p_ri']:.3f}]"
                        + (" *" if r["moves"] else ""), axis=1)
    t["row"] = np.where(t["detail"].str.startswith("drop "),
                        t["detail"], t["check"])
    order = list(dict.fromkeys(t["row"]))
    wide = t.pivot(index="row", columns="outcome", values="cell").reindex(order)
    cols = [o for o, _ in A.SPECS] + [o for o, _ in LOG1P]
    wide = wide[[c for c in cols if c in wide.columns]].fillna("")
    perms = t.groupby("row")["n_perm"].first().reindex(order)
    wide.insert(0, "RI assignments", perms.values)
    moved = t[t["moves"]]
    return "\n".join([
        "### Robustness of the baseline DiD (Analysis A)",
        "",
        "Coefficient on Treated x Post, exact randomization p-value in brackets. "
        "All runs use both comparison metals, product and month fixed effects, "
        "cluster-robust errors by product (in the CSV). Value and quantity "
        "columns are OLS on logs (zeros dropped), PPML on levels (`value`, "
        "`quantity`) or OLS on log(1 + x) (`log1p_*`). `*` marks an estimate "
        "that moves: sign differs from the baseline, or size is under half or "
        "over double. log(1 + x) is compared with the log OLS of the same level.",
        "",
        "log(1 + x) depends on units (USD, kg): a zero month counts as log 1 = 0, "
        "so the coefficient mixes the extensive and intensive margins and is "
        "not a percentage effect.",
        "",
        wide.reset_index().to_markdown(index=False),
        "",
        f"Estimates that move: {len(moved)} of {int((t['check'] != 'baseline').sum())}.",
        ""])


# ---------------------------------------------------------------------------
# 6: estimated weights (importer side)
# ---------------------------------------------------------------------------
def estimated_weight_checks() -> pd.DataFrame:
    panel = pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")
    metals = panel[panel["hs6"].isin(B.PRODUCTS)].copy()
    fibre = panel[panel["hs6"].isin(AC.PRODUCTS)].copy()

    ws = pd.concat([AC.weight_shares(metals), AC.weight_shares(fibre)])
    uv_m = B.importer_unit_values(metals)
    uv_m = uv_m[uv_m["partner"] == "world"][
        ["reporterISO", "hs6", "pct_change", "pct_change_excl_est"]]
    pp = AC.prepost(fibre)
    uv_f = pd.DataFrame({
        "reporterISO": pp["reporterISO"], "hs6": pp["hs6"],
        "pct_change": 100 * (pp["world_uv_post"] / pp["world_uv_pre"] - 1),
        "pct_change_excl_est": 100 * (pp["world_uv_excl_est_post"]
                                      / pp["world_uv_excl_est_pre"] - 1)})
    uv = pd.concat([uv_m, uv_f]).rename(columns={
        "pct_change": "world_uv_pct_change",
        "pct_change_excl_est": "world_uv_pct_change_excl_est"})
    out = ws.merge(uv, on=["reporterISO", "hs6"])
    out["analysis"] = np.where(out["hs6"].isin(AC.PRODUCTS), "C", "B")
    first = ["analysis", "hs6", "reporterISO"]
    out = out[first + [c for c in out.columns if c not in first]]
    return out.sort_values(first).round(2).reset_index(drop=True)


def fmt_weights_md(w: pd.DataFrame) -> str:
    return "\n".join([
        "### Excluding estimated weights (Analyses B and C)",
        "",
        "China's export data (Analysis A) have no weights, so this check only "
        "applies to the importer side. Weight shares: change in China's share "
        "of import weight, pre to post, percentage points, on usable months "
        "(`io.weight_months`), then again without months where the world or "
        "China weight is flagged estimated. Unit values: percentage change in "
        "the world (W00) import unit value, all rows and without estimated "
        "rows. Value shares do not use weights and are unaffected. A blank "
        "means no month is left once estimated weights are removed.",
        "",
        w.to_markdown(index=False),
        ""])


# ---------------------------------------------------------------------------
# 7: fibre placebo (pending Prof. Ma's approval)
# ---------------------------------------------------------------------------
def fibre_placebo() -> pd.DataFrame:
    panel = pd.read_parquet(C.DATA_PROCESSED / "importer_panel.parquet")
    both = panel[panel["hs6"].isin([*AC.PRODUCTS, *AC.PLACEBOS])].copy()
    cmp = AC.placebo_comparison(both)
    return cmp[["reporterISO", "group", "hs6", "share_value_pre", "share_value_post",
                "d_share_pp", "d_share_vs_last12_pp", "stands_out"]].round(4)


def fmt_placebo_md(t: pd.DataFrame) -> str:
    fib = t[t["group"] == "fibre"]
    return "\n".join([
        "### Fibre placebo (Analysis C, pending Prof. Ma's approval)",
        "",
        "Placebos 854442 and 854449 (insulated conductors up to 1000 V, no "
        "germanium), pre-specified on 2026-11-02. A fibre code stands out for "
        "an importer only if its change in China's value share (pp) is larger "
        "in absolute size than that of both placebos. Descriptive, no test.",
        "",
        f"Fibre pairs that stand out: {int(fib['stands_out'].sum())} of {len(fib)}.",
        "",
        t.to_markdown(index=False),
        ""])


# ---------------------------------------------------------------------------
# 8: staggered timing
# ---------------------------------------------------------------------------
def staggered_timing() -> pd.DataFrame:
    d = A.analysis_panel()
    rows = []
    for hs8 in sorted(d["hs8"].unique()):
        g = d[d["hs8"] == hs8].set_index("ym")["value"]
        post = g[g.index >= io.EVENT_YM]
        resumed = post[post > 0]
        metal, group, fam = C.HS8_MAPPING[hs8]
        rows.append(dict(
            hs8=hs8, metal=metal, form=fam, group=group,
            legal_start=C.EFFECTIVE_DATE if group == "treated" else "",
            value_jun2023=g.get(202306), value_jul2023=g.get(202307),
            value_aug2023=g.get(202308),
            first_positive_month_from_aug2023=int(resumed.index.min()) if len(resumed) else None,
            zero_months_post=int((post == 0).sum())))
    return pd.DataFrame(rows)


def fmt_timing_md(t: pd.DataFrame) -> str:
    tr = t[t["group"] == "treated"]
    same_start = tr["legal_start"].nunique() == 1
    all_zero = (tr["value_aug2023"] == 0).all()
    return "\n".join([
        "### Staggered timing",
        "",
        f"All four treated codes have the same legal start, {C.EFFECTIVE_DATE} "
        "(MOFCOM & GACC Announcement No. 23 of 2023), so there is one event "
        "date and no staggered-adoption problem for the DiD. "
        + ("All four record zero exports in August 2023. " if all_zero else "")
        + "Resumption is staggered: the month each code first exports again "
        "differs, which is a response to licensing, not a different treatment "
        "date. It shows up in the event study, not in the timing of Post.",
        "",
        f"Same legal start for every treated code: {same_start}.",
        "",
        t.to_markdown(index=False),
        ""])


# ---------------------------------------------------------------------------
def main() -> None:
    C.OUT_TABLES.mkdir(parents=True, exist_ok=True)
    a = analysis_a_checks()
    a.to_csv(C.OUT_TABLES / "robustness_analysis_a.csv", index=False)
    w = estimated_weight_checks()
    w.to_csv(C.OUT_TABLES / "robustness_estimated_weights.csv", index=False)
    pl = fibre_placebo()
    pl.to_csv(C.OUT_TABLES / "robustness_fibre_placebo.csv", index=False)
    tm = staggered_timing()
    tm.to_csv(C.OUT_TABLES / "robustness_staggered_timing.csv", index=False)

    md = "\n".join(["# Robustness checks (Phase 7)", "",
                    "Generated by `src/07_robustness.py`. CSVs alongside.", "",
                    fmt_a_md(a), fmt_weights_md(w), fmt_placebo_md(pl),
                    fmt_timing_md(tm)])
    (C.OUT_TABLES / "robustness.md").write_text(md)
    print(fmt_a_md(a))
    print(fmt_timing_md(tm))
    print("Wrote robustness_*.csv and robustness.md")


if __name__ == "__main__":
    main()
