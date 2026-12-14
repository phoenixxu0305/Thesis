### Baseline DiD, treated vs all comparison metals (magnesium + indium)

Coefficient on Treated x Post, with cluster-robust SE (by product) in parentheses. `pct_effect` = 100*(exp(beta)-1). `p_ri` is the exact randomization-inference p-value over C(7,4)=35 treated-label reassignments.

| outcome        | estimator   | effect         |   pct_effect |   p_cluster |   p_ri |   N |   n_products |
|:---------------|:------------|:---------------|-------------:|------------:|-------:|----:|-------------:|
| log_value      | ols         | -1.028 (0.404) |        -64.2 |      0.0438 | 0.0857 | 296 |            7 |
| log_quantity   | ols         | -1.115 (0.268) |        -67.2 |      0.0059 | 0.0571 | 295 |            7 |
| log_unit_value | ols         | +0.069 (0.243) |          7.1 |      0.7867 | 0.8571 | 295 |            7 |
| value          | ppml        | -0.360 (0.383) |        -30.2 |      0.3476 | 0.7429 | 329 |            7 |
| quantity       | ppml        | -0.599 (0.198) |        -45.1 |      0.0025 | 0.7143 | 329 |            7 |

Comparison-group variants (magnesium only, indium only) are in `analysis_a_baseline.csv`.
