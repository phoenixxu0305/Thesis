# Results notes

Plain-language notes for me to rewrite in my own voice. Every number is tagged
with the script and table or figure it comes from. Nothing here is final text.

## Analysis A: China's exports of controlled gallium and germanium

Source: `src/04_analysis_a.py`. Tables `output/tables/analysis_a_baseline.csv`
and `analysis_a_destination.csv`. Figures `output/figures/04_es_*.png`.

### The descriptive fact comes first

China's recorded exports of all four controlled codes rose in July 2023, the
month between the announcement and the effective date, then fell to exactly zero
in August 2023, and resumed between one and five months later as licences were
presumably issued (verified against the raw file, logged in `docs/decisions.md`).
The event-study figures show this clearly for export value: a spike in July 2023
and a sharp fall afterwards, relative to the comparison metals
(`04_es_value_ppml.png`).

### The headline regression numbers

Treated is the four gallium and germanium codes; the comparison is magnesium and
indium together. All models have product and month fixed effects. Coefficients
are on Treated x Post (from `analysis_a_baseline.csv`, comparison = both):

- Log export value fell by about 64% among the months with positive trade
  (beta = -1.03, cluster SE 0.40). Log export quantity fell by about 67%
  (beta = -1.12, cluster SE 0.27).
- In levels, which keep the zero months, PPML export value fell about 30%
  (beta = -0.36) and quantity about 45% (beta = -0.60).
- The unit value, our price proxy, did not move in a detectable way: beta =
  +0.07 (about +7%), with a cluster p-value of 0.79. China's own export data do
  not show a price rise. They cannot show one in the months with zero exports,
  because a unit value needs a positive quantity.

### Why the level effect is smaller than the proportional effect

The log models drop the zero months, so they measure the fall among months that
still had trade. The PPML models keep the zeros but are dominated by the largest
flow, wrought germanium, which recovered within a month or two. So the average
level effect over the 16 post-months is smaller than the sharp initial drop. The
event study, not the single post-average, is where the story is.

### Inference: be careful, there are only seven products

With seven products the cluster-robust p-values are not trustworthy. The
randomization-inference p-values, which re-assign the treated label across all
35 ways of choosing four of seven products, are the honest guide
(`analysis_a_baseline.csv`, column `p_ri`):

- Log quantity: RI p = 0.057. Log value: RI p = 0.086. These are marginal.
- PPML value and quantity: RI p = 0.74 and 0.71. Under relabeling, level effects
  this large are common, so they are not distinguishable from noise.

Plainly: the proportional decline in trade is suggestive and borderline by the
exact test; the level decline is not statistically distinguishable from noise
given how few products we have. This matches the proposal's caution that the
design is small by construction.

### Destination cross-check (more controls)

With product-destination and destination-by-month fixed effects, on a panel
balanced over trading pairs (`analysis_a_destination.csv`):

- The extensive margin (PPML, keeps zeros) shows a large fall: value about -54%
  (beta = -0.77) and quantity about -55% (beta = -0.80).
- The intensive margin (log, surviving trades only) shows no fall: log value
  about +50% and log quantity about +1%, neither significant.
- Read together: the controls worked by stopping shipments to destinations
  altogether, not by shrinking the shipments that continued. The same few-cluster
  caveat applies, so this is a controlled cross-check, not a sharper number.

### Pre-trends

The value event study is roughly flat before July 2023, which is reassuring. The
quantity event study wanders somewhat above zero before the event, so the
quantity pre-trend is not clean and its post-estimate should be read with that in
mind (`04_es_quantity_ppml.png`).

### One-line summary

There is clear descriptive evidence of a July 2023 export rush and an August 2023
stop, and suggestive but not conclusive regression evidence of a fall in exports,
driven by shipments stopping rather than shrinking, with no detectable change in
China's own export prices. The weak formal significance is a feature of having
only two treated metals, not a sign that nothing happened.

## Analysis B: China's share of importers' imports

Source: `src/05_analysis_b.py`. Tables `output/tables/analysis_b_*.csv`;
figures `output/figures/05_share_*.png`. Descriptive only. The 811292 and 811299
codes bundle gallium and germanium with other metals, so a share change is a
signal, not a clean measure.

The pipeline reproduces the proposal's 2021 exposure table exactly (China's
share of 811292: Korea 85%, Germany 39%, Japan 27%, United States 7%), which is
a useful check that the China and world figures are read correctly.

### The change in China's share is mixed, not a uniform move away

From `analysis_b_prepost_shares.csv` (value share, pre 2021-01 to 2023-07 vs
post 2023-08 to 2024-11):

