"""Purchase-day forecasts with a fixed 90-day outer holdout."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from lifetimes import BetaGeoFitter, GammaGammaFitter
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler

WINDOW = pd.Timedelta(days=90)
FEATURES = ["frequency", "recency", "age", "gap", "mean_repeat", "spend", "recent"]


def synthetic(n=4500, seed=64):
    rng = np.random.default_rng(seed)
    rows = []
    for customer in range(n):
        start = rng.integers(0, 480)
        stop = min(540, start + 1 + int(rng.exponential(360)))
        cadence = rng.gamma(1.2, 45)
        typical = rng.lognormal(3.6, 0.7)
        day = start
        while day < stop:
            rows.append((customer, day, round(typical * rng.lognormal(0, 0.42), 2)))
            day += 1 + int(rng.exponential(cadence))
    frame = pd.DataFrame(rows, columns=["id", "day", "amount"])
    frame["day"] = pd.Timestamp("2023-01-01") + pd.to_timedelta(frame.day, unit="D")
    return frame, pd.Timestamp("2023-01-01") + pd.Timedelta(days=540)


def clean(raw):
    d = (
        raw.drop_duplicates()
        .dropna(subset=["Customer ID", "Invoice", "InvoiceDate"])
        .copy()
    )
    d = d[
        ~d.Invoice.astype(str).str.upper().str.startswith("C")
        & (d.Quantity > 0)
        & (d.Price > 0)
    ].copy()
    d["day"] = pd.to_datetime(d.InvoiceDate).dt.normalize()
    d["amount"] = d.Price * d.Quantity
    return (
        d.rename(columns={"Customer ID": "id"})
        .groupby(["id", "day"], as_index=False)
        .amount.sum()
    )


def features(data, cut):
    d = data[data.day < cut].sort_values("day")
    g = d.groupby("id")
    first, last = g.day.min(), g.day.max()
    f = pd.DataFrame(
        {
            "frequency": g.size() - 1,
            "recency": (last - first).dt.days,
            "age": (cut - first).dt.days,
            "gap": (cut - last).dt.days,
            "spend": g.amount.sum(),
        }
    )
    f["mean_repeat"] = (f.spend - g.amount.first()) / f.frequency.clip(lower=1)
    f["recent"] = (
        d[d.day >= cut - WINDOW]
        .groupby("id")
        .amount.sum()
        .reindex(f.index, fill_value=0)
    )
    return f


def outcome(data, cut, ids):
    mask = (data.day >= cut) & (data.day < cut + WINDOW)
    return data[mask].groupby("id").amount.sum().reindex(ids, fill_value=0)


def posterior_spend(f, params, fallback):
    """Gamma-Gamma conditional mean, including a boundary estimate at q=1."""
    p, q, v = (float(params[k]) for k in ("p", "q", "v"))
    if p <= 0 or q < 1 or v <= 0 or not np.isfinite([p, q, v]).all():
        raise ValueError("Invalid Gamma-Gamma parameters")
    # At q=1 the population mean is undefined. Repeat posteriors remain finite.
    denom = p * f.frequency + (q - 1)
    spend = p * (v + f.frequency * f.mean_repeat) / denom.where(denom > 0)
    missing_prior = (f.frequency == 0) & (q <= 1.000001)
    return spend.mask(missing_prior, fallback), int(missing_prior.sum())


def stable_counts(bg, f, days=90):
    """Integrate the BG/NBD posterior for rows with an unstable closed form."""
    from scipy.special import roots_jacobi

    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        values = pd.Series(
            np.asarray(bg.predict(days, f.frequency, f.recency, f.age)), index=f.index
        )
    bad = ~np.isfinite(values) | (values < 0)
    r, alpha, a, b = (float(bg.params_[k]) for k in ("r", "alpha", "a", "b"))
    for x, group in f.loc[bad].groupby("frequency"):
        # u | alive follows Beta(a,b+x). Transform the quadrature from [-1,1].
        nodes, weights = roots_jacobi(64, b + x - 1, a - 1)
        u = (nodes + 1) / 2
        alive = np.asarray(
            bg.conditional_probability_alive(group.frequency, group.recency, group.age)
        )
        share = days / (alpha + group.age.to_numpy()[:, None])
        conditional = -np.expm1(-(r + x) * np.log1p(share * u)) / u
        values.loc[group.index] = alive * (conditional @ (weights / weights.sum()))
    return values, int(bad.sum())


def probabilistic(f):
    bg = BetaGeoFitter(penalizer_coef=0.01)
    bg.fit(f.frequency, f.recency, f.age)
    expected, integrated = stable_counts(bg, f)
    repeat = f[f.frequency > 0]
    money = GammaGammaFitter(penalizer_coef=0.001)
    money.fit(repeat.frequency, repeat.mean_repeat, q_constraint=True)
    spend, count = posterior_spend(f, money.params_, repeat.mean_repeat.median())
    return expected * spend, count, integrated


def forecast(d, end):
    cut = end - WINDOW
    train = features(d, cut - WINDOW)
    y = outcome(d, cut - WINDOW, train.index)
    f = features(d, cut)
    model = HistGradientBoostingRegressor(
        loss="poisson", max_leaf_nodes=12, max_iter=70, random_state=31
    )
    model.fit(train[FEATURES], y)
    f["Boosting"] = model.predict(f[FEATURES])
    f["BG/NBD x spend"], count, integrated = probabilistic(f)
    f.attrs.update(prior_fallback=count, integrated=integrated)
    f["Actual"] = outcome(d, cut, f.index)
    x = StandardScaler().fit_transform(np.log1p(f[["gap", "frequency", "spend"]]))
    f["group"] = KMeans(n_clusters=4, n_init=15, random_state=71).fit_predict(x)
    return f


def cohort(d, end):
    # Align on first purchase day. Keep complete 30-day windows only.
    first = d.groupby("id").day.min()
    rows = []
    for month in range(12):
        eligible = first[first + pd.Timedelta(days=(month + 1) * 30) <= end]
        elapsed = (d.day - d.id.map(eligible)).dt.days
        current = d[elapsed.between(month * 30, (month + 1) * 30 - 1)]
        if len(eligible):
            rows.append(
                (
                    month,
                    current.id.nunique() / len(eligible),
                    current.amount.sum() / len(eligible),
                )
            )
    return np.array(rows).T


METHODS = ["recent", "BG/NBD x spend", "Boosting", "Zero", "Prior median"]


def uncertainty(f, draws=1000):
    absolute = np.abs(f[METHODS].to_numpy() - f.Actual.to_numpy()[:, None])
    if not np.isfinite(absolute).all() or (f[METHODS] < 0).any().any():
        raise ValueError("Nonfinite or negative forecast")
    point = absolute.mean(axis=0)
    rng = np.random.default_rng(1729)
    boot = np.array(
        [absolute[rng.integers(len(f), size=len(f))].mean(axis=0) for _ in range(draws)]
    )
    return (
        point,
        np.quantile(boot, [0.025, 0.975], axis=0),
        np.quantile(boot - boot[:, 0, None], [0.025, 0.975], axis=0),
    )


def report(d, end):
    cut = end - WINDOW
    f = forecast(d, end)
    f["Zero"] = 0.0
    historical = features(d, cut - WINDOW)
    f["Prior median"] = outcome(d, cut - WINDOW, historical.index).median()
    mae, ci, gap = uncertainty(f)
    lines = [
        f"## {cut.date()} to {end.date()} (end excluded)",
        "",
        f"{len(f):,} existing customers.",
        "",
        "| Forecast | MAE [95% interval] | MAE minus recent [95% interval] | Total bias |",
        "| --- | ---: | ---: | ---: |",
    ]
    bias = f[METHODS].sum() / f.Actual.sum() - 1
    for j, name in enumerate(METHODS):

        def cell(v, ci):
            return f"{v:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]"

        lines.append(
            f"| {name} | {cell(mae[j], ci[:, j])} | {cell(mae[j] - mae[0], gap[:, j])} | {bias[name]:+.1%} |"
        )
    lines += [
        "",
        f"Prior fallback for {f.attrs['prior_fallback']:,} single-purchase customers. Numerical integration for {f.attrs['integrated']:,} customers.",
        "",
    ]
    return f, lines, bias


def main():
    import matplotlib.pyplot as plt

    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook")
    args = parser.parse_args()
    if args.workbook:
        d = clean(
            pd.concat(
                pd.read_excel(args.workbook, sheet_name=None).values(),
                ignore_index=True,
            )
        )
        end = d.day.max()
        d = d[d.day < end]
        label = "UCI Online Retail II (GBP)"
    else:
        d, end = synthetic()
        label = "Synthetic data (simulated currency)"
    f, lines, bias = report(d, end)
    lines = [
        f"# {label}",
        "",
        "![Spending by decile and total error](chart.png)",
        "",
        *lines,
    ]
    if args.workbook:
        _, previous, _ = report(d, end - pd.DateOffset(years=1))
        lines += [
            "### Same season one year earlier",
            "",
            *previous,
            "The lookback is shorter in the earlier window. These two periods help diagnose recurring bias but cannot identify a seasonal cause.",
            "",
        ]
    lines += [
        "Intervals use 1,000 customer resamples with the same draws for all forecasts. They condition on the fitted models. A negative paired difference favors the candidate. The prior median uses the previous 90 days among customers already known at that window's start.",
        "",
    ]
    lines += [
        "",
        "## Groups at the forecast date",
        "",
        "| Group | Customers | Days since last order | Purchase days | Prior spend | Actual next 90 days |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for _, g in f.groupby("group"):
        role = "Frequent" if g.frequency.median() >= 3 else "Occasional"
        role += " · recently active" if g.gap.median() < 60 else " · lapsed"
        lines.append(
            f"| {role} | {len(g)} | {g.gap.median():.0f} | {g.frequency.median() + 1:.0f} | {g.spend.median():.0f} | {g.Actual.mean():.2f} |"
        )
    lines += [
        "",
        "Profile inputs are medians. Actual spend is a mean. Similar clusters can receive the same description.",
        "",
        "![Retention and revenue by observed age](cohorts.png)",
        "",
        "Each point pools acquisition cohorts with a full 30-day window. Month zero includes the initial purchase.",
    ]
    out = Path("reports")
    out.mkdir(exist_ok=True)
    age, ret, value = cohort(d, end)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
    for ax, y, title in zip(
        axes,
        [ret * 100, value],
        ["Share purchasing (%)", "Spend per eligible customer"],
    ):
        ax.plot(age, y, marker="o", color="#126456")
        ax.set(title=title, xlabel="30-day periods since first purchase")
    fig.suptitle(label + " | Cohorts by age")
    fig.tight_layout()
    fig.savefig(out / "cohorts.png", dpi=130)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8))
    bucket = pd.qcut(f["BG/NBD x spend"].rank(method="first"), 10, labels=False) + 1
    means = f.groupby(bucket)[["BG/NBD x spend", "Actual"]].mean()
    left.plot(means.index, means.Actual, marker="o", label="Actual", color="#167761")
    left.plot(
        means.index,
        means["BG/NBD x spend"],
        marker="o",
        label="BG/NBD x spend",
        color="#3b5e93",
    )
    left.set(
        xlabel="Predicted spend decile (low to high)",
        ylabel="Average next 90 days",
        xticks=range(1, 11),
    )
    left.legend()
    right.barh(
        METHODS,
        bias * 100,
        color=["#939dab", "#3b5e93", "#167761", "#adb3bd", "#adb3bd"],
    )
    right.set_xlabel("Total bias (%)")
    right.axvline(0, color="#303030", linewidth=0.8)
    fig.suptitle(label + " | 90 days from " + str((end - WINDOW).date()))
    fig.tight_layout()
    fig.savefig(out / "chart.png", dpi=130)
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
