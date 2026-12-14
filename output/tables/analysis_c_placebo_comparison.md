### Analysis C: fibre vs placebo, change in China's share of imports

PENDING PROF. MA'S APPROVAL. Descriptive, with no inference. Pre = 2021-01 to 2023-07, post = 2023-08 to 2024-11. Fibre is 900110 and 854470; placebos are 854442 and 854449.

**Headline: change in value share, percentage points, post minus pre**

| reporterISO   |   900110 |   854470 |   854442 |   854449 |
|:--------------|---------:|---------:|---------:|---------:|
| DEU           |     -3.5 |     -7.8 |     -1   |      0.5 |
| JPN           |      0.5 |     -0.1 |     -2.2 |     -3.8 |
| KOR           |     -9   |      0.6 |     -4.4 |      3.1 |
| USA           |    -11.5 |      1.2 |     -4.2 |     -1.1 |

**Value share, percent, pre to post**

| reporterISO   | 900110       | 854470       | 854442       | 854449       |
|:--------------|:-------------|:-------------|:-------------|:-------------|
| DEU           | 9.8 to 6.2   | 25.0 to 17.2 | 29.7 to 28.7 | 4.3 to 4.8   |
| JPN           | 11.4 to 12.0 | 46.3 to 46.2 | 62.5 to 60.4 | 31.7 to 27.9 |
| KOR           | 60.9 to 51.8 | 48.6 to 49.2 | 48.5 to 44.1 | 40.8 to 43.9 |
| USA           | 15.7 to 4.2  | 6.7 to 7.9   | 36.3 to 32.1 | 5.6 to 4.4   |

**Does fibre stand out?** A fibre code stands out only if its absolute change is larger than that of both placebos for that importer.

| reporterISO   |    hs6 |   d_share_pp | stands_out   |
|:--------------|-------:|-------------:|:-------------|
| DEU           | 854470 |         -7.8 | True         |
| DEU           | 900110 |         -3.5 | True         |
| JPN           | 854470 |         -0.1 | False        |
| JPN           | 900110 |          0.5 | False        |
| KOR           | 854470 |          0.6 | False        |
| KOR           | 900110 |         -9   | True         |
| USA           | 854470 |          1.2 | False        |
| USA           | 900110 |        -11.5 | True         |

**Value share, post minus the last 12 pre months (2022-08 to 2023-07), percentage points.** A much smaller number than the headline means most of the change came before the event.

| reporterISO   |   900110 |   854470 |   854442 |   854449 |
|:--------------|---------:|---------:|---------:|---------:|
| DEU           |     -3.8 |     -6.6 |     -1.3 |     -0.4 |
| JPN           |      2.9 |     -1.2 |     -2.8 |     -4.9 |
| KOR           |    -16.1 |      3.9 |     -4   |      2   |
| USA           |    -12.7 |      2   |     -1.3 |     -0.2 |

**Pre-period standard deviation of the monthly value share, percentage points.** A guide to how much a series moves anyway.

| reporterISO   |   900110 |   854470 |   854442 |   854449 |
|:--------------|---------:|---------:|---------:|---------:|
| DEU           |      3.4 |      6.7 |      2.8 |      1.2 |
| JPN           |      6.3 |      6.6 |      2.6 |      2.9 |
| KOR           |     13   |      9.5 |      2.9 |      5   |
| USA           |      6.6 |      1.7 |      3.3 |      1.8 |

**World imports, million USD per month, pre to post.** Fibre markets are much smaller than the placebo markets, so their shares can swing more for that reason alone.

| reporterISO   | 900110       | 854470         | 854442         | 854449         |
|:--------------|:-------------|:---------------|:---------------|:---------------|
| DEU           | 11.2 to 8.1  | 37.3 to 31.8   | 264.8 to 257.9 | 288.2 to 286.5 |
| JPN           | 4.6 to 3.1   | 9.7 to 8.1     | 162.5 to 140.0 | 40.2 to 41.2   |
| KOR           | 4.8 to 3.4   | 6.8 to 6.3     | 68.6 to 72.4   | 21.9 to 22.6   |
| USA           | 23.3 to 14.9 | 200.6 to 194.5 | 581.1 to 625.1 | 272.3 to 264.4 |

**Secondary: change in weight share, percentage points.** Only months with both a W00 and a China weight. US fibre has no W00 weight in any month, so it is blank. Month counts and a version without estimated weights are in the CSV.

| reporterISO   |   900110 |   854470 |   854442 |   854449 |
|:--------------|---------:|---------:|---------:|---------:|
| DEU           |     -2.2 |    -15.7 |      1.2 |      1.1 |
| JPN           |      2.8 |    -10.1 |     -2.1 |     -0.3 |
| KOR           |      2.2 |      1.9 |     -3.5 |      2.1 |
| USA           |    nan   |    nan   |     -4.2 |      1.6 |
