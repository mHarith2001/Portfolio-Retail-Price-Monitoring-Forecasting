"""Price spread measures for Q1. Every notebook measures spread through this module.

Spread is measured across premises: each premise first gets one price per item and month
(the median of its records that month), so a premise that is priced daily does not
outweigh one priced weekly.

    outlier_bounds        per item: Q1 - 3 x IQR and Q3 + 3 x IQR over all its records in the window
    flag_outliers         marks records outside their item's bounds (flagged, never dropped at load)
    premise_month_prices  one price per item, premise and month
    cell_spread           per item, state and month: premises, median, IQR, P90 - P10, CV
    rolling_spread        per item and premise: CV and IQR share over a moving window of months (Q3)

Self-check: python src/dispersion.py
"""
import warnings

import numpy as np
import pandas as pd

OUTLIER_K = 3.0  # 3 x IQR, not 1.5: retail prices are legitimately wide across regions
SPREAD = ["iqr", "p90_p10", "cv"]


def outlier_bounds(rows, k=OUTLIER_K):
    """Return a frame indexed by item_code with low and high bounds."""
    q = rows.groupby("item_code")["price"].quantile([0.25, 0.75]).unstack()
    iqr = q[0.75] - q[0.25]
    return pd.DataFrame({"low": q[0.25] - k * iqr, "high": q[0.75] + k * iqr})


def flag_outliers(rows, bounds):
    """Return a boolean Series: True where a record lies outside its item's bounds."""
    b = bounds.reindex(rows["item_code"].to_numpy())
    return pd.Series((rows["price"].to_numpy() < b["low"].to_numpy()) | (rows["price"].to_numpy() > b["high"].to_numpy()),
                     index=rows.index)


def premise_month_prices(rows):
    """Return one median price per item, state, premise and month; missing prices are skipped."""
    keys = ["item_code", "state", "premise_code", "period"]
    return rows.dropna(subset=["price"]).groupby(keys, observed=True)["price"].median().reset_index()


def cell_spread(prices, min_premises):
    """Spread per item, state and month. Cells with fewer premises than min_premises keep their
    median but get no spread measure (status suppressed_thin)."""
    g = prices.groupby(["item_code", "state", "period"], observed=True)["price"]
    out = pd.DataFrame({
        "premises": g.size(), "median": g.median(),
        "iqr": g.quantile(0.75) - g.quantile(0.25),
        "p90_p10": g.quantile(0.9) - g.quantile(0.1),
        "cv": g.std() / g.mean(),  # sample standard deviation (n - 1)
    }).reset_index()
    thin = out["premises"] < min_premises
    out.loc[thin, SPREAD] = np.nan
    out["status"] = np.where(thin, "suppressed_thin", "computed")
    return out


def rolling_spread(wide, window):
    """Rolling CV and IQR share for each row of a wide price table (one row per item and
    premise, one column per month, in order). No month is filled: a position is computed when
    no month is missing, or when exactly one is missing and the window is 6 months or longer.
    Returns three arrays of rows x positions: cv, iqr_share (IQR / median) and missing months."""
    blocks = np.lib.stride_tricks.sliding_window_view(wide.to_numpy(float), window, axis=1)
    missing = np.isnan(blocks).sum(axis=2)
    ok = (missing == 0) | ((missing == 1) & (window >= 6))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # windows with too few months are discarded below
        cv = np.nanstd(blocks, axis=2, ddof=1) / np.nanmean(blocks, axis=2)
        q25, q50, q75 = np.nanpercentile(blocks, [25, 50, 75], axis=2)
    # Rounded so an unchanged price gives exactly 0, not 1e-16 floating-point noise that would rank it
    return np.where(ok, cv.round(9), np.nan), np.where(ok, ((q75 - q25) / q50).round(9), np.nan), missing


def _selftest():
    rows = pd.DataFrame({"item_code": [1] * 8, "state": ["A"] * 8, "premise_code": [1, 1, 2, 3, 4, 5, 6, 7],
                         "period": ["m"] * 8, "price": [10.0, 12.0, 10.0, 10.0, 12.0, 12.0, 11.0, 500.0]})
    b = outlier_bounds(rows)
    assert flag_outliers(rows, b).tolist() == [False] * 7 + [True]
    p = premise_month_prices(rows)
    assert len(p) == 7 and p.loc[p.premise_code == 1, "price"].item() == 11.0  # median of 10 and 12
    s = cell_spread(p[~p.premise_code.eq(7)], min_premises=5)
    assert s["premises"].item() == 6 and s["median"].item() == 11.0 and s["status"].item() == "computed"
    assert s["iqr"].item() == 1.5 and round(s["cv"].item(), 4) == round(np.std([11, 10, 10, 12, 12, 11], ddof=1) / 11, 4)
    t = cell_spread(p, min_premises=8)
    assert t["status"].item() == "suppressed_thin" and np.isnan(t["iqr"].item()) and t["median"].item() == 11.0

    # rolling_spread: full window, one missing month (kept at 6, dropped at 3), two missing (dropped)
    nan = np.nan
    w = pd.DataFrame([[1, 2, 3, 4, 5, 6], [1, 2, nan, 4, 5, 6], [1, nan, nan, 4, 5, 6]], dtype=float)
    cv, iq, miss = rolling_spread(w, 6)
    assert cv.shape == (3, 1) and miss[:, 0].tolist() == [0, 1, 2]
    assert np.isclose(cv[0, 0], np.std([1, 2, 3, 4, 5, 6], ddof=1) / 3.5) and np.isclose(iq[0, 0], (4.75 - 2.25) / 3.5)
    assert np.isclose(cv[1, 0], np.std([1, 2, 4, 5, 6], ddof=1) / 3.6) and np.isnan(cv[2, 0]) and np.isnan(iq[2, 0])
    flat, _, _ = rolling_spread(pd.DataFrame([[0.55] * 6]), 6)  # np.nanstd gives about 1e-16 here, not 0
    assert flat[0, 0] == 0.0  # an unchanged price scores exactly 0
    cv3, _, _ = rolling_spread(w, 3)
    assert cv3.shape == (3, 4) and np.isnan(cv3[1, :3]).all() and np.isclose(cv3[1, 3], np.std([4, 5, 6], ddof=1) / 5)
    print("dispersion.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
