# China's Gallium and Germanium Export Controls and Data-Center Hardware Supply Chains

Undergraduate thesis. Phoenix Xu Wai Yan, School of Economics and Management,
Tsinghua University. Supervisor: Prof. Ma Hong.

**Question.** Did China's August 2023 export controls on gallium and germanium
raise prices and divert trade, and what does this imply for data-center hardware
supply chains?

This repository holds all code and data for the empirical work. Every table and
figure is produced by a script in `src/`; nothing in `output/` is hand-edited.

## Status

Phase 0 (setup) complete. See `docs/decisions.md` for the running decision log
and `PRD.md` for the full brief.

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
.venv/bin/python src/00_config.py   # prints the window, event date, file list
```

A single-command `run_all.py` / `Makefile` will be added once the pipeline
scripts exist (later phases).

## Data

- **Comtrade importer files** (5 products x 6 years, 2021-2026) for DEU, JPN,
  KOR, USA. Present in `data/raw/`. Used for Analyses B and C and as a
  cross-check for A.
- **Placebo importer files** (854442 and 854449, 2021-2024) for the same four
  reporters, used in the Analysis C placebo comparison, which is pending Prof.
  Ma's approval.
- **China HS8 export extract** (`export_control_metals_2021_202608.csv`) — the
  main dataset for Analysis A. Not yet supplied; drop it into `data/raw/` when
  available. Scripts look for it by name and fail with a clear message if absent.

Values are assumed to be US dollars and weights kilograms; this is verified, not
trusted, in the audit (Phase 1).
