**Table 4. Robustness of the baseline DiD**

| Check                    | Log quantity (OLS)   | Log value (OLS)   | Log unit value (OLS)   | Value (PPML)   | Quantity (PPML)   |
|:-------------------------|:---------------------|:------------------|:-----------------------|:---------------|:------------------|
| Baseline                 | −1.115 [0.057]       | −1.028 [0.086]    | +0.069 [0.857]         | −0.360 [0.743] | −0.599 [0.714]    |
| Log(1 + x)               | −1.729 [0.057]       | −2.863 [0.029]    |                        |                |                   |
| Exclude July 2023        | −1.077 [0.057]       | −1.000 [0.086]    | +0.056 [0.914]         | −0.316 [0.771] | −0.578 [0.714]    |
| Event month July 2023    | −0.885 [0.086]       | −0.848 [0.143]    | +0.023 [0.971]         | −0.165 [0.800] | −0.467 [0.743]    |
| Drop unwrought magnesium | −1.248 [0.067]       | −1.382 [0.067]    | −0.155 [0.533]         | −1.575 [0.200] | −1.300 [0.467]    |
| Drop unwrought germanium | −1.178 [0.100]       | −1.148 [0.100]    | +0.030 [0.900]         | −0.353 [0.800] | −0.596 [0.800]    |
| Drop unwrought indium    | −0.981 [0.067]       | −0.773 [0.200]    | +0.187 [0.533]         | −0.077 [0.600] | −0.597 [0.467]    |
| Drop unwrought gallium   | −1.038 [0.100]       | −0.864 [0.200]    | +0.154 [0.800]         | −0.289 [0.800] | −0.519 [0.800]    |
| Drop wrought germanium   | −0.865 [0.100]       | −0.857 [0.200]    | −0.019 [1.000]         | −0.383 [0.800] | −0.493 [0.800]    |
| Drop wrought indium      | −1.219 [0.067]       | −1.023 [0.133]    | +0.175 [0.667]         | −0.359 [0.733] | −0.599 [0.733]    |
| Drop wrought gallium     | −1.215 [0.100]       | −1.092 [0.200]    | +0.108 [0.800]         | −0.440 [0.800] | −0.871 [0.200]    |

Coefficient on Treated × Post, comparison Mg + In, exact randomization p in brackets (35 assignments; 20 when a treated code is dropped, 15 when a comparison code is dropped). The log(1 + x) row reports log(1 + value) and log(1 + quantity) in the log columns; it depends on units. Source: src/07_robustness.py, robustness_analysis_a.csv.
