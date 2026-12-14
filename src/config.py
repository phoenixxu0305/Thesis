"""
config.py
Central configuration for the gallium and germanium thesis.

Everything downstream imports from here: paths, the sample window, the event
date, the HS code lists, and the raw file map. Nothing here does analysis. The
goal is that any specification choice lives in exactly one place.

The runnable entry point is ``src/00_config.py``, which imports this module and
prints a summary (``python src/00_config.py``). The constants live here rather
than in ``00_config.py`` only because a module name cannot start with a digit,
so ``import 00_config`` is not valid Python while ``from config import ...`` is.
"""

from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
# Resolve the repo root from this file's location so the project is portable.
ROOT = Path(__file__).resolve().parents[1]

DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "output"
OUT_TABLES = OUTPUT / "tables"
OUT_FIGURES = OUTPUT / "figures"
OUT_LOGS = OUTPUT / "logs"
DOCS = ROOT / "docs"

# ---------------------------------------------------------------------------
# Sample window and event timing
# ---------------------------------------------------------------------------
# Thesis window: January 2021 to November 2024 (47 months). It deliberately
# ends before the December 2024 US ban and the February 2025 controls so that
# one clean policy event is being measured.
SAMPLE_START = "2021-01"      # first month kept
SAMPLE_END = "2024-11"        # last month kept (inclusive)

# The controls were announced on 3 July 2023 and took effect on 1 August 2023
# (MOFCOM & GACC Announcement No. 23 of 2023; Deloitte China, 2023). August
# 2023 is the first post-treatment month.
ANNOUNCEMENT_DATE = "2023-07-03"
EFFECTIVE_DATE = "2023-08-01"
EVENT_MONTH = "2023-08"       # first post month; event time k = 0 here

# Pre period: 2021-01 to 2023-07 (31 months). Post: 2023-08 to 2024-11 (16).
PRE_END = "2023-07"
POST_START = "2023-08"

# Months in each period. Totals over these periods are not comparable; divide
# by these before comparing levels.
PERIOD_MONTHS = {"pre": 31, "post": 16}

# Reference month for the event-study plots. The PRD suggests June 2023, just
# before the July 2023 export rush. NOT yet confirmed by Phoenix -> see the
# open question logged in docs/decisions.md.
EVENT_STUDY_REF_MONTH = "2023-06"  # TODO: confirm with Phoenix

# The July 2023 rush month, shown as a feature rather than hidden.
RUSH_MONTH = "2023-07"

# ---------------------------------------------------------------------------
# Reproducibility
# ---------------------------------------------------------------------------
RANDOM_SEED = 20231101  # fixed seed for randomization inference / bootstraps

# ---------------------------------------------------------------------------
# China HS8 export codes (treated and comparison)
# ---------------------------------------------------------------------------
# Source: Thesis proposal (FINAL), section 4.1, which transcribes MOFCOM & GACC
# Announcement No. 23 of 2023 via the Deloitte China (2023) code table. The
# proposal is authoritative per the PRD. Germanium oxides (HS 28256000) are
# excluded in the proposal because that line is mostly zirconium dioxide.
#
# The PRD says the China export extract contains 8 HS8 codes. The proposal
# lists 7 (treated + comparison). The 8th code, confirmed from the delivered
# export file on 2026-11-01, is germanium oxide (28256000), which the proposal
# explicitly excludes (the line is mostly zirconium dioxide, ~$7/kg). It is
# mapped to group "exclude" and dropped from the analysis panels.
HS8_MAPPING = {
    # hs8:        (metal,              group,                  flow_family)
    "81129210": ("germanium",          "treated",              "unwrought"),
    "81129290": ("gallium",            "treated",              "unwrought"),
    "81129910": ("germanium",          "treated",              "wrought"),
    "81129990": ("gallium",            "treated",              "wrought"),
    "81041100": ("magnesium",          "comparison_main",      "unwrought"),
    "81129230": ("indium",             "comparison_secondary", "unwrought"),
    "81129930": ("indium",             "comparison_secondary", "wrought"),
    "28256000": ("germanium_oxide",    "exclude",              "oxide"),
}

EXCLUDE_HS8 = [c for c, v in HS8_MAPPING.items() if v[1] == "exclude"]

