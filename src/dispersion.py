"""Price spread measures for Q1. Every notebook measures spread through this module.

Spread is measured across premises: each premise first gets one price per item and month
(the median of its records that month), so a premise that is priced daily does not
outweigh one priced weekly.

    outlier_bounds        per item: Q1 - 3 x IQR and Q3 + 3 x IQR over all its records in the window
    flag_outliers         marks records outside their item's bounds (flagged, never dropped at load)
    premise_month_prices  one price per item, premise and month
    cell_spread           per item, state and month: premises, median, IQR, P90 - P10, CV

Self-check: python src/dispersion.py
"""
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
    print("dispersion.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
