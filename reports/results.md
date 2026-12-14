# Synthetic store · simulated currency units

4,197 existing customers. Forecast window from 2024-03-26 to 2024-06-24 exclusive.

| Forecast | Mean absolute error | Total bias |
| --- | ---: | ---: |
| recent | 97.77 | +10.7% |
| BG/NBD x spend | 84.76 | +5.2% |
| Boosting | 97.31 | -3.7% |

Gamma-Gamma population mean fallback for 0 one-time buyers. The fallback uses median repeat spend in the calibration period.

BG/NBD required numerical integration for 0 customers.

## Groups at the forecast date

| Group | Customers | Days since last order | Purchase days | Prior spend | Actual next 90 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frequent · recently active | 717 | 7 | 19 | 977 | 614.54 |
| Frequent · lapsed | 1288 | 109 | 6 | 293 | 47.16 |
| Occasional · lapsed | 1284 | 178 | 1 | 53 | 13.94 |
| Occasional · recently active | 908 | 12 | 3 | 102 | 123.27 |

Profile inputs are medians. Actual spend is a mean. Similar clusters can receive the same description.

![Retention and revenue by observed age](chart.png)

Each point pools acquisition cohorts with a full 30-day window. Month zero includes the initial purchase.
