# Results notes

Plain-language notes for me to rewrite in my own voice. Every number is tagged
with the script and table or figure it comes from. Nothing here is final text.

## Draft results text (Phase 8, 14 December 2026)

Draft paragraphs for the results chapter, to rewrite in my own words. Figure and
table numbers refer to `output/thesis/` (built by
`src/08_make_tables_figures.py`; `output/thesis/INDEX.md` gives the source CSV
for each). A tag such as [T1] means Table 1, [F2] Figure 2. Numbers not in a
thesis table carry the CSV name.

### 5.1 China's exports of the controlled metals

The controls left a clear mark on China's export records. Exports of the four
controlled gallium and germanium codes rose in July 2023, the month between the
announcement and the effective date. In August 2023 all four codes recorded no
exports at all, while magnesium and indium traded normally [F1;
robustness_staggered_timing.csv]. Exports restarted at different times:
wrought germanium in September 2023, both gallium codes in October 2023, and
unwrought germanium in January 2024. This pattern is consistent with licences
being issued gradually, although the data cannot show the licensing itself.

Table 1 puts a size on the change. Relative to magnesium and indium, export
quantity in months with trade fell by about 67% after August 2023 (log
coefficient -1.11) and export value by about 64% (-1.03) [T1;
analysis_a_by_comparison.csv]. With only seven products, conventional standard
errors are unreliable, so I judge significance by randomization inference,
which reassigns the treated label across all 35 possible groups of four. The
p-values are 0.057 for quantity and 0.086 for value [T1]. The evidence for a
proportional fall is therefore suggestive but not conclusive at the 5% level.

Measured in levels, the fall is smaller and not distinguishable from chance
(PPML value -0.36, randomization p 0.743) [T1]. The level estimates are
dominated by the largest flows. Wrought germanium, two thirds of treated export
value, restarted in September 2023 at only $1,520 and first returned to its usual
level (a median of $3.6m a month before the controls) in December 2023.
Magnesium exports are about five times indium's over the sample, so magnesium
sets the comparison [china_product_month.parquet].
The event study shows where the effect sits. There is a sharp drop in the
months right after the controls and a partial recovery during 2024 [F2].

The product-by-destination version points to the mechanism. Once destinations
that ever traded a product are kept with their zero months, exports fall by
about 54% in value and 55% in quantity (PPML). Among shipments that still went
ahead, the change is close to zero (log quantity +0.01) [analysis_a_destination.csv].
The controls worked mainly by stopping shipments, not by making them smaller.

I find no evidence of a price rise in China's export data. The unit-value
estimate is +0.07, with a randomization p-value of 0.857 [T1]. Some records
show a value but no quantity. Giving them a quantity at a low and a high price
moves the estimate only within +0.06 to +0.08 [T2]. This test has a clear limit.
A unit value needs a positive quantity, so it says nothing about prices in the
months when exports stopped.

### 5.2 How much the comparison group matters

The two comparison metals behave differently before the controls. Against
magnesium, the treated codes trend upwards: about +0.27 log points a year in
value and +0.33 in quantity [analysis_a_pretrend_tests.csv]. Against indium,
the log trends are close to zero, but the level trends are negative. If the
upward trend against magnesium had continued, it would hide part of the fall
rather than create it. The main specification keeps both metals. Table 1 shows
why: the quantity fall appears against each metal alone (-1.25 against
indium, -1.01 against magnesium), but the other outcomes depend on the choice
[T1].

A further check asks whether metals that China dominates simply moved
differently after August 2023. Adding China's share of world production
interacted with Post leaves the quantity estimate almost unchanged (-1.09) but
weakens its randomization p-value to 0.143 [T3]. The control is only identified
from two contrasts, gallium against germanium and magnesium against indium. Its
own coefficient should not be read as an effect of abundance.

### 5.3 Robustness

The proportional fall in quantity survives every check in Table 4 and Figure 5.
It stays between -0.87 and -1.25 whichever product is dropped, and
excluding July 2023 changes almost nothing [T4; F5]. Two checks weaken it.
Treating July 2023 as the event month gives -0.89 (p 0.086), because the export
rush is then counted as controlled-period trade. The level result depends on
magnesium: without it, PPML value falls by 1.57 log points [T4]. A log(1 + x)
model gives larger falls, but its size depends on the units, so I do not use
it as evidence of magnitude.

