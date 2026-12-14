# China's Gallium and Germanium Export Controls and Data-Center Hardware Supply Chains

Undergraduate thesis. Phoenix Xu Wai Yan, School of Economics and Management,
Tsinghua University. Supervisor: Prof. Ma Hong.

**Question.** Did China's August 2023 export controls on gallium and germanium
raise prices and divert trade, and what does this imply for data-center hardware
supply chains?

This repository holds all code and data for the empirical work. Every table and
figure is produced by a script in `src/`; nothing in `output/` is hand-edited.

## Status

Phases 0 to 8 done (Phase 8 on 14 December 2026). **Phase 9 (final checks)
is next.** Submission deadline 15 December 2026, noon. Read `PRD.md` for the
brief, `docs/decisions.md` (newest first) for every choice made and why, and
`docs/results_notes.md` for the plain-language results and the draft results
text (sections 5.1 to 5.6).

Thesis figures and tables: `output/thesis/` (see `output/thesis/INDEX.md`).

Open items:
- Still pending Prof. Ma: event-study reference month (June 2023 in use), the
  Analysis C placebo, germanium share of fibre cost (placeholder),
  "more controls" meaning. See `docs/questions_for_professor.md`.
- Wild cluster bootstrap (PRD Phase 4, "if feasible") not run.
- Use `run_all.py` for thesis numbers: it fixes threads and the hash seed so
  every run is byte-identical. Scripts run alone can differ in the 4th decimal.
- The latest work is on branch `phase-8`.

## Layout

```
thesis/
  PRD.md                   the brief
  requirements.txt
  src/                     numbered pipeline scripts
    00_config.py           paths, dates, code lists, constants
    01_audit.py            data audit            (Phase 1)
    02_clean.py            build analysis panels (Phase 2)
    03_mapping.py          HS code -> metal -> group (Phase 3)
    04_analysis_a.py       event study (main)    (Phase 4)
    05_analysis_b.py       China import shares   (Phase 5)
    06_analysis_c.py       optical fibre check   (Phase 6)
    07_robustness.py       robustness checks     (Phase 7)
    08_make_tables_figures.py                    (Phase 8)
  data/
    raw/                   original files, read-only, never edited
    processed/             cleaned panels (built by 02_clean.py)
  output/
    tables/  figures/  logs/
  docs/
    proposal/              proposal of record (FINAL)
    decisions.md           decision log
    results_notes.md       plain-language result notes
  tests/
```

## Setup

System Python was 3.9; the project uses Python 3.12 in a local venv.

```bash
# from the repo root
python3.12 -m venv .venv            # or: /opt/homebrew/bin/python3.12
.venv/bin/python -m pip install -r requirements.txt
```

## Running

```bash
.venv/bin/python run_all.py              # everything from data/raw, then the tests
.venv/bin/python run_all.py --from 04    # start at a later step
.venv/bin/python run_all.py --no-tests
```

Steps run in order: 00 config, 01 audit, 02 panels, 03 mapping, 04 to 06
analyses, 07 robustness, 08 thesis figures and tables. About one minute.

## Data

- **Comtrade importer files** (5 products x 6 years, 2021-2026) for DEU, JPN,
  KOR, USA. Present in `data/raw/`. Used for Analyses B and C and as a
  cross-check for A.
- **Placebo importer files** (854442 and 854449, 2021-2024) for the same four
  reporters, used in the Analysis C placebo comparison, which is pending Prof.
  Ma's approval.
- **China HS8 export extract** (`export_control_metals_2021_202608.csv`) — the
  main dataset for Analysis A, exported from Stata by Phoenix (a `.dta` copy
  sits beside it).
- **USGS and USITC source PDFs** for the abundance control, in
  `docs/sources/`. Values transcribed into `src/config.py` with pages.

Values are assumed to be US dollars and weights kilograms; this is verified, not
trusted, in the audit (Phase 1).
