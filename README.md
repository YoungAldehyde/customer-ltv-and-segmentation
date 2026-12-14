# Can a better customer forecast still miss the budget?

**Yes.** The best individual forecast missed the total by **35.7%**. Across 5,281 customers in UCI Online Retail II, a BG/NBD purchase model paired with a spend estimate reduced mean absolute error from £421.19 to £391.14. The highest predicted spending group spent substantially more than forecast.

![UCI Online Retail II. Actual and predicted spending by decile alongside aggregate bias](reports/public/chart.png)

[Both autumn backtests](reports/public/results.md) · [Data rules](docs/data.md) · [Segment and retention tests](docs/strategy_memo.md)

## Two decisions from one backtest

**Customer targeting.** The paired difference in absolute error was -£30.05 per customer (95% interval -£54.33 to -£10.13) versus carrying recent spend forward. Use the scores to design a retention experiment. A high forecast alone gives no evidence that a discount will change behavior.

**Budget planning.** Even the closest aggregate prediction, from gradient boosting, was 29.0% below the total. A separate test on 3,373 existing customers in the same months of 2010 also found a 35.7% shortfall for the purchase model. Its customer-level advantage that year was uncertain (difference -£2.96, interval -£26.93 to +£21.37). Check seasonal calibration on additional periods before committing a budget.

Here LTV covers 90 days of gross purchase value for existing customers. The model multiplies expected purchase days by estimated spend per purchase day. Both intervals use 1,000 paired customer resamples with forecasts held fixed. Neither test identifies the cause of the shortfall.

## Synthetic data

The simulated store draws repeat activity and spend from distributions close to the model's assumptions. Its [forecast and cohort report](reports/results.md) illustrates how those assumptions affect the comparison.

![Synthetic data, customer spending and total bias](reports/chart.png)

## Data and credit

Daqing Chen, [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, [DOI 10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both worksheets are combined before aggregating purchase days.

## Reproduce it

Use Python 3.11 in a fresh environment. Run the first three commands for the synthetic example and tests. The last command downloads the public dataset into temporary storage and writes aggregate results to `reports/public/`. No source rows are committed.

```sh
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
python public_sample.py
```

[See the verification runs](https://github.com/YoungAldehyde/customer-ltv-and-segmentation/actions)

## 한국어 요약

UCI 리테일 기존 고객 5,281명의 90일 구매액을 예측했습니다. 고객별 절대오차가 평균 30.05파운드 줄었지만 총액은 35.7% 낮게 예측했습니다. 고객군별 실험과 예산 책정에 서로 다른 판단 기준이 필요한 이유를 보여줍니다.