# ---------------------------------------------------------------------------
# Metal characteristics: China's share of world production, 2022 (USGS)
# ---------------------------------------------------------------------------
# Used for the Abundance x Post control in Analysis A and written out by
# src/03_mapping.py to output/tables/metal_characteristics.csv. Every number
# must be transcribed from the named USGS page. None means not available: the
# row is marked TODO and the abundance regressions do not run. Transcribed on
# 2026-11-04 from PDFs Phoenix supplied. Do not fill any value from memory.
# World totals are rounded by USGS to three significant digits (two for
# germanium). Germanium is 2020, the latest year USGS reports; the rest are 2022.
METAL_CHARACTERISTICS = {
    "germanium": dict(
        year=2020,
        table="Table 1, Salient germanium statistics, World refinery production "
              "(estimated), 2020",
        unit="kg", china_production=95_000, world_production=140_000,
        page="p. 30.6",
        source="Tolcin, A. C. (2025). Germanium. In 2022 minerals yearbook "
               "(advance release, pp. 30.1-30.8). U.S. Geological Survey.",
        reserves_note="Not reported: 'data were generally not available on the "
                      "reserves of these deposits' (Mineral commodity summaries "
                      "2024, p. 81).",
        note="YEAR IS 2020, not 2022: 2021 and 2022 are NA in Table 1, and p. 30.3 "
             "says 2022 data 'were not available to make reliable estimates'. "
             "Both figures are estimates rounded to two significant digits. "
             "'Other' excludes U.S. production."),
    "gallium": dict(
        year=2022,
        table="World Production and Reserves, primary production, 2022",
        unit="kg", china_production=600_000, world_production=610_000, page="p. 75",
        source="Jaskula, B. W. (2024). Gallium. In Mineral commodity summaries "
               "2024 (pp. 74-75). U.S. Geological Survey.",
        reserves_note="Not reported: 'Quantitative estimates of reserves were "
                      "not available' (p. 75).",
        note="Primary low-purity gallium. World total is 'World total "
             "(rounded)'. Text on p. 75: 'China accounted for 98% of worldwide "
             "primary low-purity gallium production.'"),
    "magnesium": dict(
        year=2022,
        table="Table 8, Magnesium: primary world production, 2022",
        unit="metric tons", china_production=933_300, world_production=1_050_000,
        page="p. 45.10",
        source="Bray, E. L. (2025). Magnesium. In 2022 minerals yearbook "
               "(advance release, pp. 45.1-45.10). U.S. Geological Survey.",
        reserves_note="Not reported for magnesium metal (per Phoenix). The "
                      "supplied Minerals Yearbook chapter has no reserves section.",
        note="United States withheld (W) and not included in the total. Text on "
             "p. 45.3: China 'accounted for 89% of world production (excluding "
             "production in the United States)'."),
    "indium": dict(
        year=2022,
        table="Table 3, Indium: world refinery production, 2022",
        unit="kg", china_production=670_000, world_production=999_000,
        page="p. 35.6",
        source="Stewart, A. A. (2025). Indium. In 2022 minerals yearbook "
               "(advance release, pp. 35.1-35.6). U.S. Geological Survey.",
        reserves_note="Not reported (per Phoenix). The supplied Minerals "
                      "Yearbook chapter has no reserves section.",
        note="Refinery production. China's 2022 figure is marked estimated (e). "
             "Text on p. 35.2: 670 t, '67% of global primary refined production'."),
}

# Sensitivity run only, never the main abundance measure. Secondary source: the
# USITC briefing itself cites news reports (Al Jazeera; Reuters, July 2023).
ABUNDANCE_SENSITIVITY = dict(
    metal="germanium", share=0.60, year=2022,
    source="Blackwood, M., & DeFilippo, C. (2024, March). Germanium and "
           "gallium: U.S. trade and Chinese export controls (Executive "
           "Briefings on Trade). U.S. International Trade Commission. p. 1: "
           "'around 60 percent' of world germanium in 2022.")

