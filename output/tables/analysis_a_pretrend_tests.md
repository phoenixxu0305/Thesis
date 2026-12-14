### Pre-period test by comparison group

Leads are the event-study coefficients for January 2021 to May 2023 (29 months), reference June 2023. `n_leads_sig5` counts leads whose 95% cluster interval excludes zero. The joint Wald test uses heteroskedasticity-robust errors because the cluster covariance has rank 4 to 6, below 29; it ignores within-product correlation. `p_wald_ri` and `p_slope_ri` are exact randomization p-values over `n_perm` treated-label assignments; with 5 assignments the smallest possible value is 0.2, with 15 it is 0.067. `slope_per_year` is the linear Treated x trend coefficient on months up to June 2023, times 12. `july_beta` is the July 2023 coefficient, outside the test.

`both` (the main specification) is shown for reference. Coefficients for every month are in `analysis_a_pretrend_coefs.csv`.

| comparison   | outcome        | estimator   |   n_products |   n_leads_sig5 |   mean_lead |   wald_stat |   p_wald_hetero |   p_wald_ri |   slope_per_year |   p_slope_cluster |   p_slope_ri |   n_perm |   july_beta |
|:-------------|:---------------|:------------|-------------:|---------------:|------------:|------------:|----------------:|------------:|-----------------:|------------------:|-------------:|---------:|------------:|
| magnesium    | log_value      | ols         |            5 |              0 |      -0.153 |       36.76 |          0.1524 |      1      |           0.2718 |            0.0014 |       0.2    |        5 |       1.544 |
| magnesium    | log_quantity   | ols         |            5 |              0 |       0.149 |       25.86 |          0.6331 |      1      |           0.3273 |            0.0052 |       0.2    |        5 |       1.603 |
| magnesium    | log_unit_value | ols         |            5 |              8 |      -0.313 |      296.83 |          0      |      0.4    |          -0.0555 |            0.2241 |       0.4    |        5 |      -0.065 |
| magnesium    | value          | ppml        |            5 |              7 |       0.055 |      366.35 |          0      |      1      |           0.3108 |            0      |       0.6    |        5 |       1.267 |
| magnesium    | quantity       | ppml        |            5 |              8 |       0.789 |       54.83 |          0.0026 |      1      |           0.1629 |            0.0138 |       0.6    |        5 |       1.382 |
| indium       | log_value      | ols         |            6 |              0 |      -0.09  |       25.91 |          0.6301 |      1      |          -0.006  |            0.8707 |       1      |       15 |       0.577 |
| indium       | log_quantity   | ols         |            6 |              0 |      -0.117 |       42.94 |          0.0461 |      0.8667 |          -0.0236 |            0.8451 |       0.8667 |       15 |       1.252 |
| indium       | log_unit_value | ols         |            6 |              2 |       0.016 |       37.83 |          0.1262 |      0.7333 |           0.0177 |            0.8884 |       0.9333 |       15 |      -0.68  |
| indium       | value          | ppml        |            6 |              6 |      -0.022 |      688.79 |          0      |      0.5333 |          -0.198  |            0.0002 |       0.4    |       15 |       0.822 |
| indium       | quantity       | ppml        |            6 |              4 |       0.259 |      179.79 |          0      |      0.8667 |          -0.1714 |            0.0119 |       0.5333 |       15 |       0.97  |
| both         | log_value      | ols         |            7 |              0 |      -0.111 |       14.57 |          0.9881 |      1      |           0.0876 |            0.3915 |       0.5143 |       35 |       0.899 |
| both         | log_quantity   | ols         |            7 |              0 |      -0.028 |       21.72 |          0.8316 |      1      |           0.0944 |            0.5203 |       0.5714 |       35 |       1.369 |
| both         | log_unit_value | ols         |            7 |              1 |      -0.094 |       45.79 |          0.0246 |      0.2857 |          -0.0068 |            0.9389 |       0.9143 |       35 |      -0.475 |
| both         | value          | ppml        |            7 |              6 |       0.027 |       75.88 |          0      |      0.9429 |           0.2522 |            0.014  |       0.8    |       35 |       1.222 |
| both         | quantity       | ppml        |            7 |              8 |       0.787 |       64.91 |          0.0001 |      0.9714 |           0.1621 |            0.0087 |       0.8286 |       35 |       1.381 |
