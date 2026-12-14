### Unit-value DiD with price bounds for zero-quantity rows

Rows in China's export data with value > 0 and quantity = 0 are given a quantity at two prices: the 5th and the 95th percentile of that HS8 code's own destination-row unit values, January 2021 to July 2023. Quantity = value / price. Product-month unit values are then rebuilt. `as_recorded` is the existing baseline (those rows add value but no quantity). Months with no exports at all (value = 0) have no price to bound and stay missing in every variant (`n_missing_no_exports`). Brackets of the band are the low- and high-bound estimates.

Bounds by code:

|      hs8 |   uv_p05 |   uv_p95 |   n_rows_for_bounds |   n_zero_qty_rows |   n_zero_qty_rows_post |   zero_qty_value_usd |   zero_qty_value_share |
|---------:|---------:|---------:|--------------------:|------------------:|-----------------------:|---------------------:|-----------------------:|
| 81041100 |     2.15 |     7.75 |                1400 |                 0 |                      0 |                    0 |               0        |
| 81129210 |   947.8  |  2524.6  |                  37 |                 7 |                      1 |                 8563 |               0.005119 |
| 81129230 |   153.81 |   364.76 |                 283 |                 9 |                      4 |                 4002 |               5e-06    |
| 81129290 |   183.37 |  1507.94 |                  83 |                 4 |                      0 |                 5158 |               0.000156 |
| 81129910 |   910.44 |  1946    |                 253 |                20 |                     10 |                48294 |               0.000266 |
| 81129930 |   153.14 |  1771.8  |                 163 |                55 |                     31 |                21418 |               0.00515  |
| 81129990 |   193.05 |  1469.2  |                 125 |                 9 |                      1 |                18664 |               0.000316 |

| comparison   | variant          |    beta |   se_cluster |   p_cluster |   p_ri |   pct_effect |   N |   n_product_months_adjusted |   n_missing_no_exports |
|:-------------|:-----------------|--------:|-------------:|------------:|-------:|-------------:|----:|----------------------------:|-----------------------:|
| both         | as_recorded      |  0.0687 |       0.2427 |      0.7867 | 0.8571 |          7.1 | 295 |                          71 |                     33 |
| both         | low_price_bound  |  0.0618 |       0.2397 |      0.8051 | 0.8857 |          6.4 | 296 |                          71 |                     33 |
| both         | high_price_bound |  0.0775 |       0.2437 |      0.7614 | 0.8571 |          8.1 | 296 |                          71 |                     33 |
| indium       | as_recorded      | -0.1548 |       0.1149 |      0.2357 | 0.5333 |        -14.3 | 248 |                          71 |                     33 |
| indium       | low_price_bound  | -0.161  |       0.1104 |      0.2044 | 0.4    |        -14.9 | 249 |                          71 |                     33 |
| indium       | high_price_bound | -0.1464 |       0.117  |      0.2662 | 0.5333 |        -13.6 | 249 |                          71 |                     33 |
| magnesium    | as_recorded      |  0.5152 |       0.1125 |      0.0102 | 0.4    |         67.4 | 200 |                          31 |                     33 |
| magnesium    | low_price_bound  |  0.5067 |       0.1073 |      0.0092 | 0.2    |         66   | 201 |                          31 |                     33 |
| magnesium    | high_price_bound |  0.5226 |       0.1151 |      0.0105 | 0.4    |         68.6 | 201 |                          31 |                     33 |
