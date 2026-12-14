# Questions for Prof. Ma

Prepared 1 November 2026. These follow from building the code mapping and the
data panels. The first question is the most important.

## 1. More comparison metals

The treated group is thin. It is four HS8 codes covering two metals, gallium and
germanium. My comparisons are magnesium as the main control and indium as a
secondary control. Eight treated observations give very few clusters, so the
inference is weak.

Could you suggest more comparison metals that China exports but did not control
during the sample? Any addition has to stay uncontrolled from January 2021 to
November 2024, which rules out graphite (December 2023), antimony (September
2024), and rare earths and tungsten (2025). If you can point me to suitable
metals, I can request a China customs extract for their HS8 codes.

## 2. Indium as a comparison

Indium sits in the same HS headings as gallium and germanium and was not
controlled until February 2025, just after the sample ends. The proposal already
notes that indium was rising before the 2023 controls. I plan to report Analysis
A with and without indium. Are you comfortable keeping it as a secondary
comparison on that basis?

## 3. What "more controls" meant in Analysis A

In the proposal you asked for more controls. I have read this as the destination
by month version of the event study, where I use product by destination by month
data with product-destination fixed effects and destination-by-month fixed
effects, so that destination-specific demand shifts are absorbed. Is that what
you meant, or did you have other controls in mind?

## 4. Reference month for the event study

I plan to use June 2023 as the reference month, which is before the July 2023
export rush and before the August 2023 effective date. Coefficients would then
be read relative to June 2023. Is June 2023 acceptable, or would you prefer a
different base?

## 5. The zero-export problem and what it means for the price test

The data show a clear and real pattern. China's recorded exports of all four
controlled codes fall to exactly zero in August 2023, the first control month,
and resume between one and five months later as licences were presumably issued.
This has two consequences I want to confirm with you.

First, because the main effect is exports going to zero, the log specification
drops those months. I therefore plan to make the Poisson (PPML) estimate a
co-headline rather than only a robustness check, since it keeps the zeros.

Second, a unit value cannot be computed when quantity is zero, so China's own
export data cannot test whether prices rose in the months with no exports. I plan
to rely on the importer side (Analyses B and C) and on the pre-period rush for
the price question. Do you agree with this split?

## 6. Excluding germanium oxide

The export extract includes HS 28256000, which combines germanium oxides with
zirconium dioxide. Its median unit value here is about 8 US dollars per kilogram,
consistent with the line being mostly zirconium dioxide. The proposal excludes
it. I plan to keep it out of Analysis A and only mention it. Please confirm.

## 7. Germanium share of optical fibre cost

Analysis C needs a figure for germanium's share of optical fibre cost, which the
proposal leaves as an assumption to be sourced. Can you point me to a source you
would accept? Until then I will leave it as a labelled placeholder and will not
use any unverified number.

**Update, 14 December 2026: no longer needed.** Estimated from published
sources (BRGM, SCRREEN3, CRU, USGS): about 3.4% of bare fibre cost, range 2.6%
to 4.2%. Details in `output/tables/analysis_c_theta.md`. Comments still welcome.
