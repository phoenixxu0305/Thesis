### Baseline DiD by comparison group

Coefficient on Treated x Post, cluster-robust SE by product in parentheses, exact randomization p-value in brackets. Both magnesium and indium stay in the main specification (`both`); the other two columns are reported beside it, not as replacements.

Randomization assignments: both 35 (smallest possible p 0.029), indium only 15 (0.067), magnesium only 5 (0.200). With magnesium only, no result can reach p < 0.2 by randomization.

| outcome        | estimator   | both                   | indium                 | magnesium              |
|:---------------|:------------|:-----------------------|:-----------------------|:-----------------------|
| log_value      | ols         | -1.028 (0.404) [0.086] | -1.382 (0.318) [0.067] | -0.467 (0.246) [0.600] |
| log_quantity   | ols         | -1.115 (0.268) [0.057] | -1.248 (0.311) [0.067] | -1.006 (0.219) [0.200] |
| log_unit_value | ols         | +0.069 (0.243) [0.857] | -0.155 (0.115) [0.533] | +0.515 (0.113) [0.400] |
| value          | ppml        | -0.360 (0.383) [0.743] | -1.575 (0.107) [0.200] | -0.076 (0.111) [0.800] |
| quantity       | ppml        | -0.599 (0.198) [0.714] | -1.300 (0.204) [0.467] | -0.597 (0.212) [0.800] |
