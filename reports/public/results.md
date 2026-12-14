# UCI Online Retail II · GBP

5,281 existing customers. Forecast window from 2011-09-10 to 2011-12-09 exclusive.

| Forecast | Mean absolute error | Total bias |
| --- | ---: | ---: |
| recent | 421.19 | -35.2% |
| BG/NBD x spend | 391.14 | -35.7% |
| Boosting | 423.68 | -29.0% |

Gamma-Gamma population mean fallback for 1,655 one-time buyers. The fallback uses median repeat spend in the calibration period.

BG/NBD required numerical integration for 300 customers.

## Groups at the forecast date

| Group | Customers | Days since last order | Purchase days | Prior spend | Actual next 90 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Occasional · lapsed | 2080 | 330 | 1 | 292 | 82.99 |
| Frequent · recently active | 926 | 20 | 12 | 4883 | 2050.76 |
| Frequent · lapsed | 1614 | 167 | 4 | 1423 | 327.01 |
| Occasional · recently active | 661 | 30 | 2 | 552 | 391.86 |

Profile inputs are medians. Actual spend is a mean. Similar clusters can receive the same description.

![Retention and revenue by observed age](chart.png)

Each point pools acquisition cohorts with a full 30-day window. Month zero includes the initial purchase.

## Source

Daqing Chen · [Online Retail II](https://doi.org/10.24432/C5CG6D) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both worksheets were combined and purchase days aggregated.

Archive SHA-256 `572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb`
