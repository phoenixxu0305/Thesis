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