# ---------------------------------------------------------------------------
# Germanium share of bare optical fibre cost (theta), Analysis C
# ---------------------------------------------------------------------------
# theta = (Ge use x fibre share of Ge use / world fibre-km) x Ge price / fibre
# price per fibre-km. Computed in src/06_analysis_c.py from these inputs, never
# typed in. Low theta = low fibre share and high volume; high = the reverse;
# central = midpoints. Order-of-magnitude estimate combining 2018 to 2023
# inputs. Applies to bare fibre (HS 900110), not cable (854470). Quotes checked
# against the sources on 2026-12-14; `verified` False means the figure is quoted
# correctly but the source itself has a gap (no date, no underlying source).
BRGM_GE = ("Picault, M., Pujol, E., Lai, F., Jegard, T., Hidalgo, V., & "
           "Boubault, A. (2023, December). Germanium (Ge): Fiche de criticite "
           "[Fiche substance]. BRGM, OFREMI. Retrieved December 14, 2026, from "
           "https://mineralinfo.fr/sites/default/files/2025-06/"
           "Fiche_Ge_2023_publique_TA.pdf")
THETA_INPUTS = {
    # World germanium use, tonnes. Base: consumption 2020, primary + secondary.
    "ge_use_t": dict(
        value=173.0, verified=False, source=BRGM_GE,
        where="Section '1 - Usages et consommation (1/3)' (no page numbers): "
              "'Consommation estimee en 2020 : 173 t Ge (primaire + secondaire)'",
        note="The fiche does not say which of its references gives 173 t."),
    # Sensitivity only: primary refinery production 2020 (excludes recycling).
    "ge_production_t": dict(
        value=140.0, verified=True,
        source="Tolcin, A. C. (2025, July). Germanium. In 2022 minerals yearbook "
               "(advance release). U.S. Geological Survey.",
        where="Table 1, p. 30.6, World refinery production, 2020 (estimated)",
        note="Production, not use; same USGS series as the abundance control."),
    # Optical fibre share of germanium use.
    "fibre_share_low": dict(
        value=0.23, verified=False,
        source="SCRREEN3. (n.d.). Germanium factsheet. "
               "https://scrreen3.flexx.camp/factsheet-687",
        where="Figure 9, 'Global use and/or end use sectors of Germanium "
              "(2020)': 'Optical fibers and satellite solar cells account to "
              "23% and 12%, respectively.'",
        note="Page undated, marked 'This is a temporary version'; no source "
             "given for Figure 9."),
    "fibre_share_high": dict(
        value=0.33, verified=False, source=BRGM_GE,
        where="Section '1 - Usages et consommation (1/3)', chart 'Repartition "
              "des usages de germanium par filiere en 2019': fibres optiques 33%",
        note="Chart sources: Merchant Research (2022) and StrategyR (2022), "
             "paid market reports."),
    # World optical fibre demand, million fibre-km (installed cable demand used
    # as a stand-in for production).
    "fibre_km_low_m": dict(
        value=480.0, verified=True,
        source="Finch, M. (2020, January 23). Optical fibre and cable industry "
               "review. CRU Group. https://www.crugroup.com/en/communities/"
               "thought-leadership/2020/optical-fibre-and-cable-industry-review/",
        where="'The quantity installed in 2018 exceeded 500 million fibre-km for "
              "the first time but then decreased below 480 million in 2019.'",
        note="2019; 'below 480 million', so 480 is an upper rounding."),
    "fibre_km_high_m": dict(
        value=537.0, verified=True,
        source="STL. (2025, November 6). Earnings presentation Q2 FY26, slide 12, "
               "'OFC Demand (Mn Fkm)'. Source line: CRU TCMO August 2025, STL "
               "Analysis. https://stl.tech/wp-content/uploads/2025/11/"
               "Earnings-call_Presentation-Q2_FY26.pdf",
        where="Slide 12, world total 2023 = 537 (2024 = 524; 604 is the 2028 "
              "forecast)",
        note="Read from the slide's text layer on 2026-12-14."),
    # Germanium metal price, US$ per kg, 2022 annual average.
    "ge_price_usd_kg": dict(
        value=1294.0, verified=True,
        source="Tolcin, A. C. (2025, July). Germanium. In 2022 minerals yearbook "
               "(advance release). U.S. Geological Survey.",
        where="Table 3, p. 30.8, germanium metal, 2022, min. 99.999%, CIF Europe",
        note="Metal price. Fibre makers buy GeCl4, likely dearer per kg of Ge, so "
             "theta is probably understated."),
    # Bare fibre price, US$ per fibre-km.
    "fibre_price_usd_fkm": dict(
        value=3.65, verified=True,
        source="Wang, C. (2023, July 5). China Mobile tender awards released "
               "within a month since the announcement. CRU Group. "
               "https://www.crugroup.com/en/communities/thought-leadership/2023/"
               "china-mobile-tender-awards-released-within-a-month-since-the-"
               "announcement/",
        where="'an implied fibre price in the region of RMB29.20 /F-km including "
              "VAT, or $3.65 /F-km excluding VAT'",
        note="China, mid-2023, implied from cable tenders; prices were at "
             "multiyear lows (Patidar, CRU, 2026)."),
    "fibre_price_alt_usd_fkm": dict(
        value=4.50, verified=True,
        source="Finch, M. (2022, October 4). Bare fibre prices: recent trends and "
               "CRU's outlook. CRU Group. https://www.crugroup.com/en/communities/"
               "thought-leadership/2022/bare-fibre-prices-recent-trends-and-cru-s-"
               "outlook/",
        where="'Chinese and European G652.D bare fibre prices reached $4.50/ F-km "
              "and $6.30/ F-Km' (July; year 2022 inferred from the article date)",
        note="A more typical, pre-slump Chinese price."),
}
GE_PRICE_RISES = [0.25, 0.50, 1.00]   # for the implied fibre cost table