### 5.4 Importers' sourcing

China's exports of the controlled codes to the United States stopped entirely.
None were recorded in any of the 16 months after August 2023, against 29 of
31 months before [T6]. This happened more than a year before the December 2024
US ban [CITATION TO ADD, not yet verified: MOFCOM Announcement No. 46 (2024),
3 December 2024, banning gallium and germanium exports to the United States]. Exports to Japan fell by 60% per month, to Germany by 17% and to South
Korea by 5% [T6].

On the import side the picture is mixed [T5; F3]. Japan moved away from China:
China's share of its unwrought imports (HS 811292) fell from 27.5% to 15.7%,
and of articles (811299) from 68.2% to 27.3%. South Korea moved the other way,
from 86.8% to 93.7% and from 43.5% to 74.1%. Both codes also contain indium,
niobium and vanadium, so these shares are signals rather than clean measures
of gallium and germanium trade. Magnesium, the comparison product, barely moves
in Japan and South Korea, where China already supplies almost all imports, but
China's share in Germany rises by 8.6 points [T5].

### 5.5 Optical fibre and data-center hardware

Germanium matters for data centers mainly through optical fibre, where it is a
dopant in the glass core. If the controls had tightened germanium supply
enough to affect fibre makers, China's share of fibre trade might have shifted.
The evidence is weak. China's share of optical fibre imports (HS 900110) fell
in the United States (15.7% to 4.2%), South Korea (60.9% to 51.8%) and Germany
(9.8% to 6.2%), and its share of German fibre cable imports (854470) fell from
25.0% to 17.2% [T7]. Against two copper-cable products without germanium, 4 of
the 8 fibre series moved more than both placebos [T7; F4]. However, the three
optical-fibre falls began before the July 2023 announcement [F4], and the
placebo choice is still awaiting my supervisor's approval.

For data-center supply chains, the careful reading is this. The controls
clearly disrupted upstream trade in germanium and gallium. Shipments stopped,
then restarted under licence, and the United States was cut off. I find no
clear sign that this passed through to fibre trade within the sample. That
does not show there was no effect. Germanium is a small share of fibre cost
(below), and fibre prices are not observed directly.
US-China technology tensions over the same period offer other explanations for
shifts in fibre sourcing. The results support a statement about upstream
exposure and concentration risk, not a measured downstream price effect.

How large could the cost effect be? I estimate germanium's share of the cost
of bare optical fibre from five published inputs [T8; analysis_c_theta.csv].
World germanium use was about 173 t in 2020 (BRGM, 2023). Optical fibre takes
23% (SCRREEN3, n.d.) to 33% (BRGM, 2023) of it. World fibre demand was about
480 million fibre-km in 2019 (CRU, 2020) and 537 million in 2023 (CRU, as
reported by STL, 2025). This gives roughly 0.07 to 0.12 grams of germanium per
fibre-km. At the 2022 germanium metal price of $1,294 per kg (USGS, 2025), that
costs about 10 to 15 US cents. Against a bare fibre price of $3.65 per fibre-km
in mid-2023 (CRU, 2023), germanium is about 3.4% of the cost, with a range of
2.6% to 4.2%. At the more typical July 2022 price of $4.50 (CRU, 2022), the
share is about 2.7% [T8].

The implication follows directly. Holding other costs fixed, a 50% rise in
the germanium price would raise the cost of bare fibre by about 1.7%, and a
doubling by about 3.4% [T8]. This is an accounting calculation, not an
estimated price response. A cost change of that size would be hard to detect
in trade unit values, which fits the weak fibre results above.

