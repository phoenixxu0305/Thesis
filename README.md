# China's Gallium and Germanium Export Controls and Data-Center Hardware Supply Chains

Undergraduate thesis. Phoenix Xu Wai Yan, School of Economics and Management,
Tsinghua University. Supervisor: Prof. Ma Hong. Submitted 15 December 2026.

**Question.** Did China's August 2023 export controls on gallium and germanium
reduce and redirect its exports, and did the effect reach optical fibre, the main
downstream input to data-center networks that uses germanium?

This repository holds all code, data and outputs for the empirical work. Every
table and figure is produced by a script in `src/` from the files in
`data/raw/`. Nothing in `output/` is edited by hand.

## Quick start

Python 3.11 or later (built and tested on 3.12.16).

```bash
git clone https://github.com/phoenixxu0305/Thesis.git && cd Thesis
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt   # exact versions used
.venv/bin/python run_all.py
```

`run_all.py` rebuilds everything from `data/raw/` in about a minute, then runs
the tests (84). It stops at the first step that fails and writes a timing log
to `output/logs/run_all.log`.

```bash
.venv/bin/python run_all.py --from 04    # start at a later step
.venv/bin/python run_all.py --no-tests   # skip the tests
```

`requirements.txt` gives minimum versions; `requirements-lock.txt` gives the
exact versions that produced the committed outputs.

## Pipeline

| Step | Script | What it does |
|---|---|---|
| 00 | `src/00_config.py` | Prints the window, event date and file list. Constants live in `src/config.py`. |
| 01 | `src/01_audit.py` | Data audit, `output/logs/audit_report.md` |
| 02 | `src/02_clean.py` | Builds the three panels in `data/processed/` |
| 03 | `src/03_mapping.py` | HS8 code mapping and metal characteristics (USGS) |
| 04 | `src/04_analysis_a.py` | Analysis A: DiD, event study, destination version, pre-trends, price bounds, abundance control |
| 05 | `src/05_analysis_b.py` | Analysis B: China's share of importers' imports, unit values, mirror check |
| 06 | `src/06_analysis_c.py` | Analysis C: optical fibre, copper-cable placebo, germanium share of fibre cost |
| 07 | `src/07_robustness.py` | Robustness checks |
| 08 | `src/08_make_tables_figures.py` | Thesis figures and tables in `output/thesis/` |

The sample is January 2021 to November 2024 (47 months). The controls took
effect on 1 August 2023: pre period January 2021 to July 2023 (31 months), post
period August 2023 to November 2024 (16 months).

## Where to find things

- **Thesis figures and tables:** `output/thesis/`. Five figures (PNG at 300 dpi
  and PDF) and eight tables (Markdown and LaTeX). `output/thesis/INDEX.md` maps
  each one to the script and CSV it comes from.
- **All working tables and figures:** `output/tables/`, `output/figures/`.
- **Draft results text:** `docs/results_notes.md`, sections 5.1 to 5.6. Every
  number is tagged with its table, figure or CSV and was checked against it on
  14 December 2026.
- **Limitations:** `docs/limitations.md`.
- **Every decision and why:** `docs/decisions.md`, newest first, including
  every dropped row and every correction.
- **The brief and the proposal:** `PRD.md`, `docs/proposal/`.
- **Questions for the supervisor:** `docs/questions_for_professor.md`.

## Main findings

1. China's recorded exports of all four controlled codes rose in July 2023 and
   were zero in August 2023. They restarted between September 2023 and January
   2024 (Figure 1).
2. Relative to magnesium and indium, export quantity fell by about 67% and value
   by about 64% in months with trade. The exact randomization p-values are 0.057
   and 0.086, so this is suggestive, not conclusive (Table 1). The fall survives
   every robustness check (Table 4).
3. No price rise is detectable in China's export unit values (Tables 1 and 2).
4. China's controlled exports to the United States stopped for all 16 post
   months (Table 6). Importers' sourcing shifted in mixed directions (Table 5).
5. Optical fibre shows no clear effect (Table 7). Germanium is about 3.4% of the
   cost of bare fibre (range 2.6% to 4.2%), so even a doubling of its price
   would add only about 3.4% to fibre cost (Table 8).

## Data

All raw files are in `data/raw/` and are read-only.

- **China customs HS8 exports** (`export_control_metals_2021_202608.csv`, with a
  `.dta` copy): exports by HS8 code, month and destination, January 2021 to
  August 2026, exported from Stata. Value in US dollars, quantity in kilograms
  (no unit column; inferred from unit values, see the audit). Main data for
  Analysis A.
- **UN Comtrade importer files**: monthly imports reported by Germany, Japan,
  South Korea and the United States for HS 811292, 811299, 810411, 854470 and
  900110 (2021 to 2026), and the placebo products 854442 and 854449 (2021 to
  2024). Value is `primaryValue` (US dollars, CIF), weight is `netWgt` (kg).
  Read through `src/io_utils.py`, which handles a trailing-comma column shift in
  the raw CSVs.
- **Source documents** in `docs/sources/`: USGS Mineral Commodity Summaries
  and Minerals Yearbook chapters, and a USITC briefing. Figures taken from them
  are transcribed in `src/config.py` with table and page.
- Web sources for the germanium share of fibre cost (BRGM, SCRREEN3, CRU, STL)
  are cited with URL, location and quote in `src/config.py` and
  `output/tables/analysis_c_theta_sources.csv`.

## Reproducibility

- `run_all.py` runs every step single-threaded with `PYTHONHASHSEED=0`. Two full
  runs produce byte-identical outputs. A script run on its own, outside
  `run_all.py`, can differ in the fourth decimal of some standard errors.
- Random seed: `config.RANDOM_SEED`. Randomization inference enumerates every
  assignment exactly, so it does not depend on the seed.
- Data files are versioned in git so the project can be rerun without
  re-supplying data.

## Open items

- Not yet confirmed by Prof. Ma: the event-study reference month (June 2023 in
  use) and the copper-cable placebo.
- The proposal asks for quarterly shares in Analysis B; the PRD asks for
  monthly shares with a 3-month average, which is what was built.
- The citation for the December 2024 US ban (MOFCOM Announcement No. 46, 2024)
  is a placeholder to verify.
- The wild cluster bootstrap (PRD Phase 4, "if feasible") was not run.
