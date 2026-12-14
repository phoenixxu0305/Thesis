"""
Phase 8 thesis figures and tables: every indexed item exists, the numbers in
the tables match the CSVs they come from, and the LaTeX is well formed.
Run:  pytest -q
"""
import re

import pandas as pd
import pytest

import config as C

OUT = C.OUTPUT / "thesis"
FIGS = ["fig1_china_exports", "fig2_event_study", "fig3_import_shares",
        "fig4_fibre_placebo", "fig5_robustness"]
TABS = ["tab1_baseline", "tab2_price_bounds", "tab3_abundance", "tab4_robustness",
        "tab5_import_shares", "tab6_china_exports", "tab7_fibre_placebo",
        "tab8_ge_fibre_cost"]


@pytest.mark.parametrize("name", FIGS)
def test_figures_exist(name):
    for ext in ["png", "pdf"]:
        p = OUT / f"{name}.{ext}"
        assert p.exists() and p.stat().st_size > 10_000


@pytest.mark.parametrize("name", TABS)
def test_tables_exist_and_latex_is_well_formed(name):
    md, tex = (OUT / f"{name}.md").read_text(), (OUT / f"{name}.tex").read_text()
    assert "Source: src/" in md
    assert tex.count(r"\begin{") == tex.count(r"\end{")
    body = "\n".join(l for l in tex.splitlines() if not l.startswith(r"\label"))
    # & separates columns, so only %, _ and # must always be escaped
    assert not re.search(r"(?<!\\)[%_#]", body.replace(r"\\", "")), "unescaped character"


def test_index_lists_every_item():
    idx = (OUT / "INDEX.md").read_text()
    for n in FIGS + TABS:
        assert f"`{n}`" in idx


def test_table1_matches_source():
    src = pd.read_csv(C.OUT_TABLES / "analysis_a_by_comparison.csv")
    md = (OUT / "tab1_baseline.md").read_text().replace("−", "-")
    for r in src.itertuples():
        assert f"{r.beta:+.3f} ({r.se_cluster:.3f}) [{r.p_ri:.3f}]" in md


def test_table4_matches_source():
    src = pd.read_csv(C.OUT_TABLES / "robustness_analysis_a.csv")
    md = (OUT / "tab4_robustness.md").read_text().replace("−", "-")
    for r in src.itertuples():
        assert f"{r.beta:+.3f} [{r.p_ri:.3f}]" in md


def test_table6_us_stop():
    md = (OUT / "tab6_china_exports.md").read_text()
    us = [l for l in md.splitlines() if l.startswith("| United States")][0]
    assert "0 of 16" in us and "-100" in us