The estimate is an order of magnitude, and five caveats apply. First, it
combines inputs from 2019 to 2023. Second, the base is germanium use; with
primary production (140 t, USGS) instead, the share at $3.65 falls to about
2.7% [T8 note; analysis_c_theta.csv]. Third, 2023 Chinese fibre prices were at multiyear lows (CRU, 2026),
which raises the share. Fourth, fibre makers buy germanium tetrachloride, not
metal, and it probably costs more per kg of germanium, so the share is likely
somewhat understated. Fifth, it applies to bare fibre (HS 900110). For fibre
cable (854470) germanium's share is smaller still. Three inputs rest on
sources with gaps: the 173 t figure (the BRGM fiche does not say where it
comes from), the 23% (the SCRREEN3 factsheet is undated and gives no source)
and the 33% (from paid market reports cited by BRGM). None of these could move
the share far enough to change the conclusion.

References for the cost-share estimate (APA 7; quotes checked against each
source on 14 December 2026):

- Finch, M. (2020, January 23). *Optical fibre and cable industry review*. CRU
  Group. https://www.crugroup.com/en/communities/thought-leadership/2020/optical-fibre-and-cable-industry-review/
- Finch, M. (2022, October 4). *Bare fibre prices: Recent trends and CRU's
  outlook*. CRU Group. https://www.crugroup.com/en/communities/thought-leadership/2022/bare-fibre-prices-recent-trends-and-cru-s-outlook/
- Patidar, V. (2026, May 27). *CRU introduces monthly optical fibre price
  reporting in response to market volatility*. CRU Group. https://www.crugroup.com/en/communities/thought-leadership/2026/cru-introduces-monthly-optical-fibre-price-reporting-in-response-to-market-volatility/
- Picault, M., Pujol, E., Lai, F., Jegard, T., Hidalgo, V., & Boubault, A.
  (2023, December). *Germanium (Ge): Fiche de criticité* [Fiche substance].
  BRGM, OFREMI. Retrieved December 14, 2026, from
  https://mineralinfo.fr/sites/default/files/2025-06/Fiche_Ge_2023_publique_TA.pdf
- SCRREEN3. (n.d.). *Germanium factsheet* [Temporary version]. Retrieved
  December 14, 2026, from https://scrreen3.flexx.camp/factsheet-687
- STL. (2025, November 6). *Earnings presentation Q2 FY26* [Slide 12, data from
  CRU TCMO August 2025]. https://stl.tech/wp-content/uploads/2025/11/Earnings-call_Presentation-Q2_FY26.pdf
- Tolcin, A. C. (2025, July). Germanium. In *2022 minerals yearbook* (advance
  release). U.S. Geological Survey.
- Wang, C. (2023, July 5). *China Mobile tender awards released within a month
  since the announcement*. CRU Group. https://www.crugroup.com/en/communities/thought-leadership/2023/china-mobile-tender-awards-released-within-a-month-since-the-announcement/

### 5.6 Limitations to state

- Only four treated codes and three comparison codes [code_mapping.csv], so
  inference rests on randomization with a smallest possible p-value of 0.029
  [T1 note].
- The comparison metals have their own pre-trends, in opposite directions.
- Unit values cannot be computed in the months when exports stopped.
- HS 811292 and 811299 bundle gallium and germanium with other metals.
- Many importer weights are estimated; some series have no reported weights at
  all, including all US fibre weights [robustness_estimated_weights.csv].
- Mirror data, CIF versus FOB valuation and re-exports make importer and
  exporter records differ.
- The fibre placebo and event-study reference month await Prof. Ma's approval.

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
  *[Corrected 2026-12-14, Phase 9: -1.12 should read -1.11 (exact -1.1150; Table 1)]*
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
*[Corrected 2026-12-14, Phase 9: wrought germanium restarted in September 2023 at only $1,520 and first returned to its usual level (median $3.6m a month) in December 2023, so 'within a month or two' overstates the recovery]*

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

### Pre-period test, indium and magnesium separately

Source: `src/04_analysis_a.py`, tables `analysis_a_pretrend_tests.csv` and
`analysis_a_pretrend_coefs.csv`, figure `04_pretrends_by_comparison.png`. The
leads are January 2021 to May 2023 against June 2023. July 2023 is left out of
the test because it follows the announcement.

The two comparison metals tell different stories before the event.

