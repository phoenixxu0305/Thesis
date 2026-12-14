### Baseline DiD with and without Abundance x Post

**Years differ.** Germanium is 2020, the latest year USGS reports (2022 Minerals Yearbook, Table 1). Gallium, magnesium and indium are 2022. The sensitivity version sets germanium to 0.60 for 2022 from USITC (2024), a secondary source. Sources and pages are in `metal_characteristics.csv`.

Abundance is China's share of world production of each metal (USGS). Abundance x Post lets metals China dominates move differently after August 2023, whatever their treatment status. `corr_after_fe` is the correlation of Abundance x Post with Treated x Post after removing product and month means, which is the variation the regression actually uses. Computed on the balanced panel; log outcomes drop zero months.

#### main_usgs

Years: germanium 2020, gallium 2022, magnesium 2022, indium 2022. Shares: germanium 0.679, gallium 0.984, magnesium 0.889, indium 0.671.

Variation in Abundance:

| comparison   |   n_products |   n_distinct_values |   abundance_min |   abundance_max |   abundance_sd_across_products |   corr_raw |   corr_after_fe |
|:-------------|-------------:|--------------------:|----------------:|----------------:|-------------------------------:|-----------:|----------------:|
| both         |            7 |                   4 |          0.6707 |          0.9836 |                         0.1404 |     0.7164 |          0.3091 |
| indium       |            6 |                   3 |          0.6707 |          0.9836 |                         0.1457 |     0.8115 |          0.5191 |
| magnesium    |            5 |                   3 |          0.6786 |          0.9836 |                         0.1383 |     0.8173 |         -0.1671 |

| comparison   | outcome        | estimator   | abundance_control   |    beta |   se_cluster |   p_cluster |   p_ri |   n_perm |   beta_abund_post |   se_abund_post | note   |   N |
|:-------------|:---------------|:------------|:--------------------|--------:|-------------:|------------:|-------:|---------:|------------------:|----------------:|:-------|----:|
| both         | log_value      | ols         | without             | -1.0281 |       0.4041 |      0.0438 | 0.0857 |       35 |          nan      |        nan      |        | 296 |
| both         | log_value      | ols         | with                | -0.8108 |       0.4284 |      0.1073 | 0.1714 |       35 |           -2.0839 |          1.0879 |        | 296 |
| both         | log_quantity   | ols         | without             | -1.115  |       0.2681 |      0.0059 | 0.0571 |       35 |          nan      |        nan      |        | 295 |
| both         | log_quantity   | ols         | with                | -1.0925 |       0.2939 |      0.0099 | 0.1429 |       35 |           -0.2082 |          0.6561 |        | 295 |
| both         | log_unit_value | ols         | without             |  0.0687 |       0.2427 |      0.7867 | 0.8571 |       35 |          nan      |        nan      |        | 295 |
| both         | log_unit_value | ols         | with                |  0.2643 |       0.148  |      0.1245 | 0.0857 |       35 |           -1.8149 |          0.495  |        | 295 |
| both         | value          | ppml        | without             | -0.3596 |       0.3828 |      0.3476 | 0.7429 |       35 |          nan      |        nan      |        | 329 |
| both         | value          | ppml        | with                | -0.9927 |       0.5578 |      0.0751 | 0.4286 |       35 |           -6.22   |          0.8093 |        | 329 |
| both         | quantity       | ppml        | without             | -0.5991 |       0.198  |      0.0025 | 0.7143 |       35 |          nan      |        nan      |        | 329 |
| both         | quantity       | ppml        | with                | -0.6968 |       0.5015 |      0.1647 | 0.3143 |       35 |           -3.0526 |          0.2498 |        | 329 |
| indium       | log_value      | ols         | without             | -1.3824 |       0.3182 |      0.0074 | 0.0667 |       15 |          nan      |        nan      |        | 249 |
| indium       | log_value      | ols         | with                | -1.1928 |       0.409  |      0.0331 | 0.1333 |       15 |           -1.0729 |          0.9924 |        | 249 |
| indium       | log_quantity   | ols         | without             | -1.2477 |       0.311  |      0.0102 | 0.0667 |       15 |          nan      |        nan      |        | 248 |
| indium       | log_quantity   | ols         | with                | -1.302  |       0.3318 |      0.0111 | 0.1333 |       15 |            0.3017 |          0.6786 |        | 248 |
| indium       | log_unit_value | ols         | without             | -0.1548 |       0.1149 |      0.2357 | 0.5333 |       15 |          nan      |        nan      |        | 248 |
| indium       | log_unit_value | ols         | with                |  0.0682 |       0.0546 |      0.267  | 0.3333 |       15 |           -1.2373 |          0.296  |        | 248 |
| indium       | value          | ppml        | without             | -1.5745 |       0.1073 |      0      | 0.2    |       15 |          nan      |        nan      |        | 282 |
| indium       | value          | ppml        | with                | -1.5716 |       0.0206 |      0      | 0.1333 |       15 |           -0.026  |          1.0501 |        | 282 |
| indium       | quantity       | ppml        | without             | -1.3    |       0.2038 |      0      | 0.4667 |       15 |          nan      |        nan      |        | 282 |
| indium       | quantity       | ppml        | with                | -1.5303 |       0.0186 |      0      | 0.1333 |       15 |            1.0937 |          0.7235 |        | 282 |
| magnesium    | log_value      | ols         | without             | -0.467  |       0.2457 |      0.1302 | 0.6    |        5 |          nan      |        nan      |        | 201 |
| magnesium    | log_value      | ols         | with                | -0.5241 |       0.2966 |      0.1519 | 0.8    |        5 |           -1.3548 |          0.9695 |        | 201 |
| magnesium    | log_quantity   | ols         | without             | -1.0056 |       0.2187 |      0.01   | 0.2    |        5 |          nan      |        nan      |        | 200 |
| magnesium    | log_quantity   | ols         | with                | -1.0041 |       0.2369 |      0.0133 | 0.4    |        5 |            0.0388 |          0.6926 |        | 200 |
| magnesium    | log_unit_value | ols         | without             |  0.5152 |       0.1125 |      0.0102 | 0.4    |        5 |          nan      |        nan      |        | 200 |
| magnesium    | log_unit_value | ols         | with                |  0.4675 |       0.0529 |      0.0009 | 0.2    |        5 |           -1.2299 |          0.3374 |        | 200 |
| magnesium    | value          | ppml        | without             | -0.0764 |       0.1114 |      0.4931 | 0.8    |        5 |          nan      |        nan      |        | 235 |
| magnesium    | value          | ppml        | with                | -0.0792 |       0.23   |      0.7306 | 1      |        5 |           -0.026  |          1.0946 |        | 235 |
| magnesium    | quantity       | ppml        | without             | -0.5967 |       0.2122 |      0.0049 | 0.8    |        5 |          nan      |        nan      |        | 235 |
| magnesium    | quantity       | ppml        | with                | -0.5884 |       0.1583 |      0.0002 | 0.8    |        5 |            1.0937 |          0.7541 |        | 235 |

