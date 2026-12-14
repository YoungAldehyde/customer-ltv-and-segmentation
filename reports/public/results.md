# UCI Online Retail II (GBP)

![Spending by decile and total error](chart.png)

## 2011-09-10 to 2011-12-09 (end excluded)

5,281 existing customers.

| Forecast | MAE [95% interval] | MAE minus recent [95% interval] | Total bias |
| --- | ---: | ---: | ---: |
| recent | 421.19 [367.83, 479.80] | 0.00 [0.00, 0.00] | -35.2% |
| BG/NBD x spend | 391.14 [342.49, 448.06] | -30.05 [-54.33, -10.13] | -35.7% |
| Boosting | 423.68 [367.52, 485.11] | 2.49 [-25.20, 33.19] | -29.0% |
| Zero | 541.27 [465.98, 625.63] | 120.08 [83.24, 164.66] | -100.0% |
| Prior median | 541.27 [465.98, 625.63] | 120.08 [83.24, 164.66] | -100.0% |

Prior fallback for 1,655 single-purchase customers. Numerical integration for 300 customers.

### Same season one year earlier

## 2010-09-10 to 2010-12-09 (end excluded)

3,373 existing customers.

| Forecast | MAE [95% interval] | MAE minus recent [95% interval] | Total bias |
| --- | ---: | ---: | ---: |
| recent | 535.52 [484.46, 584.09] | 0.00 [0.00, 0.00] | -30.0% |
| BG/NBD x spend | 532.56 [477.51, 587.12] | -2.96 [-26.93, 21.37] | -35.7% |
| Boosting | 578.76 [515.14, 640.79] | 43.24 [2.54, 82.20] | -19.3% |
| Zero | 739.85 [649.17, 841.36] | 204.33 [147.47, 268.21] | -100.0% |
| Prior median | 739.85 [649.17, 841.36] | 204.33 [147.47, 268.21] | -100.0% |

Prior fallback for 1,354 single-purchase customers. Numerical integration for 30 customers.

The lookback is shorter in the earlier window. These two periods help diagnose recurring bias but cannot identify a seasonal cause.

Intervals use 1,000 customer resamples with the same draws for all forecasts. They condition on the fitted models. A negative paired difference favors the candidate. The prior median uses the previous 90 days among customers already known at that window's start.


## Groups at the forecast date

| Group | Customers | Days since last order | Purchase days | Prior spend | Actual next 90 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Occasional · lapsed | 2080 | 330 | 1 | 292 | 82.99 |
| Frequent · recently active | 926 | 20 | 12 | 4883 | 2050.76 |
| Frequent · lapsed | 1614 | 167 | 4 | 1423 | 327.01 |
| Occasional · recently active | 661 | 30 | 2 | 552 | 391.86 |

Profile inputs are medians. Actual spend is a mean. Similar clusters can receive the same description.

![Retention and revenue by observed age](cohorts.png)

Each point pools acquisition cohorts with a full 30-day window. Month zero includes the initial purchase.

## Source

Daqing Chen · [Online Retail II](https://doi.org/10.24432/C5CG6D) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both worksheets were combined and purchase days aggregated.

Archive SHA-256 `572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb`