- **Against magnesium the treated codes trend upward.** The linear pre-trend is
  +0.27 a year for log value and +0.33 for log quantity (cluster p 0.001 and
  0.005), and +0.31 for PPML value. No single log lead is significant, but the
  averages rise from about -0.2 in 2021 to +0.1 in early 2023 for log value. The
  exact randomization p-value for both log slopes is 0.2, which is the smallest
  value five assignments allow, so randomization alone cannot settle it. For
  the PPML value slope it is 0.6.
- **Against indium the log outcomes are flat.** The log value and log quantity
  slopes are -0.01 and -0.02 a year (cluster p 0.87 and 0.85). The PPML slopes
  are negative, -0.20 for value and -0.17 for quantity (cluster p 0.0002 and
  0.012, randomization p 0.40 and 0.53).
- **Unit values against magnesium are not usable as a pre-period check.** Eight
  of 29 leads are significantly negative, all between November 2021 and late
  2022. This is magnesium's own price spike: its unit value rose from about
  $2.6/kg in early 2021 to about $7/kg between October 2021 and May 2022. Against
  indium only 2 of 29 unit-value leads are significant and the slope is flat.
- **The pooled PPML results are in effect a magnesium comparison.** Magnesium's
  exports are about ten times indium's by value, so the pooled PPML leads match
  the magnesium-only leads almost exactly. The PPML quantity leads are all
  positive in both, which suggests June 2023 was a low month for treated
  quantity and inflates every lead.
  *[Note 2026-12-14, Phase 9: not an error. Magnesium is 9.6 times indium before the controls, the period these leads cover; over the whole sample it is 5.3 times]*
- **The joint tests do not add much.** The heteroskedasticity-robust Wald test
  rejects for every PPML outcome, but the randomization p-values for the same
  statistic are between 0.53 and 1.0. Relabelled placebo groups produce equally
  large statistics, so the robust test is over-rejecting and should not be
  quoted as evidence of a pre-trend.

Plainly: the log value and quantity results look clean against indium and
trend upward against magnesium. If that upward trend had continued, the
magnesium-only and pooled estimates would understate the decline rather than
create it. The negative PPML trend against indium works the other way and
would overstate a level decline. With five or six products none of these tests
is strong.

### All three comparison groups in one table

Magnesium and indium both stay in the main comparison. The table
`analysis_a_by_comparison.md` (from `src/04_analysis_a.py`) shows the same
model against both, indium only and magnesium only, each with its own exact
randomization p-value.

- The fall in log quantity shows up against every group: -1.12 (both), -1.25
  (indium only), -1.01 (magnesium only). RI p-values are 0.057, 0.067 and 0.2.
  The last two are the smallest values those tests can produce, so no group can
  do better by randomization.
  *[Corrected 2026-12-14, Phase 9: -1.12 should read -1.11 (exact -1.1150; Table 1)]*
- Log value is much weaker against magnesium alone (-0.47, RI p 0.6) than
  against indium alone (-1.38, RI p 0.067).
- The unit value changes sign. It is -0.155 against indium and +0.515 against
  magnesium. The magnesium figure reflects magnesium's own price swings
  (its unit value tripled between October 2021 and May 2022), not a clear rise
  in gallium and germanium prices. With magnesium alone the RI p is 0.4.

The groups pull in different directions, which is why the main specification
keeps both.

### Bounding the price where quantity is missing

Some rows in China's data have a value but a quantity of zero, so no price can
be read from them. Following Prof. Ma's suggestion, each such row is given a
quantity at a low price and at a high price, the 5th and 95th percentile of
that code's own prices from January 2021 to July 2023. The unit-value
regression is then re-run at each bound (`analysis_a_price_bounds.md`).

- There are 104 such rows. Together they are at most 0.5% of any code's
  export value, so they barely matter.
- Against both comparison groups, the unit-value effect is +0.069 as recorded
  and lies between +0.062 and +0.078 across the two bounds. RI p is 0.86 to
  0.89. The "no detectable price change" result does not depend on these rows.
- Indium only: -0.161 to -0.146. Magnesium only: +0.507 to +0.523.
- Months in which a code exported nothing at all (33 product-months, value
  also zero) have no price to bound. They stay missing. This includes the
  August 2023 stop, so the bounds cannot tell us what the price was when
  exports stopped.