- Unwrought bundle (811292): Japan fell from 27.5% to 15.7% (-11.8pp), and its
  top supplier flipped from China to Brazil (`analysis_b_top5_partners.csv`).
  Korea rose from 86.8% to 93.7% (+6.8pp). Germany and the US barely moved
  (+2.8pp, +3.9pp), and the US figure is dominated by Brazil and Chile, which
  are other metals in the bundle.
- Articles bundle (811299): Japan fell sharply, from 68.2% to 27.3% (-41.0pp),
  while Korea rose from 43.5% to 74.1% (+30.6pp). These markets are small
  (Japan's world imports roughly halved from $61m to $30m), so part of the swing
  is volatility in a thin market.
- Magnesium, the comparison, is almost flat for every importer (Japan and Korea
  near 99% throughout), which is the expected stable baseline.

So Japan looks like it diversified away from China, Korea concentrated further on
China, and Germany and the US changed little. There is no single direction. The
bundling means some of this reflects metals other than gallium and germanium.

### China's own exports to the four importers (the direct check)

Source: `analysis_b_china_exports_to_importers.csv`, figure
`05_china_exports_to_importers.png`. This uses China's clean controlled HS8
codes by destination, so it says directly whether shipments to each importer
stopped, without the bundle problem.

Controlled gallium and germanium exports from China, pre vs post:

- Germany: $46.3m to $19.7m (-57%), active months 31 to 14.
- Japan: $38.3m to $7.8m (-80%), active months 31 to 11.
- Korea: $5.0m to $2.4m (-51%), active months 31 to 13.
- United States: $17.1m to $0.0m (-100%), active months 29 to 0.

The United States is the clean case. China shipped no controlled gallium or
germanium to the US in any of the 16 post-months, while it continued to ship
magnesium, indium and germanium oxide to the US over the same period (verified
against the raw file, guarded by a test). So the stop is specific to the
controlled metals and specific to the US, and it predates the December 2024 US
ban by more than a year. For Germany, Japan and Korea the controlled flow fell
but did not stop, and partly resumed. This is the most direct evidence in the
thesis that the controls bit, and that they bit the US hardest.

### Mirror check

`analysis_b_mirror_check.csv` compares importer-reported imports from China with
China-reported exports to that importer, summing China's HS8 codes to the HS6
bundle. Korea's two sources line up closely (ratio about 1.1 before and after),
and the US is stable (about 6). Germany's ratio rose from 3.1 to 13.4 and Japan's
from 4.6 to 10.5, meaning China's reported exports to them fell faster than their
reported imports from China. This is consistent with rerouting through third
countries, but it is confounded: China's clean codes exclude niobium and
vanadium that the importer bundle includes, and importers value imports CIF while
China values exports closer to FOB. I report it as a suggestive signal only.

## Analysis C: optical fibre

Source: `src/06_analysis_c.py`. Tables `output/tables/analysis_c_fibre_*.csv`;
figures `output/figures/06_share_*.png`. Descriptive, no causal language. There
is no comparison group and fibre prices are not observed, so a change in the
chart does not prove the controls caused it, and a flat chart would not prove
they had no effect.

China's share of import value, pre vs post (`analysis_c_fibre_prepost.csv`):

- Optical fibre (900110): the United States fell from 15.7% to 4.2% (-11.5pp)
  and Korea from 60.9% to 51.8% (-9.0pp). Germany fell a little (9.8% to 6.2%)
  and Japan was flat (11.4% to 12.0%).
- Fibre cable (854470): Germany fell from 25.0% to 17.2% (-7.8pp); Japan, Korea
  and the US were roughly flat.

So in optical fibre the clearest moves are the United States and Korea buying
less from China, and in fibre cable it is Germany. These are descriptions, not
effects of the controls. Germanium is a small part of fibre cost, there is no
control group, and the same period saw broad US and China technology tension, so
the fibre shifts cannot be attributed to the gallium and germanium controls.

**Germanium share of fibre cost (theta): placeholder.** The proposal's
pass-through sketch needs germanium's share of fibre cost. No verified figure is
available yet, so it is left blank and the calculation is not run. Awaiting a
source from Prof. Ma (question 7).

### What this can and cannot say for data-center hardware

The metals evidence (Analysis A and the direct export check in Analysis B) shows
China's controlled gallium and germanium exports fell and, for the US, stopped.
The fibre evidence here shows some importers bought less fibre from China after
the controls, most visibly the US in optical fibre. Linking the two is
reasonable to raise but not to assert: the fibre shifts are small, uncontrolled,
and coincide with other events. The honest statement for the data-center
hardware section is that the upstream shock is clear while the downstream fibre
signal is weak and ambiguous, which is itself consistent with germanium being a
minor cost share and buyers drawing on inventories.