#### sensitivity_germanium_0.60

Years: germanium 2022 (USITC, secondary), gallium 2022, magnesium 2022, indium 2022. Shares: germanium 0.600, gallium 0.984, magnesium 0.889, indium 0.671.

Variation in Abundance:

| comparison   |   n_products |   n_distinct_values |   abundance_min |   abundance_max |   abundance_sd_across_products |   corr_raw |   corr_after_fe |
|:-------------|-------------:|--------------------:|----------------:|----------------:|-------------------------------:|-----------:|----------------:|
| both         |            7 |                   4 |             0.6 |          0.9836 |                         0.1616 |     0.6893 |          0.1481 |
| indium       |            6 |                   3 |             0.6 |          0.9836 |                         0.1667 |     0.7868 |          0.3425 |
| magnesium    |            5 |                   3 |             0.6 |          0.9836 |                         0.1759 |     0.7929 |         -0.2208 |

| comparison   | outcome        | estimator   | abundance_control   |    beta |   se_cluster |   p_cluster |   p_ri |   n_perm |   beta_abund_post |   se_abund_post | note   |   N |
|:-------------|:---------------|:------------|:--------------------|--------:|-------------:|------------:|-------:|---------:|------------------:|----------------:|:-------|----:|
| both         | log_value      | ols         | without             | -1.0281 |       0.4041 |      0.0438 | 0.0857 |       35 |          nan      |        nan      |        | 296 |
| both         | log_value      | ols         | with                | -0.9157 |       0.418  |      0.071  | 0.1714 |       35 |           -1.6224 |          0.9491 |        | 296 |
| both         | log_quantity   | ols         | without             | -1.115  |       0.2681 |      0.0059 | 0.0571 |       35 |          nan      |        nan      |        | 295 |
| both         | log_quantity   | ols         | with                | -1.107  |       0.283  |      0.0079 | 0.1143 |       35 |           -0.1076 |          0.5481 |        | 295 |
| both         | log_unit_value | ols         | without             |  0.0687 |       0.2427 |      0.7867 | 0.8571 |       35 |          nan      |        nan      |        | 295 |
| both         | log_unit_value | ols         | with                |  0.1761 |       0.1565 |      0.3033 | 0.4571 |       35 |           -1.4591 |          0.4592 |        | 295 |
| both         | value          | ppml        | without             | -0.3596 |       0.3828 |      0.3476 | 0.7429 |       35 |          nan      |        nan      |        | 329 |
| both         | value          | ppml        | with                | -1.3791 |       0.701  |      0.0492 | 0.3429 |       35 |           -5.9679 |          1.1088 |        | 329 |
| both         | quantity       | ppml        | without             | -0.5991 |       0.198  |      0.0025 | 0.7143 |       35 |          nan      |        nan      |        | 329 |
| both         | quantity       | ppml        | with                | -0.8072 |       0.5857 |      0.1681 | 0.3714 |       35 |           -2.9725 |          0.3484 |        | 329 |
| indium       | log_value      | ols         | without             | -1.3824 |       0.3182 |      0.0074 | 0.0667 |       15 |          nan      |        nan      |        | 249 |
| indium       | log_value      | ols         | with                | -1.2616 |       0.3775 |      0.0205 | 0.2    |       15 |           -0.853  |          0.7891 |        | 249 |
| indium       | log_quantity   | ols         | without             | -1.2477 |       0.311  |      0.0102 | 0.0667 |       15 |          nan      |        nan      |        | 248 |
| indium       | log_quantity   | ols         | with                | -1.2827 |       0.3154 |      0.0097 | 0.2    |       15 |            0.2399 |          0.5396 |        | 248 |
| indium       | log_unit_value | ols         | without             | -0.1548 |       0.1149 |      0.2357 | 0.5333 |       15 |          nan      |        nan      |        | 248 |
| indium       | log_unit_value | ols         | with                | -0.0112 |       0.0446 |      0.8124 | 1      |       15 |           -0.9838 |          0.2353 |        | 248 |
| indium       | value          | ppml        | without             | -1.5745 |       0.1073 |      0      | 0.2    |       15 |          nan      |        nan      |        | 282 |
| indium       | value          | ppml        | with                | -1.5733 |       0.0611 |      0      | 0.5333 |       15 |           -0.0207 |          0.8349 |        | 282 |
| indium       | quantity       | ppml        | without             | -1.3    |       0.2038 |      0      | 0.4667 |       15 |          nan      |        nan      |        | 282 |
| indium       | quantity       | ppml        | with                | -1.4602 |       0.0431 |      0      | 0.3333 |       15 |            0.8696 |          0.5752 |        | 282 |
| magnesium    | log_value      | ols         | without             | -0.467  |       0.2457 |      0.1302 | 0.6    |        5 |          nan      |        nan      |        | 201 |
| magnesium    | log_value      | ols         | with                | -0.5504 |       0.3041 |      0.1446 | 0.8    |        5 |           -1.0772 |          0.7709 |        | 201 |
| magnesium    | log_quantity   | ols         | without             | -1.0056 |       0.2187 |      0.01   | 0.2    |        5 |          nan      |        nan      |        | 200 |
| magnesium    | log_quantity   | ols         | with                | -1.0033 |       0.2471 |      0.0153 | 0.4    |        5 |            0.0308 |          0.5507 |        | 200 |
| magnesium    | log_unit_value | ols         | without             |  0.5152 |       0.1125 |      0.0102 | 0.4    |        5 |          nan      |        nan      |        | 200 |
| magnesium    | log_unit_value | ols         | with                |  0.4436 |       0.0556 |      0.0013 | 0.2    |        5 |           -0.9779 |          0.2683 |        | 200 |
| magnesium    | value          | ppml        | without             | -0.0764 |       0.1114 |      0.4931 | 0.8    |        5 |          nan      |        nan      |        | 235 |
| magnesium    | value          | ppml        | with                | -0.0797 |       0.2512 |      0.7511 | 1      |        5 |           -0.0207 |          0.8703 |        | 235 |
| magnesium    | quantity       | ppml        | without             | -0.5967 |       0.2122 |      0.0049 | 0.8    |        5 |          nan      |        nan      |        | 235 |
| magnesium    | quantity       | ppml        | with                | -0.5671 |       0.1728 |      0.001  | 0.8    |        5 |            0.8696 |          0.5996 |        | 235 |