### Abundance control

This checks whether metals China dominates simply moved differently after
August 2023, whatever their treatment status. The control is China's share of
world production of each metal, times Post (`analysis_a_abundance.md`, from
`src/04_analysis_a.py`; shares with sources and pages in
`metal_characteristics.csv`).

The shares are gallium 98.4%, magnesium 88.9%, indium 67.1% (all 2022) and
germanium 67.9% (**2020**, the latest year USGS gives; it reports none for 2021
or 2022). A second version sets germanium to 60% for 2022, a figure from a US
International Trade Commission briefing that itself relies on news reports.

How much the control varies. It takes only four values. After removing product
and month effects, its correlation with Treated x Post is 0.31 (0.15 with
germanium at 60%), so the two are not the same thing and the regression can
separate them.

What happens to the main result, against both comparison groups (main version,
without and then with the control):

- Log quantity barely moves: -1.12 to -1.09. The RI p-value rises from 0.057
  to 0.143.
  *[Corrected 2026-12-14, Phase 9: -1.12 should read -1.11 (exact -1.1150; Table 1)]*
- Log value shrinks a little: -1.03 to -0.81 (RI p 0.086 to 0.171).
- PPML value grows: -0.36 to -0.99. PPML quantity: -0.60 to -0.70. Neither is
  distinguishable from the randomization null (RI p 0.43 and 0.31).
- The unit value rises from +0.07 to +0.26 (RI p 0.086). This is the one
  estimate the control moves a lot, and it should not be read as a price
  effect on its own.
- With germanium at 60% the picture is the same: log quantity -1.11, log value
  -0.92, PPML value -1.38, unit value +0.18 (RI p 0.46).

