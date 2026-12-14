# Decision log

Running record of decisions, with date and reason. Every dropped row and every
specification choice goes here. Newest entries at the top.

## 2026-12-15 - Prof. Ma's answer on "more controls"; final README

- **"More controls" answered.** Prof. Ma meant non-fixed-effect controls such
  as China abundance x Post, which is the abundance control already run (Table
  3, `analysis_a_abundance.csv`). It was not the destination version, as
  assumed on 2026-11-01. Removed from the open items in the README and
  `docs/limitations.md`, and from `docs/questions_for_professor.md` (other
  question numbers kept unchanged, since older notes cite them by number).
  Older labels that call the destination version "more controls"
  (`04_analysis_a.py` docstring, a results-notes heading) are left as the
  historical record.
- **Research question revised (Phoenix).** README now reads: "Did China's
  August 2023 export controls on gallium and germanium reduce and redirect its
  exports, and did the effect reach optical fibre, the main downstream input to
  data-center networks that uses germanium?" `PRD.md` keeps the original brief.
- **`requirements-lock.txt`** added from `pip freeze` of the project venv
  (Python 3.12.16), the exact versions behind the committed outputs.
- **`docs/limitations.md`** added: 28 limitations with their evidence.

## 2026-12-14 - Phase 9: number check of draft results text (5.1 to 5.6)

After a fresh `run_all.py` (all outputs byte-identical), every number in
`docs/results_notes.md` sections 5.1 to 5.6 was checked against its tagged
table, figure or CSV, recomputing borderline roundings unrounded. About 50
numbers matched. Six mismatches, fixed with Phoenix's approval (two decimals in
the text, as in the tables):

1. Log quantity coefficient -1.12 -> -1.11 (exact -1.1150; Table 1).
2. "Wrought germanium recovered within a month" -> restarted September 2023 at
   $1,520, first back to its usual level (pre-control median $3.6m a month) in
   December 2023 (`china_product_month.parquet`).
3. "Magnesium about ten times indium" -> about five times over the sample
   (5.3). Over the pre-period it is 9.6, so the older pre-trend notes that say
   "ten times" are right in their context and only get a clarifying note.