TREATED_HS8 = [c for c, v in HS8_MAPPING.items() if v[1] == "treated"]
COMPARISON_HS8 = [c for c, v in HS8_MAPPING.items() if v[1].startswith("comparison")]

# ---------------------------------------------------------------------------
# Comtrade importer files (HS6 bundles) — Analyses B and C
# ---------------------------------------------------------------------------
# These are importers' imports (flow = Import), four reporters, monthly. The
# HS6 codes bundle several metals, so they are a cross-check for the metals
# work and the main source for the fibre check.
REPORTERS = ["DEU", "JPN", "KOR", "USA"]
WORLD_PARTNER = "W00"   # Comtrade code for the world total
CHINA_PARTNER = "CHN"

# key -> (hs6 code, human label, role)
COMTRADE_PRODUCTS = {
    "unwrought_gage": ("811292", "Unwrought Ga, Ge, In, Nb, V", "treated_bundle"),
    "wrought_gage":   ("811299", "Articles of Ga, Ge, In, Nb, V", "treated_bundle"),
    "magnesium":      ("810411", "Unwrought magnesium", "comparison"),
    "fibre_cable":    ("854470", "Insulated conductors / optical fibre cable", "fibre"),
    "optical_fibre":  ("900110", "Optical fibres and bundles", "fibre"),
    # Analysis C placebo, pending Prof. Ma's approval (docs/decisions.md).
    "placebo_with_connectors": ("854442", "Insulated conductors, up to 1000 V, with connectors", "placebo"),
    "placebo_no_connectors":   ("854449", "Insulated conductors, up to 1000 V, no connectors", "placebo"),
}

FIBRE_HS6 = [v[0] for v in COMTRADE_PRODUCTS.values() if v[2] == "fibre"]
PLACEBO_HS6 = [v[0] for v in COMTRADE_PRODUCTS.values() if v[2] == "placebo"]

# All five original products switch from H5 to H6 here; the placebos do too.
HS_BREAK_MONTH = "2022-01"

# ---------------------------------------------------------------------------
# Raw file map
# ---------------------------------------------------------------------------
# The raw Comtrade downloads arrived as one CSV per product per year (2021-2026)
# with product-name filenames rather than the single consolidated files named
# in the PRD. Cleaning consolidates them. Raw files are read-only and never
# edited in place.
RAW_YEARS = [2021, 2022, 2023, 2024, 2025, 2026]

# The placebo files were supplied for 2021-2024 only, enough for the window.
PLACEBO_RAW_YEARS = [2021, 2022, 2023, 2024]