One thing to understand before quoting the control's own coefficient. With
only four metals, it is estimated from just two contrasts: gallium against
germanium, and magnesium against indium. With a single comparison metal it
comes only from gallium against germanium. So it picks up anything that made
those metals differ after August 2023, not only how much China dominates them.
Read it as a check on the Treated x Post estimate, not as a finding about
abundance.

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
  (Japan's world imports were about $1.9m a month before and after), so part of
  the swing is volatility in a thin market. Correction, 2 November 2026: an
  earlier version said Japan's imports roughly halved from $61m to $30m. Those
  were totals over 31 and 16 months, so that was wrong.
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

Controlled gallium and germanium exports from China, pre vs post, as a monthly
average. The pre period is 31 months and the post period is 16, so totals cannot
be compared. Correction, 2 November 2026: an earlier version gave changes in
totals (-57%, -80%, -51%), which overstated the falls for Germany, Japan and
Korea. The United States figure is unaffected.

- Germany: $1.49m to $1.23m a month (-18%), trading in 31 of 31 months before
  and 14 of 16 after.
- Japan: $1.23m to $0.49m a month (-60%), 31 of 31 before and 11 of 16 after.
- Korea: $0.16m to $0.15m a month (-5%), 31 of 31 before and 13 of 16 after.
- United States: $0.55m to $0.00m a month (-100%), 29 of 31 before and 0 of 16
  after.

The United States is the clean case. China shipped no controlled gallium or
germanium to the US in any of the 16 post-months, while it continued to ship
magnesium, indium and germanium oxide to the US over the same period (verified
against the raw file, guarded by a test). So the stop is specific to the
controlled metals and specific to the US, and it predates the December 2024 US
ban by more than a year. For the others the picture differs. Japan's monthly
flow fell clearly. Germany's fell modestly. Korea's monthly average barely
moved, although shipments became less regular, with trade in 13 of 16 post
months. The post period also follows the July 2023 rush, which sits in the pre
period and raises its average. This is the most direct evidence in the thesis
that the controls bit, and that they bit the US hardest.

### Importer-side unit values

Unit value here is import value divided by net weight, in US dollars per kg
(`analysis_b_unit_values.md`, from `src/05_analysis_b.py`). It is shown for
imports from the world and from China, with and without estimated weights.

- Magnesium, the comparison, got cheaper for every importer: world unit values
  fell 25% to 39% between the pre and post periods.
- The unwrought bundle 811292 moved in different directions. Imports from the
  world rose in unit value for Korea (+26%) and Germany (+54%), and fell for
  Japan (-22%), with the US flat (-1%). Imports from China rose for Korea (+23%)
  and fell elsewhere (Germany -17%, Japan and the US -4%).
- Germany's world figures for 811292 and 811299, and the US world figure for
  magnesium, rest entirely on estimated weights. There is no version without
  them, so the Germany +54% is the least reliable number in the table.
- 811292 and 811299 mix gallium and germanium with indium, niobium and
  vanadium. A change in their unit value can come from a change in which metals
  are shipped, not only from price. Read these as signals, not price effects.

### Mirror check

`analysis_b_mirror_check.csv` compares importer-reported imports from China with
China-reported exports to that importer, summing China's HS8 codes to the HS6
bundle. Each ratio is taken within one period, so the different period lengths
do not affect it. For the unwrought bundle (811292), Korea's two sources line up
closely (ratio about 1.1 before and after) and the US is fairly stable (5.7 to
6.5). Germany's ratio rose from 3.1 to 13.4: China's reported exports fell from
$0.51m to $0.16m a month while Germany's reported imports from China rose from
$1.57m to $2.12m. Japan's rose from 4.6 to 10.5: both fell, exports from $0.38m to
$0.12m a month and imports from $1.72m to $1.20m. For the articles bundle
(811299) the pattern differs. Germany and Japan barely move (0.4 to 0.3 and 1.1
to 1.2), while the US goes from 1.95 to 48.8 and Korea from 4.3 to 10.2, on very
small China-reported flows (US exports $0.52m to $0.02m a month). Correction, 2
November 2026: an earlier version said China's exports to Germany and Japan
simply fell faster than imports, and called Korea and the US stable without
saying this holds only for 811292. The gaps are consistent with rerouting through
third countries, but they are confounded: China's clean codes exclude niobium and
vanadium that the importer bundle includes, and importers value imports CIF while
China values exports closer to FOB. I report it as a suggestive signal only.

## Analysis C: optical fibre

Source: `src/06_analysis_c.py`. Tables `output/tables/analysis_c_fibre_*.csv`;
figures `output/figures/06_share_*.png`. Descriptive, no causal language. Fibre
prices are not observed, so a change in the chart does not prove the controls
caused it, and a flat chart would not prove they had no effect. The placebo
comparison below is pending Prof. Ma's approval.

China's share of import value, pre vs post (`analysis_c_fibre_prepost.csv`):

- Optical fibre (900110): the United States fell from 15.7% to 4.2% (-11.5pp)
  and Korea from 60.9% to 51.8% (-9.0pp). Germany fell a little (9.8% to 6.2%)
  and Japan was flat (11.4% to 12.0%).
- Fibre cable (854470): Germany fell from 25.0% to 17.2% (-7.8pp); Japan, Korea
  and the US were roughly flat.

So in optical fibre the clearest moves are the United States and Korea buying
less from China, and in fibre cable it is Germany. These are descriptions, not
effects of the controls. Germanium is a small part of fibre cost, and the same
period saw broad US and China technology tension, so the fibre shifts cannot be
attributed to the gallium and germanium controls.

**Germanium share of fibre cost (theta).** Estimated on 14 December 2026 from
sourced inputs: about 3.4% of bare fibre cost (range 2.6% to 4.2%). See section
5.5 and `analysis_c_theta.md`.

### Placebo comparison (pending Prof. Ma's approval)

Source: `src/06_analysis_c.py`. Tables `analysis_c_placebo_comparison.csv/.md`
and `analysis_c_placebo_timeseries.csv`; figures
`output/figures/06_placebo_{DEU,JPN,KOR,USA}.png`. Descriptive, with no
statistical test. Nothing here should go into the thesis as a result until
Prof. Ma has approved the placebo.

The question is simple. If fibre's move away from China were specific to fibre,
it should look different from similar products that contain no germanium. The
placebos were fixed in advance as 854442 and 854449, low-voltage insulated
conductors with and without connectors. Both are reported whatever they show.
The HS text does not say copper. That description is ours. Fibre stays 900110
and 854470, with the same importers, window and event month.

Change in China's share of import value, percentage points, post minus pre
(`analysis_c_placebo_comparison.csv`, column `d_share_pp`):

| Importer | 900110 fibre | 854470 fibre cable | 854442 placebo | 854449 placebo |
|---|---:|---:|---:|---:|
| Germany | -3.5 | -7.8 | -1.0 | +0.5 |
| Japan | +0.5 | -0.1 | -2.2 | -3.8 |
| South Korea | -9.0 | +0.6 | -4.4 | +3.1 |
| United States | -11.5 | +1.2 | -4.2 | -1.1 |

The rule, set before this table was computed, was that a fibre code stands out
for an importer only if its change is larger in absolute size than both
placebos. Four of the eight pairs pass: 900110 in Germany, Korea and the US, and
854470 in Germany. The other four do not. In Japan, and for fibre cable in Korea
and the US, fibre does not look different from the placebo. In Japan the
placebos moved more than fibre did.

Passing the rule is weak evidence, and only part of it survives a closer look:

- **Timing.** The monthly shares (`analysis_c_placebo_timeseries.csv`) show that
  three of the four falls came before the controls, and before the 3 July 2023
  announcement. US 900110 dropped from 24.2% in May 2023 to 6.5% in June. Korea
  900110 dropped from 51.2% in April to 24.3% in May. Germany 900110 dropped from
  13.8% in May to 3.0% in June. Only Germany's fibre cable falls after the event
  (35.1% in July, 22.3% in August, 15.7% in September). The trailing 3-month
  average on the charts spreads these moves out by up to two months.
- **Noise.** Fibre shares jump around far more than the placebo shares. The
  standard deviation of the monthly share before the event is 13.0pp for Korea
  900110, against 2.9pp and 5.0pp for its placebos. Korea's 9.0pp fall is smaller
  than a typical monthly swing, and its share was back at 61.1% in the first half
  of 2024. Germany's 3.5pp fall in 900110 is about one monthly standard deviation.
- **Market size.** Fibre markets are small, for example Korea's 900110 at about
  $4m a month against $69m for 854442. Thin markets swing more for that reason
  alone, so a larger change in pp is partly built in by the rule.
- **Weight shares disagree in places.** Korea 900110 is -9.0pp by value but +2.2pp
  by weight. Germany 854470 agrees in direction (-15.7pp by weight). Japan 854470
  is flat by value but -10.1pp by weight. US fibre has no W00 weight, so it cannot
  be checked, and weight shares use fewer months for Germany 854449 (26 pre, 12
  post).
- **The placebos are not flat.** China's share of US 854442 imports fell 4.2pp,
  and Korea's fell 4.4pp, with no germanium involved. For the US most of that had
  already happened: the change against the last 12 pre months is only -1.3pp.

The honest summary is that fibre does not look consistently different from the
placebo. Two series hold up best. US 900110 shows the largest fall of any series
and stays low for the whole post period (-12.7pp against the last 12 pre months,
versus -1.3pp and -0.2pp for its placebos), but the fall happened in June 2023,
before the announcement. Germany 854470 falls after the event, by value and by
weight, but it is one series for one importer, and fibre cable did not move in
the other three. Neither pattern can be tied to the controls.

### What this can and cannot say for data-center hardware

The metals evidence (Analysis A and the direct export check in Analysis B) shows
China's controlled gallium and germanium exports fell and, for the US, stopped.
The fibre evidence here shows some importers bought less fibre from China in the
post period, most visibly the US in optical fibre, but that drop came in June
2023, before the announcement. Linking the two is reasonable to raise but not to
assert: the fibre shifts are noisy, not consistently different from the placebo
(pending Prof. Ma's approval), and coincide with other events. The honest statement for the data-center
hardware section is that the upstream shock is clear while the downstream fibre
signal is weak and ambiguous, which is itself consistent with germanium being a
minor cost share and buyers drawing on inventories.

## Robustness checks (Phase 7)

Source: `src/07_robustness.py`. All tables in `output/tables/robustness.md`.
Each check re-runs the main comparison (gallium and germanium against magnesium
and indium) with one thing changed.

### The quantity result holds

The fall in log export quantity survives every check
(`robustness_analysis_a.csv`). It stays between -0.87 and -1.25, against -1.12
in the main run, whatever product is dropped, with or without July 2023. Its
randomization p-value stays between 0.057 and 0.100. Log value behaves the same
way (-0.77 to -1.38). So the proportional fall does not depend on any single
product or on the rush month.
*[Corrected 2026-12-14, Phase 9: -1.12 should read -1.11 (exact -1.1150; Table 1)]*

### What does move

- **Treating July 2023 as the event weakens everything.** Log value -0.85 (RI p
  0.143), log quantity -0.89 (0.086), PPML value -0.17. This is expected: the
  July rush is then counted as part of the controlled period and cancels part
  of the fall.
- **The level (PPML) value result depends on magnesium.** Dropping magnesium
  makes it -1.58. Dropping unwrought indium makes it -0.08. Magnesium is the
  largest flow, so it sets the PPML comparison. This matches the earlier note
  that pooled PPML tracks magnesium.
  *[Corrected 2026-12-14, Phase 9: -1.58 should read -1.57 (exact -1.5745; Table 4)]*
- **log(1 + x) gives the largest numbers** (value -2.86, RI p 0.029, the
  smallest possible). Do not lean on this. A month with no exports counts as
  zero on this scale, so the estimate depends on the units and mostly reflects
  months switching off, not a percentage change.
- **The unit value stays near zero.** It ranges from -0.16 to +0.19 and is never
  significant. The table flags it as "moving" in 7 runs only because the main
  estimate is +0.07, so any small change looks like halving or doubling.

### Estimated weights (importer side)

China's own export data have no weights, so this only concerns Analyses B and C
(`robustness_estimated_weights.csv`). Dropping estimated weights changes little
where it can be done. Japan's fibre cable (854470) weight share falls by 19.9
points instead of 10.1, but on only 4 post months. For several series every
weight is estimated, so there is nothing left to compare: Germany for 811292,
811299 and both fibre codes, and the US for magnesium. The US reports no
weights at all for either fibre code.

### Fibre placebo

Unchanged from Analysis C: 4 of 8 fibre series move more than both copper-cable
placebos (`robustness_fibre_placebo.csv`). Still pending Prof. Ma's approval.

### Timing

All four controlled codes became subject to the controls on the same day, 1
August 2023, and all four exported nothing that month. They restarted at
different times: wrought germanium in September 2023, both gallium codes in
October 2023, unwrought germanium in January 2024
(`robustness_staggered_timing.csv`). There is one treatment date, so the
staggered-timing problems of some difference-in-differences designs do not
arise here.

## Separate checks: China's exports and the August 2023 zeros

Both already existed. They were rerun on 2 November 2026 against the raw file.

**China's own HS8 exports to the four importers.** See "China's own exports to
the four importers" under Analysis B, which now uses monthly averages
(`analysis_b_china_exports_to_importers.csv`). Germany -18%, Japan -60%, Korea
-5%, United States -100%. China shipped no controlled code to the US after July
2023, through the end of the file in August 2026.

**The August 2023 zeros.** They are real in China's data, not a gap in the file.
The month has 82 rows, and magnesium, indium and germanium oxide all trade
normally. Zero rows for one code would mean little, because unwrought germanium
(81129210) is zero in 12 of the 31 pre months and unwrought gallium (81129290) in
2. What is unusual is all four being zero together, which happens in August 2023
and in no other month of the 47 (guarded by a test in `tests/test_panels.py`).
Wrought germanium returns in September 2023 with only $1,520. Importers still
report imports from China under the bundles 811292 and 811299 in August 2023.
This does not contradict the zeros, because those bundles include other metals
and shipments take time to arrive, but it means the importer data cannot confirm
them independently. One limit remains: the file cannot rule out a reporting
choice by Chinese customs for those codes, although the later resumption and the
normal trade in the other codes argue against it.
