# How much will existing customers spend in the next 90 days?

A retention team wants to know where expected revenue is concentrated before allocating a test budget. This case study compares two forecasting methods, groups customers by purchase history and proposes three experiments.

**Public data decision — hold the budget forecast.** On [5,281 UCI customers](reports/public/results.md), BG/NBD with a spend estimate had the lowest customer-level absolute error (£391). Even the closest aggregate forecast fell 29% short. I would check the holiday period against earlier autumn windows before sizing a retention budget. The report identifies 1,655 one-time customers who needed a fallback spend estimate and 300 forecasts evaluated by numerical integration.

**What the simulation shows** — For individual forecasts I would start with the purchase-frequency and spend model. Its mean absolute error was 84.76 simulated units, compared with 97.31 for boosting. For aggregate planning I would also check boosting because its total was closer to actual spend.

![Purchase rate and spend by customer age](reports/chart.png)

**[See the forecast comparison](reports/results.md)** · [Read the strategy memo](docs/strategy_memo.md) · [Data rules](docs/data.md)

Here LTV means **90-day gross purchase value per existing customer**. The horizon is short enough to test against observed purchases. Margin, returns, discount costs and revenue beyond the horizon are outside this estimate.

| Method | What it learns |
| --- | --- |
| Recent spend | Carry the previous 90 days forward as a baseline. |
| BG/NBD × Gamma-Gamma | Forecast repeat purchase days, then multiply by estimated spend per purchase day. |
| Gradient boosting | Learn the relationship between prior behavior and the next 90 days at an earlier cutoff. |

Compare per-customer absolute error and total revenue bias together. A method can look good by predicting zero for most shoppers while badly understating total demand. K-means groups are descriptive. High predicted value alone does not justify a discount.

## Run with retailer transactions

Run `python public_sample.py` for the UCI analysis. The workbook stays in temporary storage. The report and chart go to `reports/public/`.

The optional source is [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) by Daqing Chen, UCI Machine Learning Repository, [DOI 10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extract the workbook and run `python run.py --workbook data/online_retail_II.xlsx`. Both sheets are combined and cleaned. No workbook or customer rows are committed.

## Run it

Use Python 3.11 in a fresh virtual environment. The default run uses seeded synthetic data and needs no account.

```sh
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
```

Open [the generated report](reports/results.md) or see the [latest verification run](https://github.com/YoungAldehyde/customer-ltv-and-segmentation/actions).

## 한국어 요약

기존 고객의 향후 90일 구매액을 예측합니다. 단순 기준선, 확률 모형, 머신러닝을 같은 기간에 비교하고 고객군별로 어떤 실험을 먼저 할지 제안합니다. UCI 고객 5,281명 분석에서는 오차가 가장 작은 총액 예측도 실제보다 29% 낮아 예산 적용을 보류했습니다.
