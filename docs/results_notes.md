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
