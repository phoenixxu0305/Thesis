# Processed panels

Built by `src/02_clean.py` from `data/raw/`, trimmed to the thesis window
(2021-01 to 2024-11). Do not hand-edit; regenerate with `python src/02_clean.py`.

## Zero / log rule

A product-month with no recorded export is a **genuine zero**, not a dropped
row. In the balanced China product-month panel these appear as `value = 0`,
`quantity = 0`. `log_value` and `log_quantity` are defined only where the level
is strictly positive and are `NaN` otherwise. The main (log) specification uses
these, so zero rows fall out of the log regressions but remain in the panel for
PPML and `log(1 + x)` robustness. `unit_value = value / quantity` only where
`quantity > 0`.

## Files

### 1. `china_product_month.parquet` (+ `.csv`)
China's exports summed over destinations. **Balanced**: 8 HS8 codes x 47 months
= 376 rows. 33 product-months are filled zeros.

Keys: `hs8`, `ym`. Columns include `value`, `quantity`, `n_destinations`,
`metal`, `group`, `treated`, `unit_value`, `log_value`, `log_quantity`,
`log_unit_value`, `post`, `k`, `year`, `month`.

All 8 HS8 codes are kept and tagged by `group` (treated / comparison_main /
comparison_secondary / exclude). The `exclude` code 28256000 (germanium oxide)
is retained for transparency; analyses filter it out.

### 2. `china_product_dest_month.parquet`
China's exports by destination. **Observed rows only** (4,414), keys `hs8`,
`iso3`, `ym`. Same derived columns. Used for the destination fixed-effects
version of Analysis A, which sets its own estimation sample.

### 3. `importer_panel.parquet`
Importers' imports, keys `reporterISO`, `hs6`, `partnerISO`, `ym` (40,317 rows
in window: 17,935 for the five original products, the rest for the placebos
854442 and 854449, pending Prof. Ma's approval). `value` is `primaryValue` (USD), `weight` is `netWgt` (kg). Flags
`is_world` (W00 total) and `is_china`. Also `isNetWgtEstimated`,
`classificationCode`, `unit_value`, `post`, `k`. Used for China import shares in
Analyses B and C.

## Reconciliation

Total export value in panels 1 and 2 equals the raw China window total. The
importer world-row total equals the raw world total. Checked by
`tests/test_panels.py`.
