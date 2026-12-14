# Limitations

Every limitation to state honestly in the thesis, grouped by type. Each one
names where the evidence is. Short version for the results chapter: section 5.6
of `docs/results_notes.md`.

## Design and inference

1. **Few products.** Four treated HS8 codes (two metals) and three comparison
   codes (two metals). Cluster-robust standard errors with seven clusters are
   unreliable, so inference rests on exact randomization over treated-label
   assignments. The smallest possible p-value is 0.029 with both comparison
   metals, 0.067 with indium only and 0.200 with magnesium only (Table 1). The
   wild cluster bootstrap was not run.
2. **The main effect is marginal.** The proportional fall in quantity and value
   has randomization p-values of 0.057 and 0.086. Level (PPML) effects are not
   distinguishable from chance (Table 1).
3. **The comparison metals have their own pre-trends.** Against magnesium the
   treated codes trend up before the controls (+0.27 log value, +0.33 log
   quantity a year); against indium the level trends are negative
   (`analysis_a_pretrend_tests.csv`). Magnesium's unit value tripled between
   October 2021 and May 2022. Results depend on the comparison group (Table 1).
4. **Level estimates are a magnesium comparison.** Magnesium is about 9.6 times
   indium's export value before the controls, so the pooled PPML results track
   the magnesium-only results. Dropping magnesium changes the PPML value
   estimate from -0.36 to -1.57 (Table 4).
5. **Zero months.** All four treated codes are zero in August 2023. Log models
   drop zero months, so they measure the fall among months with trade. PPML keeps
   zeros but is dominated by the largest flows. log(1 + x) depends on units.
6. **Event timing.** The controls were announced on 3 July 2023 and took effect
   on 1 August 2023. The July export rush is anticipation. Treating July 2023 as
   the event month weakens all estimates (Table 4). The reference month (June
   2023) is a choice, not yet confirmed by the supervisor; it affects Figure 2
   but not Table 1.
7. **Short post period.** The window ends in November 2024, before the December
   2024 US ban and the 2025 controls, to keep one clean event. This leaves 16
   post months and says nothing about longer-run effects.
8. **Other events.** US-China technology tensions over the same period, and
   China's other export controls, may affect the same trade flows. The design
   cannot separate them from the gallium and germanium controls.
9. **Abundance control is thinly identified.** It takes four values and is
   identified from two contrasts only (gallium against germanium, magnesium
   against indium). Germanium's production share is for 2020, the others for
   2022. The 0.60 sensitivity value comes from a secondary source (Table 3).
10. **Destination version.** Identification comes from destinations that buy
    both treated and comparison products in the same month, a thin slice. The
    panel is balanced over product-destination pairs that ever trade
    (`analysis_a_destination.csv`).

## Prices

11. **Unit values are a rough price proxy.** Value per kilogram mixes price with
    changes in product grade, purity and destination mix.
12. **No price in months without exports.** A unit value needs a positive
    quantity, so China's data say nothing about prices when exports stopped,
    including August 2023. 104 rows with value but no quantity were bounded at
    each code's 5th and 95th percentile price (Table 2).
13. **No transaction prices.** Market prices for gallium, germanium and fibre are
    not observed monthly. Germanium prices used are USGS annual averages.

## Data

14. **Bundled importer codes.** HS 811292 and 811299 mix gallium and germanium
    with indium, niobium and vanadium, so Analysis B shares are signals, not
    clean measures (Table 5).
15. **HS revision.** All Comtrade products move from HS 2017 (H5) in 2021 to HS
    2022 (H6). For 811292 and 811299 the 2021 scope also included hafnium and
    rhenium. The scope of the other products is continuous.
16. **Four importers only.** Analyses B and C cover Germany, Japan, South Korea
    and the United States. China's export data cover all destinations (101 in
    the window). Results on sourcing do not describe the rest of the world.
17. **Estimated weights.** 10% to 22% of Comtrade rows have estimated weights,
    depending on the product (five main products, audit report).
    For several series every world weight is estimated (Germany 811292, 811299,
    854470 and 900110; US magnesium), so they cannot be checked without them. The
    United States reports no weights at all for fibre (854470, 900110). Value
    shares do not use weights (`robustness_estimated_weights.csv`).
18. **Mirror data differ.** Importers report CIF values, China reports exports
    FOB. Re-exports through third places, timing differences and the bundled
    codes make the two sides differ. The mirror check is a signal of rerouting,
    not evidence (`analysis_b_mirror_check.csv`).
19. **Sparse treated series.** Unwrought germanium (81129210) has exports in only
    24 of 47 months, unwrought gallium (81129290) in 40.
20. **Units assumed.** China's export file has no unit column. Quantity is taken
    as kilograms because implied unit values match known prices for each metal
    (audit report).
21. **Excluded code.** Germanium oxide (28256000) is left out because the line is
    mostly zirconium dioxide.
22. **South Korea gaps.** Korea is missing 2026 months only. It is complete inside
    the window, so no analysis is affected.

## Optical fibre (Analysis C)

23. **Descriptive only.** There is no control group in the causal sense. The
    copper-cable placebo (854442, 854449) shares fibre's broad demand drivers
    but faces its own shocks, such as copper prices and tariffs. It is not yet
    confirmed by the supervisor.
24. **Fibre shifts started early.** The three falls in China's optical fibre
    share began before the July 2023 announcement (Figure 4).
25. **Germanium cost share is an order of magnitude.** It combines inputs from
    2019 to 2023, uses the metal price although fibre makers buy germanium
    tetrachloride, uses a 2023 fibre price at multiyear lows, and applies to bare
    fibre only. Three inputs rest on sources with gaps: the 173 t (no source in
    the BRGM fiche), the 23% (SCRREEN3 factsheet undated, no source) and the 33%
    (paid market reports cited by BRGM) (Table 8).

## Process

26. **Supervisor confirmations pending.** Reference month and placebo
    (`docs/questions_for_professor.md`).
27. **Proposal conflict.** The proposal asks for quarterly shares in Analysis B;
    the PRD asks for monthly shares with a 3-month average, which was built.
28. **One citation unverified.** The December 2024 US ban citation (MOFCOM
    Announcement No. 46, 2024) is a placeholder.
