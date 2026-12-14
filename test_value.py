import pandas as pd
from run import synthetic, clean, features, outcome, WINDOW, cohort


def test_cutoff_and_zero_buyers():
    d, end = synthetic(120)
    cut = end - WINDOW
    a = features(d, cut)
    d.loc[d.day >= cut, "amount"] = 555
    pd.testing.assert_frame_equal(a, features(d, cut))
    y = outcome(d, cut, a.index)
    assert y.index.equals(a.index) and (y == 0).any()
    assert cohort(d, end)[1, 0] == 1


def test_credits_duplicates_and_daily_grain():
    d = pd.DataFrame(
        {
            "Customer ID": [2, 2, 2, 2, None],
            "Invoice": ["1", "1", "C1", "2", "3"],
            "InvoiceDate": ["2021-01-01"] * 5,
            "Quantity": [1, 1, -1, 2, 9],
            "Price": [3] * 5,
        }
    )
    assert clean(d).amount.tolist() == [9]


def test_end_exclusive():
    day = pd.Timestamp("2024-04-01")
    d = pd.DataFrame(dict(id=[1, 1], day=[day, day + WINDOW], amount=[5, 10]))
    assert outcome(d, day, [1, 2]).tolist() == [5, 0]


def test_gamma_boundary_keeps_repeat_posterior():
    from run import posterior_spend

    frame = pd.DataFrame(dict(frequency=[0, 2], mean_repeat=[0.0, 20.0]))
    result, count = posterior_spend(frame, dict(p=2.0, q=1.0, v=4.0), 17.0)
    assert count == 1 and result.tolist() == [17.0, 22.0]
    finite, count = posterior_spend(frame, dict(p=2.0, q=3.0, v=4.0), 17.0)
    assert count == 0 and finite.tolist() == [4.0, 88 / 6]


def test_invalid_closed_form_is_integrated():
    from run import stable_counts
    import numpy as np

    class Model:
        params_ = dict(r=1, alpha=10, a=1, b=1)

        def predict(self, *args):
            return np.array([np.nan, 12.0])

        def conditional_probability_alive(self, *args):
            return np.ones(1)

    f = pd.DataFrame(dict(frequency=[0, 1], recency=[0, 1], age=[80, 80]))
    result, count = stable_counts(Model(), f)
    # For uniform dropout and a unit rate ratio, integrate 1/(1+u) on [0,1].
    assert count == 1 and np.isclose(result.iloc[0], np.log(2))
    assert result.iloc[1] == 12


def test_same_prediction_has_zero_paired_error():
    from run import METHODS, uncertainty

    f = pd.DataFrame({n: [1.0, 4.0, 7.0] for n in METHODS})
    f["Actual"] = [0.0, 4.0, 9.0]
    point, ci, delta = uncertainty(f, 30)
    assert (point == 1).all() and (delta == 0).all()