# product key -> filename stem (a year and ".csv" are appended)
RAW_FILE_STEMS = {
    "unwrought_gage": "Unwrought Gallium & Germanium Trade Data All of",
    "wrought_gage":   "Wrought Gallium & Germanium Trade Data All of",
    "magnesium":      "Unwrought Magnesium Trade Data All of",
    "fibre_cable":    "Optical Fibres Cables Trade Data All of",
    "optical_fibre":  "Optical Fibres & Bundles Trade Data All of",
    "placebo_with_connectors": "Insulated Conductors",
    "placebo_no_connectors":   "Insulated Electric Conductors",
}

# China's HS8 export extract. Phoenix will supply this; it is the main dataset
# for Analysis A. Leave the expected name here so downstream scripts can look
# for it and fail loudly with a clear message if it is absent.
CHINA_EXPORT_FILE = "export_control_metals_2021_202608.csv"

# Assumed units (to be VERIFIED in the audit, not trusted):
#   Comtrade primaryValue -> US dollars; netWgt -> kilograms.
#   China export value/quantity units -> unconfirmed until the file arrives.
ASSUMED_VALUE_UNIT = "USD"
ASSUMED_WEIGHT_UNIT = "kg"

# ---------------------------------------------------------------------------
# Zero / log handling (default for the main specification)
# ---------------------------------------------------------------------------
# Default: log of positive values only in the main spec; PPML on levels and
# log(1 + x) as robustness. Confirm before changing (PRD Phase 2).
ZERO_RULE = "drop_nonpositive_for_log"


def raw_files_for(product_key: str) -> list[Path]:
    """Return the list of raw yearly CSV paths for a Comtrade product key."""
    stem = RAW_FILE_STEMS[product_key]
    years = (PLACEBO_RAW_YEARS if COMTRADE_PRODUCTS[product_key][2] == "placebo"
             else RAW_YEARS)
    return [DATA_RAW / f"{stem} {year}.csv" for year in years]


def _summary() -> str:
    lines = []
    lines.append("=" * 68)
    lines.append("THESIS CONFIG: China's gallium & germanium export controls")
    lines.append("=" * 68)
    lines.append(f"Repo root            : {ROOT}")
    lines.append("")
    lines.append(f"Sample window        : {SAMPLE_START} to {SAMPLE_END} "
                 "(47 months)")
    lines.append(f"  Pre  period        : {SAMPLE_START} to {PRE_END} (31 months)")
    lines.append(f"  Post period        : {POST_START} to {SAMPLE_END} (16 months)")
    lines.append(f"Announcement date    : {ANNOUNCEMENT_DATE}")
    lines.append(f"Effective date       : {EFFECTIVE_DATE}")
    lines.append(f"Event month (k=0)    : {EVENT_MONTH}")
    lines.append(f"Export rush month    : {RUSH_MONTH}")
    lines.append(f"Event-study ref month: {EVENT_STUDY_REF_MONTH} (unconfirmed)")
    lines.append(f"Random seed          : {RANDOM_SEED}")
    lines.append("")
    lines.append("China HS8 codes (from proposal, section 4.1):")
    for hs8, (metal, group, fam) in HS8_MAPPING.items():
        lines.append(f"  {hs8}  {group:<22} {metal:<15} ({fam})")
    lines.append("")
    lines.append(f"Comtrade reporters   : {', '.join(REPORTERS)}")
    lines.append("Comtrade HS6 products:")
    for key, (hs6, label, role) in COMTRADE_PRODUCTS.items():
        lines.append(f"  {hs6}  {key:<15} {role:<15} {label}")
    lines.append("")
    lines.append("Raw files present in data/raw/:")
    missing = 0
    for key in RAW_FILE_STEMS:
        for path in raw_files_for(key):
            mark = "ok " if path.exists() else "MISSING"
            if not path.exists():
                missing += 1
            lines.append(f"  [{mark}] {path.name}")
    china_path = DATA_RAW / CHINA_EXPORT_FILE
    mark = "ok " if china_path.exists() else "MISSING (Phoenix to supply)"
    lines.append(f"  [{mark}] {CHINA_EXPORT_FILE}  <-- main Analysis A dataset")
    lines.append("")
    n_files = sum(len(raw_files_for(key)) for key in RAW_FILE_STEMS)
    lines.append(f"Comtrade raw files missing: {missing} of {n_files}")
    lines.append("=" * 68)
    return "\n".join(lines)


if __name__ == "__main__":
    print(_summary())