4. PPML value without magnesium 1.58 -> 1.57 (exact -1.5745; Table 4).
5. Exports to Germany fell 18% -> 17% per month (exact -17.47%; Table 6).
6. Cost-share inputs "2018 to 2023" -> "2019 to 2023" (the 2018 volume was
   replaced by 2019's). Also fixed in `config.py`, `06_analysis_c.py` and the
   Table 8 note.

Tags added for untagged numbers: 140 t and 2.7% (Table 8 note,
`analysis_c_theta.csv`), the code counts (`code_mapping.csv`), the 0.029
minimum p-value (Table 1 note), and US fibre weights
(`robustness_estimated_weights.csv`). The December 2024 US ban now carries a
citation placeholder, not yet verified: MOFCOM Announcement No. 46 (2024), 3
December 2024.

Older notes and earlier entries in this log are kept as the historical record.
Each wrong number there has a dated "[Corrected 2026-12-14, Phase 9: ...]" line
under it, and each "ten times" a dated "[Note ...]" line.

## 2026-12-14 - Germanium share of fibre cost (theta)

Phoenix supplied the sources and approved the 7-step plan. This replaces the
theta placeholder (open question 7 for Prof. Ma).

- **Formula.** theta = (Ge use x fibre share of use / world fibre-km) x Ge
  price / bare fibre price. Computed in `06_analysis_c.py` from
  `config.THETA_INPUTS`, never typed in. Low pairs the low share with the high
  volume, high the reverse, central uses midpoints.
- **Inputs.** 173 t Ge use 2020 (BRGM, 2023; base, per Phoenix); 140 t primary
  production 2020 (USGS) as a sensitivity only; fibre share 23% (SCRREEN3, n.d.)
  and 33% (BRGM, 2023); 480M fibre-km 2019 (CRU, 2020) and 537M 2023 (CRU via
  STL, 2025); $1,294/kg Ge metal 2022 (USGS 2022 Minerals Yearbook, Table 3,
  p. 30.8); bare fibre $3.65 (CRU, 2023) and $4.50 (CRU, 2022).
- **Correction to the supplied sources.** STL slide 12 gives 537M fibre-km for
  2023 and 524M for 2024; 604M is the 2028 forecast, not 2023. Read from the
  slide's text layer; the year axis and the slide's "+1.7% YoY in 2025"
  (524 to 533) confirm the alignment. No source supports 600M, so Phoenix chose
  480 to 537M. This moves the central theta from 0.031 to 0.034.
- **Quote checks (14 December 2026).** BRGM fiche (text extracted from the
  PDF), SCRREEN3 page and four CRU articles all match the quotes Phoenix gave.
  USGS MCS 2026 refused the fetch, so the 2022 price is cited from the 2022
  Minerals Yearbook already in `docs/sources/`; the 2023 and 2024 prices are not
  used. The CRU 2022 sentence says "July" without a year; 2022 is inferred from
  the article date. The BRGM page header reads "Confidentiel OFREMI" although
  the file is the public version; Phoenix to check.
- **Unverified (flagged in outputs).** 173 t (fiche gives no source), 23%
  (SCRREEN3 undated, "temporary version", no source for Figure 9), 33% (paid
  market reports).
- **Result.** theta 0.034 (2.6% to 4.2%) at $3.65; 0.027 (2.1% to 3.4%) at
  $4.50; 0.027 with 140 t at $3.65. Implied bare fibre cost change, central:
  +0.8%, +1.7%, +3.4% for germanium price rises of 25%, 50%, 100%. Accounting
  identity, not an estimated response. Bare fibre (900110) only.
- **Outputs.** `analysis_c_theta.{csv,md}`, `analysis_c_theta_passthrough.csv`,
  `analysis_c_theta_sources.csv`, thesis Table 8, section 5.5 text with APA
  references. Tests in `tests/test_theta.py`.

## 2026-12-14 - Phase 8 tables, figures and write-up support

Deadline moved to 15 December 2026, noon (Phoenix). Branch `phase-8`.

- **`run_all.py`** at the repo root runs `src/00` to `08` in order, stops at the
  first failure, then runs pytest. Log in `output/logs/run_all.log`. A full run
  from raw data takes about a minute and reproduced every committed output byte
  for byte before Phase 8 files existed.
- **`src/08_make_tables_figures.py`** builds thesis-ready items in
  `output/thesis/` from the 01 to 07 outputs: 5 figures (PNG 300 dpi and PDF)
  and 7 tables (Markdown and LaTeX booktabs), plus `INDEX.md` mapping each item
  to its script and CSV. Reading of PRD "08 regenerates every table and
  figure": `run_all.py` regenerates all of `output/`, and 08 makes the thesis
  set. The earlier per-analysis figures are kept as working figures.
- **One style.** Serif font (Times New Roman, STIX fallback), event markers on
  every time series (dotted: announcement, dashed: effective), units on axes,
  notes under each figure. Colours from the palette already used in Analysis
  C; line styles differ too, so no series is told apart by colour alone.
- **Figure 2 gaps.** Months without an estimate are left as gaps, not bridged.
  The log panels have no August 2023 coefficient because all treated codes are
  zero. Two PPML months beyond +-6 are hidden and the count is printed, as in
  Phase 4.
- **No new estimates.** Figure 2 reuses `_event_coefs` from Analysis A
  unchanged. Tables only reformat existing CSVs. Tests check that Tables 1, 4
  and 6 match their sources.
- **Draft text.** `docs/results_notes.md`, section "Draft results text",
  sections 5.1 to 5.6, every number tagged with table, figure or CSV. While
  checking I corrected one claim: magnesium shares are not stable everywhere
  (Germany +8.6 pp).
- **Run-to-run noise fixed (the 2026-11-04 reproducibility note).** Cause:
  multithreaded numerics and Python's per-run hash randomization changed the
  order of sums in the near-singular few-cluster covariances. `run_all.py` now
  runs every step with one thread and `PYTHONHASHSEED=0`. Two full runs give
  byte-identical outputs, PDFs included (creation date removed). No reported
  number changed. Running a script on its own, outside `run_all.py`, can still
  differ in the 4th decimal.
- **LaTeX** written by a small booktabs function, because `jinja2` (needed by
  `DataFrame.to_latex`) is not installed. Captions omit "Table N." since LaTeX
  numbers them.

## 2026-11-04 - Phase 7 robustness checks

Built by `src/07_robustness.py` (run after 04, 05, 06). Tables
`robustness.md` and `robustness_{analysis_a,estimated_weights,fibre_placebo,
staggered_timing}.csv`. Tests `tests/test_robustness.py`. No main
specification changed.

- **Base for every Analysis A check.** The baseline DiD against both comparison
  metals, five outcomes, product and month fixed effects, cluster SE by product
  and exact RI. The baseline row reproduces `analysis_a_baseline.csv`.
- **"Moves" rule, written before running.** Sign flips, or size under half or
  over double the baseline. log(1 + x) is compared with the log OLS of the same
  level. Descriptive only.
- **Choices made.**
  - "Excluding the July 2023 rush months": July 2023 only. It is the one month
    between announcement and effect.
  - "July 2023 as the event": Post = 1 from July 2023; same sample.
  - Drop one: each of the 7 products. RI then permutes 3 of 6 labels (20
    assignments) when a treated code is dropped, 4 of 6 (15) otherwise.
    `ri_pvalue` in `04_analysis_a.py` now takes the treated codes present in the
    sample; existing outputs unchanged.
  - Estimated weights: Analysis A has no weights (China customs data), so the
    check runs on the importer side: weight shares (B and C) and world unit
    values, with and without estimated weights.
  - Fibre placebo: the 2026-11-02 Analysis C placebo, folded in as instructed.
    Still pending Prof. Ma's approval.
- **Results.**
  - Log quantity and log value never move. Log quantity stays between -0.87
    and -1.25 in every run, RI p 0.057 to 0.100.
  - Excluding July 2023 changes almost nothing (log value -1.00, log quantity
    -1.08).
  - July as the event weakens every estimate (log value -0.85, RI p 0.143; log
    quantity -0.89, RI p 0.086; PPML value -0.17). The July rush is then counted
    as treated-period trade and offsets the fall.
  - log(1 + x): value -2.86 (RI p 0.029, the smallest possible), quantity -1.73
    (0.057). Unit dependent and driven by the zero months; not a headline.
  - Drop one: PPML value moves when magnesium (-1.58) or unwrought indium
    (-0.08) is dropped. Magnesium dominates the PPML levels.
    *[Corrected 2026-12-14, Phase 9: -1.58 should read -1.57 (exact -1.5745; Table 4)]*
  - 12 of 47 estimates move. 7 are the unit value: its baseline is +0.07, so the
    ratio rule flags small changes (all runs between -0.16 and +0.19, none
    significant). The rule is not changed after seeing this.
  - Estimated weights: most weight shares barely change. Japan 854470 goes from
    -10.1 to -19.9 pp on 15 and 4 months. Germany magnesium unit value -25% to
    -8%. Several series have no non-estimated month (DEU 811292, 811299, 854470,
    900110; USA 810411), so they cannot be checked. **New finding: the US
    reports no fibre weights at all** (0 usable months for 854470 and 900110).
  - Fibre placebo: 4 of 8 fibre pairs stand out, unchanged.
  - Staggered timing: all four treated codes share the legal start 1 August
    2023 and are zero in August 2023. Resumption is staggered (wrought germanium
    Sep 2023, both gallium codes Oct 2023, unwrought germanium Jan 2024). One
    event date, so no staggered-adoption problem.
- **Not done.** Wild cluster bootstrap (PRD Phase 4, "if feasible") is not in
  the Phase 7 list and has not been run.
- **Known noise.** The abundance table's SEs and the pretrend intervals differ
  in the 4th decimal between runs (see the 2026-11-04 reproducibility note).

## 2026-11-04 - Price bounds, comparison-group table, abundance control

Requested by Phoenix (item 1 is Prof. Ma's suggestion). Branch
`analysis-a-bounds-abundance`. Existing specifications and tables are
unchanged; everything below is added beside them. Phase 7 not started.

- **Housekeeping.** The 2026-11-02 work (pre-period tests, weight-share fix,
  period-length audit) was uncommitted on `analysis-c-placebo`. It is committed
  as-is as its own commit on the new branch, before this work.

### 1. Price bounds for value > 0, quantity = 0 rows (`04_analysis_a.py`)
- **Rows affected.** 104 in-window destination rows with value > 0 and
  quantity = 0 (108 including germanium oxide, which stays excluded). They are
  at most 0.5% of any code's in-window value. In the `both` sample they touch
  71 product-months. Only one product-month had no quantity at all (unwrought
  germanium, October 2024); it gains a unit value, so N rises from 295 to 296.
- **Bounds.** For each HS8 code, the 5th and 95th percentile of its own
  destination-row unit values (value / quantity, quantity > 0), January 2021 to
  July 2023, unweighted. Destination rows, not product-months, because the rows
  being bounded are destination rows. Magnesium has no zero-quantity rows.
  Bounds by code: `analysis_a_price_bounds_by_code.csv`.
- **Method.** Implied quantity = value / bound, added to the product-month
  quantity, then unit value rebuilt as value / quantity. The low price gives the
  high quantity. Both bounds lower the product-month unit value compared with
  the recorded data, which counted these rows' value but no quantity.
- **Months with no exports stay missing.** 33 product-months with value = 0
  have no price to bound and are missing in every variant.
- **Result.** Unit-value DiD vs both: as recorded +0.069, band +0.062 to
  +0.078, RI p 0.86 to 0.89. Indium only: -0.161 to -0.146. Magnesium only:
  +0.507 to +0.523. The rows are too small to move the result.
  `analysis_a_price_bounds.{csv,md}`.

### 1b. Importer-side unit values (`05_analysis_b.py`)
- Value / net weight, pre and post, for 811292, 811299 and 810411, from the
  world (W00) and from China, each importer. Sum of value over sum of weight on
  rows with a positive weight, and again without estimated-weight rows.
  `analysis_b_unit_values.{csv,md}`.
- **Gap found.** Every W00 weight is flagged estimated for DEU 811292, DEU 811299
  and USA 810411, so those have no unit value without estimated weights. Shown
  as blank, not zero. US 811292 and 811299 have usable weights in only 19 of 31
  pre months.

### 2. Comparison groups (`04_analysis_a.py`)
- Magnesium and indium both stay in the main specification. New table
  `analysis_a_by_comparison.{csv,md}` puts both, indium only and magnesium only
  side by side, each with its own exact randomization p-value (35, 15 and 5
  assignments; smallest possible p 0.029, 0.067, 0.2). Coefficients match
  `analysis_a_baseline.csv`, which already had the three groups but RI for
  `both` only. Nothing dropped.

### 3. Abundance control (`03_mapping.py`, `04_analysis_a.py`)
- **Fetching failed, so Phoenix supplied the PDFs.** USGS returned HTTP 403 to
  automated fetches and a direct download was refused by the session's
  permission check. Phoenix then supplied four USGS documents in the chat. The
  values were transcribed from them. Nothing was filled from memory. Copies of
  the PDFs should be saved under `docs/` so the transcription can be rechecked.
- **Values entered** (`config.METAL_CHARACTERISTICS`, written to
  `metal_characteristics.csv` by `03_mapping.py`):

  | Metal | China 2022 | World 2022 | Share | Source, page |
  |---|---|---|---|---|
  | Gallium | 600,000 kg | 610,000 kg | 0.984 | MCS 2024, p. 75 (primary production) |
  | Magnesium | 933,300 t | 1,050,000 t | 0.889 | 2022 Minerals Yearbook, Table 8, p. 45.10 |
  | Indium | 670,000 kg (e) | 999,000 kg | 0.671 | 2022 Minerals Yearbook, Table 3, p. 35.6 |
  | Germanium | 95,000 kg (e), **2020** | 140,000 kg (e), **2020** | 0.679 | 2022 Minerals Yearbook, Table 1, p. 30.6 |

- **Germanium uses 2020 (Phoenix's decision, same day).** MCS 2024 has no
  germanium production figures (p. 81). The 2022 Minerals Yearbook, Table 1
  (Salient germanium statistics), row "World, refinery production", gives
  estimates for 2018 to 2020 and NA for 2021 and 2022. Page 30.3 says 2022 data
  "were not available to make reliable estimates". Phoenix chose the 2020
  figure. Read from the PDF itself (`~/Downloads/Germanium 2022 Minerals
  Yearbook.pdf`, page 8, printed 30.6): China 95,000, total 140,000, both
  estimated, rounded to no more than two significant digits. "Other" excludes
  US production. The PDF was not in `docs/` as expected and was not moved.
  The year is flagged in `metal_characteristics.csv` (column `year`) and in
  every abundance table (column `share_years`, and in the Markdown).
- **Germanium sensitivity at 0.60 (Phoenix's request).** Blackwood and
  DeFilippo (2024), USITC Executive Briefing on Trade, p. 1: China produced
  "around 60 percent" of world germanium in 2022. Secondary: the briefing cites
  Al Jazeera and Reuters (July 2023). Used only for the sensitivity version
  (`config.ABUNDANCE_SENSITIVITY`), never the main measure. The same briefing
  says "close to 90 percent" for gallium against USGS's 98%; gallium is not
  changed.
- **Treated group not changed.** All four treated codes stay in.
- **Mixed sources, noted.** Gallium comes from Mineral Commodity Summaries
  2024. Magnesium and indium come from the 2022 Minerals Yearbook (advance
  releases, 2025), the more final figures. The measures also differ: primary
  low-purity production (gallium), refinery production (indium), primary
  production excluding the withheld US figure (magnesium). USGS rounds world
  totals to three significant digits.
- **Cross-check, not cited.** An Index Mundi page reproducing a later USGS
  gallium table gives 524,000 of 533,000 kg for 2022 (0.983), close to the MCS
  share. It is a secondary copy, so the MCS figure is used.
- **Reserves.** Gallium (p. 75) and germanium (p. 81): not reported, quoted from
  the pages. Indium and magnesium metal: not reported per Phoenix. The supplied
  Minerals Yearbook chapters have no reserves section, so this is not checked
  against a page.
- **Specification added, not substituted.** Abundance_m x Post_t added to the
  baseline DiD (product and month fixed effects, cluster by product), reported
  with and without it, for all three comparison groups and five outcomes. RI
  permutes the treated label and holds Abundance fixed.
- **Variation report.** Per comparison group: distinct values, min, max, SD
  across products, raw correlation of Abundance x Post with Treated x Post, and
  the correlation after removing product and month means (the variation the
  regression uses). `analysis_a_abundance_variation.csv`.
- **Identification warning, known before seeing data.** Abundance varies only
  across four metals. If germanium and gallium have equal shares, and magnesium
  and indium do too, Abundance x Post is perfectly collinear with Treated x
  Post and is dropped. A test confirms the code detects this. Near-equal shares
  will give a very high `corr_after_fe` and unstable estimates.
- **Missing values** make the scripts write "not run" tables. A test checks
  this with a made-up missing value.
- **Ran 2026-11-04** with all four shares. `analysis_a_abundance.{csv,md}`,
  `analysis_a_abundance_variation.csv`. Two versions: `main_usgs` and
  `sensitivity_germanium_0.60`.
  - Variation (both comparisons, main): four distinct values, 0.671 to 0.984,
    SD 0.140 across products. Correlation with Treated x Post 0.72 raw, 0.31
    after product and month fixed effects. Sensitivity: 0.69 and 0.15.
  - Treated x Post vs both, without then with (main): log value -1.03 to
    -0.81 (RI p 0.086 to 0.171); log quantity -1.12 to -1.09 (0.057 to 0.143);
    log unit value +0.07 to +0.26 (0.857 to 0.086); PPML value -0.36 to -0.99
    (0.743 to 0.429); PPML quantity -0.60 to -0.70 (0.714 to 0.314).
    *[Corrected 2026-12-14, Phase 9: -1.12 should read -1.11 (exact -1.1150; Table 1)]*
  - **Identification caveat found when reading the output.** With one
    comparison metal there are three metals, so the model is saturated at the
    metal-by-period level. Abundance x Post is then identified only from the
    gallium versus germanium difference, which is why its PPML coefficient is
    identical against magnesium only and indium only. Against both, it comes
    from gallium versus germanium and magnesium versus indium. It absorbs
    metal-specific post-period differences, not only abundance.
  - No specification changed in response.

### Reproducibility note (pre-existing, not fixed)
- `analysis_a_pretrend_coefs.csv` interval bounds for the magnesium-only rows
  differ in the 4th decimal between runs of the same code. Coefficients do not.
  Likely floating-point noise in the near-singular 5-cluster covariance. To
  resolve in Phase 9 (rounding or single-threaded BLAS).

## 2026-11-01 — Phase 0 setup

- **Repo created at `~/thesis`** with the layout from the PRD. Reason: Phoenix
  chose this location.
- **Python 3.12 via Homebrew, venv in `.venv`.** Reason: system Python was
  3.9.6 but the PRD requires 3.11+. `pyfixest` 0.60 and all other packages
  installed and import cleanly.
- **Raw data set read-only** (`chmod -w data/raw/*.csv`). Reason: PRD operating
  rule 5, raw data is read-only.
- **Proposal of record: `Thesis Proposal Report FINAL.pdf`**, copied to
  `docs/proposal/`. Reason: Phoenix confirmed this is the authoritative
  proposal, and the PRD says the proposal wins any conflict.

### Data shape differs from the PRD inventory
The PRD lists six consolidated files (one per product, plus a China HS8 export
file). What was supplied instead:
- **30 per-year Comtrade importer CSVs** (5 products x 6 years, 2021-2026),
  full 47-column schema, named by product rather than HS code. These map to the
  five `comtrade_*` products in the PRD. Cleaning (Phase 2) will consolidate and
  slim them. No design change, just a different file layout.
- **The China HS8 export file (`export_control_metals_2021_202608.csv`) is not
  present.** This is the main dataset for Analysis A. Phoenix will supply it.
  Analysis A is stubbed until it arrives; Phases 1-3 and Analyses B/C proceed on
  the Comtrade files.

### HS8 mapping taken from the proposal (not guessed)
The proposal, section 4.1, gives the controlled and comparison HS8 codes from
MOFCOM & GACC Announcement No. 23 of 2023 (via Deloitte China, 2023). Encoded in
`src/00_config.py`:

| HS8 | Group | Metal | Family |
|---|---|---|---|
| 81129210 | treated | germanium | unwrought |
| 81129290 | treated | gallium | unwrought |
| 81129910 | treated | germanium | wrought |
| 81129990 | treated | gallium | wrought |
| 81041100 | comparison (main) | magnesium | unwrought |
| 81129230 | comparison (secondary) | indium | unwrought |
| 81129930 | comparison (secondary) | indium | wrought |

Germanium oxides (HS 28256000) are excluded in the proposal (line is mostly
zirconium dioxide). This mapping still goes through formal review in Phase 3.

## 2026-11-02 - Analysis A pre-period test by comparison group

Requested by Phoenix: run the pre-period test separately against indium only
and magnesium only, and show the lead coefficients. Added to
`src/04_analysis_a.py` (`run_pretrends`); outputs
`analysis_a_pretrend_tests.csv/.md`, `analysis_a_pretrend_coefs.csv`,
`04_pretrends_by_comparison.png`. Existing Analysis A tables unchanged.

- **What counts as a lead.** January 2021 to May 2023, 29 coefficients, with
  June 2023 as the reference (still pending Prof. Ma). July 2023 is reported
  next to the test but kept out of it. Reason: it falls after the 3 July
  announcement, so a July jump is anticipation, not a pre-trend.
- **Joint test uses heteroskedasticity-robust errors, not cluster-robust.**
  Reason: with 5 or 6 products the cluster covariance has rank 4 or 5, so a
  joint test of 29 leads cannot be computed from it. The robust version ignores
  correlation within a product, so it rejects too easily. Exact randomization
  over treated-label assignments (5 for magnesium, 15 for indium, 35 for both)
  is reported beside it. The smallest possible randomization p-value is 0.2
  against magnesium and 0.067 against indium, so randomization cannot reject at
  conventional levels against magnesium alone.
- **Second test: a linear pre-trend.** Treated x month index on months up to
  June 2023, with product and month fixed effects, cluster-robust and
  randomization p-values.
- **Outcomes.** The five baseline outcomes (log value, log quantity, log unit
  value, PPML value, PPML quantity). Pooled `both` shown for reference.
- **Finding, reported as is.** Against magnesium the treated codes trend up
  before the event (linear slope +0.27 log value, +0.33 log quantity per year,
  cluster p 0.001 and 0.005; randomization p 0.2, the smallest possible).
  Against indium the log slopes are near zero, but the PPML slopes are negative
  (-0.20 value, -0.17 quantity per year). The two comparisons drift in
  opposite directions. Magnesium's unit value tripled between October 2021 and
  May 2022, which produces significant unit-value leads against magnesium. The
  pooled PPML results track magnesium almost exactly, because magnesium is about
  ten times indium by value. No specification changed in response.
  *[Note 2026-12-14, Phase 9: not an error. Magnesium is 9.6 times indium before the controls, the period these tests cover; over the whole sample it is 5.3 times]*

## 2026-11-02 - Window-length audit, Analysis B weight fix, venv rebuilt

Requested by Phoenix.

- **`.venv` rebuilt at `~/Desktop/thesis`.** All 64 packages reinstalled at the
  same versions from a `pip freeze` taken first, so `requirements.txt` floors
  could not pull in newer ones. Console scripts and `activate` work again. All
  tables and panels were byte-identical after the rebuild, before any code
  change. This replaces the `python -m` workaround noted in the placebo entry.
- **Audit of pre/post comparisons for the 31 vs 16 month mistake.**
  - Affected and fixed: `active_months` compared as counts (now also
    `active_pct_pre/post`; notes say "14 of 16"); fibre `world_value_usd_m` shown
    side by side (Markdown now per month, CSV column renamed
    `world_total_usd_m`, with `world_usd_m_per_month` added); mirror table level
    columns unlabelled (renamed `*_total`, per-month columns added); the
    "$61m to $30m" note and China export percentages (fixed earlier).
  - Not affected: value and weight shares, top-5 partner shares, mirror ratios
    and unit values (each is a ratio within one period); monthly series and
    figures; the last-12 comparison (shares); Analysis A (month fixed effects,
    no period totals); audit tables (all out of 47 months). The proposal PDF was
    searched and quotes no pre/post totals.
- **Mirror note corrected.** The per-month columns showed Germany's reported
  imports from China rose, so "exports fell faster than imports" was wrong for
  Germany. The note also presented 811292 ratios as if they held for both
  bundles; 811299 differs (USA 1.95 to 48.8, KOR 4.3 to 10.2).
- **Analysis B weight shares fixed.** New `io.weight_months`, used by Analyses B
  and C: W00 must have a weight, and China must have a weight or no row. A
  missing China row is a true zero; a blank China weight is unknown. Only two
  rows change: KOR 810411 (137% to 99.8% pre, 136% to 99.9% post, change -0.5pp
  to +0.2pp, using 23 and 12 months) and USA 810411 (5.8% to 5.7% pre). Value
  shares are unchanged. Monthly `share_weight` is now blank in unusable months.
- **Analysis C weight shares.** `weight_shares` wrongly required a China weight
  above zero, which would drop true zeros. No fibre or placebo series has such a
  month, so no number changed.
- **Open conflict with the proposal.** Section on Analysis B says shares use
  quarterly averages because monthly shares are noisy. The PRD asks for monthly
  shares with a 3-month moving average, which is what was built. The proposal
  wins conflicts under the PRD, so Phoenix needs to decide. Nothing changed.

## 2026-11-02 - Analysis C placebo comparison (PENDING PROF. MA'S APPROVAL)

Requested by Phoenix. Everything in this entry is pending Prof. Ma's approval.
Built by `src/06_analysis_c.py`. Tables `analysis_c_placebo_*`; figures
`06_placebo_{DEU,JPN,KOR,USA}.png`. Descriptive, no causal language.

- **Pre-specified, not changed.** Placebos 854442 and 854449, both reported
  whatever they show. Fibre stays 900110 and 854470. Same importers, window and
  event month. December 2024 is in the new files and is trimmed by the window.
- **Validation passed** (`audit_report.md` Part C, `tests/test_placebo.py`): 48
  months per reporter and code, imports only, W00 in every month, partner value
  sums match W00, no duplicates, H5 for 2021 and H6 after, and every file's
  `cmdCode` matches its file name. No rows dropped.
- **HS scope.** H5 and H6 description text is identical for both codes, and
  world import value shows no step at the break, so scope is treated as
  continuous. The WCO HS 2017 to 2022 correlation table was not read for these
  rows, so this rests on the Comtrade descriptions, as it did for the fibre codes.
- **Weight gap found, value unaffected.** W00 `netWgt` is blank or zero in 12 of
  384 reporter-months (DEU 854449 nine, KOR 854449 two, DEU 854442 one). Rows are
  kept. Those months are left out of weight shares and unit values only, because
  the value from a weightless month would otherwise inflate them. `prepost()` was
  changed to do this; fibre unit values are unchanged because no fibre importer
  has a partial gap.
- **Stands-out rule fixed before the table was computed.** A fibre code stands
  out for an importer only if its absolute value-share change is larger than
  that of both placebos. Result: 4 of 8 pairs (900110 DEU, KOR, USA; 854470 DEU).
- **Added descriptive columns.** Change against the last 12 pre months, monthly
  share standard deviation, and world imports per month. They were added after
  seeing the headline table, to check it, and do not alter the rule.
- **Tried and dropped.** A fake-event-date comparison inside the pre period was
  tried once. It was not pre-specified and flagged placebos and fibre about
  equally often, so it is not reported.
- **Read.** Fibre does not look consistently different from the placebo. All
  three 900110 falls came before the 3 July 2023 announcement. Only 854470 in
  Germany falls after the event.
- **Phase 7 instruction.** Fold this placebo into the fibre placebo check. Phase
  7 has not started.
- **Housekeeping.** New raw files set read-only, as for earlier deliveries. Repo
  moved from `~/thesis` to `~/Desktop/thesis`; `.venv/bin/python` still works but
  the console scripts and `activate` still point at the old path, so tools run
  through `python -m`.

## 2026-11-02 - Corrections to Phase 5 found while rerunning the checks

- **China exports table compared totals over unequal periods** (31 and 16
  months). The Phase 5 changes (DEU -57%, JPN -80%, KOR -51%) overstate the
  falls. Replaced `pct_change` with `pct_change_per_month`: DEU -17.5%, JPN
  -60.3%, KOR -5.3%, USA -100%. `results_notes.md` corrected. The Phase 5 entry
  below is left as the historical record.
- **Same error in a note.** "Japan's imports halved from $61m to $30m" (811299)
  was totals; per month it is $1.96m to $1.86m. Corrected.
- **Open, not fixed: Analysis B weight shares.** `prepost_table` in
  `05_analysis_b.py` counts China's weight in months with no W00 weight, so Korea
  magnesium shows a weight share of 137% (99.8% with those months left out). The
  fix was not in this request, so the output is unchanged. No note quotes a
  weight share, and value shares are unaffected. Fix before any weight share from
  Analysis B is used. (Fixed the same day, see the entry above.)
- **Note on Analysis C.** `world_value_usd_m` in `analysis_c_fibre_prepost` is
  also a period total. Its Markdown table now says so.
- **August 2023 zeros rechecked and upheld**, with a stronger test: it is the
  only one of the 47 months in which all four treated codes are zero.

## 2026-11-02 — Phase 6 Analysis C (optical fibre)

Built by `src/06_analysis_c.py`. Tables `analysis_c_fibre_*`; figures
`06_share_*.png`. Descriptive, non-causal, germanium-cost figure left blank.

- China fibre share pre/post (value): optical fibre (900110) USA 15.7->4.2,
  KOR 60.9->51.8, DEU 9.8->6.2, JPN flat; fibre cable (854470) DEU 25.0->17.2,
  others ~flat.
- Unit values shown with and without estimated-weight rows (weights 14-18%
  estimated for fibre); trade value is the primary measure.
- H5->H6 label change marked on charts at 2022-01; scope continuous for these
  headings (checked in Phase 2), so comparable.
- **theta (germanium share of fibre cost) left as a labelled PLACEHOLDER**; no
  number invented, pass-through not computed (awaiting Prof. Ma, question 7).
- Framing: upstream shock clear; downstream fibre signal weak and ambiguous,
  explicitly not attributed to the controls (no control group, germanium a minor
  cost share, concurrent US-China tech tension).

## 2026-11-02 — Phase 5 Analysis B (China import shares)

Built by `src/05_analysis_b.py`. Tables `analysis_b_*.csv/.md`; figures
`05_share_*.png`. Descriptive, bundle caveat on every output.

- **Pipeline validated**: reproduces the proposal's 2021 exposure table exactly
  (811292 China value share KOR 85 / DEU 39 / JPN 27 / USA 7).
- **Shares**: China value share, China/World(W00), monthly, value and weight,
  for 811292, 811299, 810411, each importer; 3-month MA; event+rush markers.
- **Result is mixed** (not a uniform shift away from China): Japan diversified
  (811292 27.5->15.7, top supplier flips CHN->BRA; 811299 68.2->27.3); Korea
  concentrated further (811292 86.8->93.7; 811299 43.5->74.1); Germany/US small.
  Magnesium comparison ~flat. 811299 markets are thin, so part is volatility.
- **Mirror check**: KOR tight (~1.1), US stable (~6); DEU 3.1->13.4 and JPN
  4.6->10.5 post, i.e. China-reported exports fell faster than importer-reported
  imports. Suggestive of rerouting but confounded by bundle scope (Nb/V) and
  CIF/FOB. Reported as signal only.
- Partner aggregates (S19, _X, A59) excluded from top-5 rankings; W00 used as
  the share denominator.
- **Added at Phoenix's request**: China's own HS8 exports of the controlled
  codes to the 4 importers, pre/post (`analysis_b_china_exports_to_importers`).
  Direct and clean (no bundle). DEU -57%, JPN -80%, KOR -51%, **USA -100%**
  (zero controlled Ga/Ge in all 16 post-months, while the US kept importing
  magnesium/indium/germanium-oxide from China). Verified real (US present in
  data post for other codes); guarded by `test_us_treated_exports_stop_is_real`.
  This is the clearest evidence of targeting and predates the Dec 2024 US ban.

## 2026-11-01 — Phase 4 Analysis A (main)

Built by `src/04_analysis_a.py`. Tables `analysis_a_baseline.{csv,md}`,
`analysis_a_destination.{csv,md}`; figures `04_es_*.png`; notes in
`docs/results_notes.md`.

- **Two estimators by necessity.** Because controlled exports go to exactly
  zero post-event, the PRD log spec drops the key months. PPML (levels, keeps
  zeros) is reported as a **co-headline**, not a robustness check. OLS-log and
  PPML both run for value and quantity; unit value is OLS-log only (undefined at
  zero quantity).
- **Inference by randomization.** 7 products only; cluster-robust SEs are
  unreliable. Exact randomization inference over C(7,4)=35 treated-label
  reassignments is the headline test. Result: proportional (log) declines are
  marginal (RI p = 0.057 quantity, 0.086 value); level (PPML) declines are NOT
  distinguishable from the randomization null (RI p ~ 0.71-0.74). Honest read:
  suggestive, not conclusive.
- **No price effect detected.** Unit value beta +0.07, p 0.79. China's export
  data show no price rise (and cannot, in zero-export months).
- **Mechanism (destination version, rebuilt balanced).** First pass ran on
  observed rows only and gave a misleading positive sign (selection); replaced
  with a panel balanced over ever-trading (hs8,iso3) pairs. Extensive margin
  (PPML) ~ -55%; intensive margin (log, survivors) ~ 0. The controls worked by
  stopping shipments, not shrinking them.
- **Pre-trends.** Value event study roughly flat pre-event; quantity wanders
  above zero pre-event (flagged as not clean).
- **Reference month** June 2023 used (still pending Prof. Ma confirmation).
- **Specification NOT tuned to significance** (PRD rule 9): reporting the weak
  RI result as-is.

## 2026-11-01 — Phase 3 code mapping

Built by `src/03_mapping.py`: `output/tables/code_mapping.csv` (+ `.md`).
Questions for Prof. Ma in `docs/questions_for_professor.md`.

- **8-row mapping**: 4 treated (gallium 81129290/81129990, germanium
  81129210/81129910), 1 main comparison (magnesium 81041100), 2 secondary
  comparison (indium 81129230/81129930), 1 exclude (germanium oxide 28256000).
- **Sources**: assignments from the proposal (s.4.1) transcribing MOFCOM/GACC
  Announcement No. 23 of 2023 via Deloitte China (2023).
- **Independent corroboration**: in-window median unit values match the metal
  labels (germanium ~$1,271-1,700/kg, gallium ~$347-406/kg, magnesium ~$3/kg,
  indium ~$217-450/kg, oxide ~$8/kg). The gallium/germanium label split
  (…290/…990 gallium vs …210/…910 germanium) is confirmed by price level, not
  guessed.
- **NEEDS_REVIEW rows: 0.** Every assignment is confirmed by the authoritative
  proposal and corroborated by unit values. Caveats recorded in the `notes`
  column (indium pre-trend; oxide mostly zirconium dioxide) rather than as
  open assignments.
- **Open item is expansion, not correction**: the treated group is thin (2
  metals). Question 1 to Prof. Ma asks for more uncontrolled comparison metals
  (must stay uncontrolled Jan 2021-Nov 2024, so not graphite/antimony/rare
  earths/tungsten). Awaiting his reply before adding any.

## 2026-11-01 — Verified: the August 2023 zeros are real, not a data gap

Phoenix asked to confirm that the "exactly zero for all four treated codes in
August 2023" pattern is genuine and not a missing-data artifact. Checked against
the raw file. It is real:

- **August 2023 is present and fully reported**: 82 rows, a normal monthly
  volume (Jun 107, Jul 115, Sep 77, Oct 77 rows).
- **Comparison and excluded codes trade normally in August 2023**: magnesium
  $44.3m (47 rows), indium 81129230 $7.1m, indium 81129930 $20k, germanium
  oxide $8.2m. So the month exists and is populated.
- **Only the four controlled Ga/Ge codes have zero rows** that month.
- **Staggered resumption** consistent with licences taking time: wrought
  germanium (81129910) resumes Sep 2023 (lag 1m), both gallium codes (81129290,
  81129990) Oct 2023 (lag 2m), unwrought germanium (81129210) Jan 2024 (lag 5m).

Conclusion: August 2023 is a genuine complete stop of controlled exports in the
first control month, not a gap. This is a substantive finding for Analysis A,
not noise. Guarded by a data-integrity test in `tests/test_panels.py`
(`test_august2023_zeros_are_real`).

## 2026-11-01 — Phase 2 cleaning and panels

Built by `src/02_clean.py`; log `output/logs/clean_log.md`; panels documented in
`data/processed/PANELS.md`; 15 tests pass (`tests/test_panels.py`).

- **Three panels written** to `data/processed/`:
  1. `china_product_month` — **balanced** 8 codes x 47 months = 376 rows (33
     filled zeros). Reconciles to the raw window total ($5.526bn).
  2. `china_product_dest_month` — observed, 4,414 rows.
  3. `importer_panel` — window, 17,935 rows (940 world rows, 922 China rows).
- **Zero/log rule applied and documented** (PANELS.md): genuine zeros kept as
  value=0; logs defined only on positives; unit_value only where quantity>0.
  This is the PRD default; PPML and log(1+x) deferred to robustness (Phase 7).
- **All 8 HS8 codes retained and tagged** by group; the exclude code
  (28256000) is kept for transparency and filtered by the analyses.
- **HS continuity resolved (Phase 1 follow-up).** Magnesium, 854470 and 900110
  have identical H5/H6 descriptions -> scope continuous, so **Analysis C
  products are unaffected** by the 2021/2022 revision. But 811292/811299 changed:
  H5 (2021) included **hafnium and rhenium**, dropped in H6 (2022+). These are
  cross-check bundles only (main Analysis A uses clean HS8 codes), so the impact
  is limited; 2021 bundle charts will carry a note.
- **Observation for Phase 4 (not a result yet).** In the balanced panel, all
  four treated codes show a July 2023 export spike then **exactly zero exports
  in August 2023** and near-zero after. Two implications to carry into Analysis
  A: (a) the effect is largely an **extensive-margin collapse** (value and
  quantity to zero), which the log spec cannot represent (zeros drop) -> PPML
  will matter more than usual here; (b) **unit value is undefined when quantity
  is zero**, so China's own export data cannot test the price-rise hypothesis in
  post-treatment months. The price story will lean on the pre-period rush and on
  importer-side evidence (Analyses B/C).

## 2026-11-01 — Phase 1 data audit

Full report: `output/logs/audit_report.md`. Figure:
`output/figures/01_china_exports_by_hs8.png`. Each PRD section-4 issue and the
**proposed** handling (awaiting Phoenix's approval before Phase 2):

- **Parsing trap (new, important).** The raw Comtrade CSVs have 47 header
  columns but 48 fields per row (trailing comma). Read naively, pandas uses the
  first column as an index and shifts every column left by one, silently
  corrupting everything. Fixed in `src/io_utils.py` by reading with
  `index_col=False, encoding='utf-8-sig'` and dropping the empty trailing
  column. All downstream reads go through this loader.
- **Config made importable.** Moved constants from `00_config.py` into
  `config.py`; `00_config.py` is now a thin runnable wrapper. Reason: a module
  name cannot start with a digit, so `import 00_config` is impossible.
- **China zero/missing months (PRD).** Within the window, treated unwrought
  germanium (81129210) is present in only 24/47 months and unwrought gallium
  (81129290) in 40/47; other treated codes near-complete. Zero-quantity rows:
  108 in window (197 full). Zero-value rows: 0. *Proposed:* main spec uses log
  of positive values; missing months are genuine (no export), handled by the
  zero rule in Phase 2; PPML and log(1+x) as robustness.
- **China quantity units (PRD).** No unit column. Implied unit values
  (value/quantity) are plausible as **USD per kg** for every code (magnesium
  ~3, germanium oxide median ~8, Ga/Ge metals hundreds-to-thousands). No code
  looks like tonnes. *Proposed:* treat value in USD, quantity in kg; still flag
  as an assumption. Do not compute unit values for the 108 zero-quantity rows.
- **China duplicates / country-iso3.** No duplicate (hs8,year,month,iso3) keys;
  every numeric country code maps to one iso3. No action.
- **Korea gap (PRD).** KOR is complete (47/47) for every product **inside the
  window**. The only missing KOR months are 2026-01..2026-08, outside the
  window. *Conclusion:* does not affect any analysis.
- **W00 reconciliation (PRD).** For all five products, the partner sum equals
  the W00 world total to within <1% in every reporter-month (median gap 0).
  *Proposed:* use W00 as the import denominator for China's share in B/C.
- **Comtrade duplicates (PRD).** No duplicate
  (reporter,partner,hs6,ym,flow) keys. No action.
- **Estimated weights (PRD).** Share of rows with estimated net weight: 810411
  22%, 811299 19%, 900110 18%, 854470 14%, 811292 10%. *Proposed:* B/C use
  trade value (little affected) as the headline; weight-based shares as a
  cross-check; exclude estimated weights in a robustness run.
- **HS revision (PRD).** All five products switch H5 (2021) -> H6 (2022+), i.e.
  the HS2017->HS2022 revision, not just 900110. Because 2021 is pre-treatment,
  the break sits in the pre-period. *Proposed:* confirm each 6-digit heading's
  scope is continuous across H5/H6 in Phase 2; mark the 2021/2022 step on the
  Analysis C charts.
- **Units/signs (Comtrade).** Quantity unit kg; no negative or missing
  primaryValue; trade value = primaryValue (cif) in USD. No action.

## 2026-11-01 — China HS8 export file delivered

Phoenix exported `export_control_metals_2021_202608.csv` (and a `.dta` copy)
from Stata into `data/raw/`; both set read-only. Header matches the PRD:
`hs8, year, month, country, value, quantity, iso3`. 6407 data rows, 2021-01 to
2026-08, 106 destinations.

- **8th HS8 code resolved (open question 1 closed).** The eight codes are the
  seven from the proposal plus **28256000 (germanium oxide)**. The proposal
  explicitly excludes this line (mostly zirconium dioxide, ~$7/kg), so it is
  mapped `group = exclude` in `00_config.py` and will be dropped from the
  analysis panels. Not a guess: file and proposal agree.
- **Sparse treated series flagged.** Row counts by code: 28256000=1263,
  81041100=3035, 81129210=65, 81129230=638, 81129290=118, 81129910=454,
  81129930=623, 81129990=211. Treated unwrought germanium (81129210) has only
  65 rows over 68 months x 106 destinations. The zero-month problem the proposal
  anticipated is real and will be quantified in the Phase 1 audit.

## Open questions (awaiting Phoenix / Prof. Ma)

1. **Event-study reference month.** Config uses June 2023 (PRD suggestion), not
   yet confirmed.
2. **"More controls" in Analysis A** — confirm the professor meant the
   destination-by-month fixed-effects version (Analysis A.3).
3. **Germanium share of fibre cost (theta).** Placeholder only until a sourced
   figure is supplied (Phase 6).
4. **Submission date and word limit** for the final thesis.
