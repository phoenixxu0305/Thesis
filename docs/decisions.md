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

## Open questions (awaiting Phoenix / Prof. Ma)

1. **8th HS8 code.** The PRD says the China export extract has 8 HS8 codes; the
   proposal lists 7. The 8th will be identified from the actual file and flagged
   `NEEDS_REVIEW`. Do not guess it.
2. **Event-study reference month.** Config uses June 2023 (PRD suggestion), not
   yet confirmed.
3. **"More controls" in Analysis A** — confirm the professor meant the
   destination-by-month fixed-effects version (Analysis A.3).
4. **Germanium share of fibre cost (theta).** Placeholder only until a sourced
   figure is supplied (Phase 6).
5. **Submission date and word limit** for the final thesis.
