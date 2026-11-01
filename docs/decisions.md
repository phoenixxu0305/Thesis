# Decision log

Running record of decisions, with date and reason. Every dropped row and every
specification choice goes here. Newest entries at the top.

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
