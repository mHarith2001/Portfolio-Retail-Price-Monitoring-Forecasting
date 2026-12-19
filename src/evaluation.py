"""Walk-forward forecast evaluation for Q4 (notebook 08).

Every series is monthly: one price per month, a missing month is NaN.

    origins                 the walk-forward splits: train on months 1..t, forecast the next 2
    mase_scale              mean one-month change over consecutive observed training months
    forecast                naive, seasonal naive, ETS and ARIMA forecasts from one training series
    walk_forward            every origin, horizon and model for one series, with the MASE scale
    sarimax_missing_check   shows that ARIMA (statsmodels SARIMAX) treats a missing month as missing

The model settings are fixed here, before any result was seen, and are the same for every item.
"""
import warnings
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.tsa.exponential_smoothing.ets import ETSModel
from statsmodels.tsa.statespace.sarimax import SARIMAX

MIN_TRAIN = 12  # a full year of training months before the first forecast
HORIZON = 2     # months ahead
SEASON = 12
MODELS = ["naive", "seasonal_naive", "ets", "arima"]


def origins(n_months, min_train=MIN_TRAIN, horizon=HORIZON):
    """Training length t of each origin; that origin forecasts months t+1 .. t+horizon (counted from 1)."""
    return list(range(min_train, n_months - horizon + 1))


def mase_scale(train):
    """Mean absolute change between consecutive observed months. A pair with a missing month is skipped."""
    return float(np.nanmean(np.abs(np.diff(train))))


def forecast(train, model, horizon=HORIZON):
    """Forecasts of the next `horizon` months from one training series (numpy array, NaN = missing).
    Naive and ETS need a complete series: a missing month takes the previous month's value, which uses
    training months only. ARIMA is given the missing month as missing."""
    filled = pd.Series(train).ffill().to_numpy()
    if model == "naive":
        return np.repeat(filled[-1], horizon)
    if model == "seasonal_naive":
        return train[len(train) - SEASON + np.arange(horizon)]  # the same month one year earlier
    if model == "ets":  # additive errors, damped additive trend, no seasonal term
        return ETSModel(filled, error="add", trend="add", damped_trend=True).fit(disp=False).forecast(horizon)
    if model == "arima":  # ARIMA(1,1,0): this month's change follows part of last month's change
        return SARIMAX(train, order=(1, 1, 0), trend="n").fit(disp=False).forecast(horizon)
    raise ValueError(model)


def walk_forward(y):
    """Every origin, horizon and model for one monthly series. A forecast is scored only when its target
    month was observed. Returns the forecast rows and a count of the warnings the model fits raised."""
    rows, warned = [], Counter()
    for t in origins(len(y)):
        train, scale = y[:t], mase_scale(y[:t])
        for model in MODELS:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                f = forecast(train, model)
            warned.update(f"{model}: {w.category.__name__}" for w in caught)
            for h in range(1, HORIZON + 1):
                rows.append({"origin": t - MIN_TRAIN + 1, "train_months": t, "horizon": h, "target_month": t + h,
                             "model": model, "forecast": f[h - 1], "actual": y[t + h - 1], "scale": scale})
    rows = pd.DataFrame(rows)
    rows["scored"] = rows.actual.notna()
    return rows, warned


def sarimax_missing_check():
    """A random walk with one missing month, fitted with a fixed variance of 1. If SARIMAX treats the month
    as missing, that month adds nothing to the likelihood and the next month is scored as a two-month
    step (variance 2). Returns (likelihood of the missing month, next month's, the expected value)."""
    y = np.array([10.0, 10.4, 10.1, np.nan, 10.9, 11.2, 10.8])
    llf = SARIMAX(y, order=(0, 1, 0)).smooth([1.0]).llf_obs
    return llf[3], llf[4], norm.logpdf(y[4] - y[2], scale=np.sqrt(2))


def _selftest():
    assert origins(24) == list(range(12, 23))  # 11 origins: train 12..22 months
    assert mase_scale(np.array([1.0, 2.0, 4.0, np.nan, 5.0])) == 1.5  # (1 + 2) / 2, pairs with the gap skipped
    assert list(forecast(np.array([1.0, 2.0, np.nan]), "naive")) == [2.0, 2.0]
    assert list(forecast(np.arange(1.0, 14.0), "seasonal_naive")) == [2.0, 3.0]  # months 14, 15 <- months 2, 3

    # A 24-month series with month 14 missing: exactly the two forecasts aimed at it go unscored
    y = 10 + 0.05 * np.arange(24) + 0.3 * np.sin(np.arange(24))
    y[13] = np.nan
    rows, _ = walk_forward(y)
    assert len(rows) == 11 * 2 * len(MODELS)
    unscored = rows[~rows.scored]
    assert set(unscored.target_month) == {14} and len(unscored) == 2 * len(MODELS)
    assert set(zip(unscored.origin, unscored.horizon)) == {(1, 2), (2, 1)}
    at3 = rows[(rows.origin == 3) & (rows.model == "naive")]  # trained to month 14: month 13 carried forward
    assert (at3.forecast == y[12]).all()
    assert rows.forecast.notna().all()

    missing, after, expected = sarimax_missing_check()
    assert missing == 0 and np.isclose(after, expected)
    print("evaluation.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
