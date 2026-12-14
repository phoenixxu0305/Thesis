### Destination version (product x destination x month, a_pd + g_dt)

Balanced over (product, destination) pairs that ever trade, with zeros filled, so the PPML rows capture the extensive-margin collapse while destination-by-month fixed effects absorb local demand. Identification comes from destinations that trade both treated and comparison products in the same month, which is a thin slice, so treat this as a controlled cross-check of the product-month result, not a more precise estimate.

| outcome        | estimator   |    beta |   se_cluster |   p_cluster |   pct_effect |    N |
|:---------------|:------------|--------:|-------------:|------------:|-------------:|-----:|
| log_value      | ols         |  0.4033 |       0.261  |      0.1733 |         49.7 | 1864 |
| log_quantity   | ols         |  0.0121 |       0.5099 |      0.9819 |          1.2 | 1750 |
| log_unit_value | ols         |  0.3557 |       0.3458 |      0.3434 |         42.7 | 1750 |
| value          | ppml        | -0.7733 |       0.3864 |      0.0453 |        -53.9 | 7063 |
| quantity       | ppml        | -0.8031 |       0.2156 |      0.0002 |        -55.2 | 6715 |
