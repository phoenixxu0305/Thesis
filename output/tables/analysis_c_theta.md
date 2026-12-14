### Germanium share of bare optical fibre cost (theta)

theta = (germanium use x fibre share / world fibre-km) x germanium price / bare fibre price. Low: 23% share and 537M fibre-km; high: 33% and 480M; central: midpoints. Order-of-magnitude estimate combining 2019 to 2023 inputs. Bare fibre only (HS 900110); cable (854470) has a smaller share. Sources and quotes in `analysis_c_theta_sources.csv`.

theta, base 173 t germanium use:

| fibre_price   |    low |   central |   high |
|:--------------|-------:|----------:|-------:|
| fibre_3.65    | 0.0263 |    0.0338 | 0.0422 |
| fibre_4.50    | 0.0213 |    0.0274 | 0.0342 |

Implied bare fibre cost change (%) = theta x germanium price rise, other costs fixed. An accounting identity, not an estimated response:

|   ge_price_rise_pct |   low_fibre_3.65_pct |   central_fibre_3.65_pct |   high_fibre_3.65_pct |   low_fibre_4.50_pct |   central_fibre_4.50_pct |   high_fibre_4.50_pct |
|--------------------:|---------------------:|-------------------------:|----------------------:|---------------------:|-------------------------:|----------------------:|
|                  25 |                 0.66 |                     0.84 |                  1.05 |                 0.53 |                     0.69 |                  0.85 |
|                  50 |                 1.31 |                     1.69 |                  2.11 |                 1.06 |                     1.37 |                  1.71 |
|                 100 |                 2.63 |                     3.38 |                  4.22 |                 2.13 |                     2.74 |                  3.42 |

Unverified inputs (quoted correctly, but the source has a gap): `ge_use_t` (The fiche does not say which of its references gives 173 t.); `fibre_share_low` (Page undated, marked 'This is a temporary version'; no source given for Figure 9.); `fibre_share_high` (Chart sources: Merchant Research (2022) and StrategyR (2022), paid market reports.).

Full grid, including the 140 t production sensitivity, in `analysis_c_theta.csv`.
