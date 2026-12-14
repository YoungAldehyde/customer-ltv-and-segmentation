# Synthetic data (simulated currency)

![Spending by decile and total error](chart.png)

## 2024-03-26 to 2024-06-24 (end excluded)

4,197 existing customers.

| Forecast | MAE [95% interval] | MAE minus recent [95% interval] | Total bias |
| --- | ---: | ---: | ---: |
| recent | 97.77 [90.27, 106.12] | 0.00 [0.00, 0.00] | +10.7% |
| BG/NBD x spend | 84.76 [78.58, 90.90] | -13.01 [-17.39, -8.94] | +5.2% |
| Boosting | 97.31 [89.55, 107.41] | -0.47 [-5.97, 5.63] | -3.7% |
| Zero | 150.39 [134.88, 167.70] | 52.62 [38.62, 66.40] | -100.0% |
| Prior median | 150.39 [134.88, 167.70] | 52.62 [38.62, 66.40] | -100.0% |

Prior fallback for 0 single-purchase customers. Numerical integration for 0 customers.

Intervals use 1,000 customer resamples with the same draws for all forecasts. They condition on the fitted models. A negative paired difference favors the candidate. The prior median uses the previous 90 days among customers already known at that window's start.


## Groups at the forecast date

| Group | Customers | Days since last order | Purchase days | Prior spend | Actual next 90 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frequent · recently active | 717 | 7 | 19 | 977 | 614.54 |
| Frequent · lapsed | 1288 | 109 | 6 | 293 | 47.16 |
| Occasional · lapsed | 1284 | 178 | 1 | 53 | 13.94 |
| Occasional · recently active | 908 | 12 | 3 | 102 | 123.27 |

Profile inputs are medians. Actual spend is a mean. Similar clusters can receive the same description.

![Retention and revenue by observed age](cohorts.png)

Each point pools acquisition cohorts with a full 30-day window. Month zero includes the initial purchase.
