**Table 3. Baseline DiD with and without an abundance control**

| Outcome              | without control   | with control   | with control (Ge = 0.60)   |
|:---------------------|:------------------|:---------------|:---------------------------|
| Log quantity (OLS)   | −1.115 [0.057]    | −1.093 [0.143] | −1.107 [0.114]             |
| Log value (OLS)      | −1.028 [0.086]    | −0.811 [0.171] | −0.916 [0.171]             |
| Log unit value (OLS) | +0.069 [0.857]    | +0.264 [0.086] | +0.176 [0.457]             |
| Value (PPML)         | −0.360 [0.743]    | −0.993 [0.429] | −1.379 [0.343]             |
| Quantity (PPML)      | −0.599 [0.714]    | −0.697 [0.314] | −0.807 [0.371]             |

Treated × Post coefficient, comparison Mg + In, randomization p in brackets. Abundance is China's share of world production: gallium 0.984, magnesium 0.889, indium 0.671 (2022) and germanium 0.679 (2020, latest USGS year); sensitivity sets germanium to 0.60 (USITC 2024, secondary). Correlation of Abundance × Post with Treated × Post after fixed effects: 0.31 (USGS), 0.15 (Ge = 0.60). Source: src/04_analysis_a.py, analysis_a_abundance.csv; shares and pages in metal_characteristics.csv.
