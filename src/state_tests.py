"""Between-state tests for Q2. Every notebook tests state differences through this module.

Each premise gets one value per item: the median of its monthly prices over the window, so
the same shop is not counted once per record (prices cluster by premise). The premises are
then grouped by state.

    premise_values  one value per item and premise, with the number of months behind it
    kruskal_table   per item: Kruskal-Wallis H, p-value, epsilon-squared and group sizes
    dunn            per item: every pair of states, Dunn's z and raw two-sided p-value

Dunn's test uses the ranks of all states together (not re-ranked per pair) and corrects the
variance for ties. The p-values it returns are raw: the Benjamini-Hochberg correction is
applied by the caller over the whole family of tests (scipy.stats.false_discovery_control).

Self-check: python src/state_tests.py
"""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats


def premise_values(prices):
    """From one price per item, state, premise and month, return one median per item and premise."""
    g = prices.groupby(["item_code", "state", "premise_code"], observed=True)["price"]
    return pd.DataFrame({"price": g.median(), "months": g.size()}).reset_index()


def kruskal_table(values):
    """Kruskal-Wallis across states, one row per item. Epsilon-squared = H / (n - 1)."""
    rows = []
    for item, v in values.groupby("item_code", observed=True):
        groups = [s.to_numpy() for _, s in v.groupby("state", observed=True)["price"]]
        h, p = stats.kruskal(*groups)  # scipy corrects H for ties
        n = len(v)
        rows.append({"item_code": item, "states": len(groups), "premises": n,
                     "smallest_group": min(map(len, groups)), "h": h, "p": p, "epsilon_sq": h / (n - 1)})
    return pd.DataFrame(rows)


def dunn(values):
    """Dunn's test for one item: every pair of states, z and raw two-sided p-value."""
    v = values.reset_index(drop=True)
    ranks = stats.rankdata(v["price"])
    n = len(v)
    _, t = np.unique(v["price"], return_counts=True)
    var = n * (n + 1) / 12 - (t ** 3 - t).sum() / (12 * (n - 1))  # tie-corrected rank variance
    g = pd.DataFrame({"state": v["state"].astype(str), "rank": ranks}).groupby("state")["rank"].agg(["mean", "size"])
    out = []
    for a, b in combinations(g.index, 2):
        z = (g.at[a, "mean"] - g.at[b, "mean"]) / np.sqrt(var * (1 / g.at[a, "size"] + 1 / g.at[b, "size"]))
        out.append({"state_a": a, "state_b": b, "n_a": g.at[a, "size"], "n_b": g.at[b, "size"],
                    "z": z, "p": 2 * stats.norm.sf(abs(z))})
    return pd.DataFrame(out)


def _selftest():
    # premise_values: the median over months, and the months behind it
    pm = pd.DataFrame({"item_code": [1] * 4, "state": ["A"] * 4, "premise_code": [7, 7, 7, 8],
                       "period": ["m1", "m2", "m3", "m1"], "price": [1.0, 2.0, 9.0, 4.0]})
    pv = premise_values(pm)
    assert pv.set_index("premise_code").loc[7, ["price", "months"]].tolist() == [2.0, 3]

    # Hand-worked case without ties: ranks 1-9, mean ranks 2, 5, 8; variance 9*10/12 = 7.5
    v = pd.DataFrame({"item_code": 1, "state": list("AAABBBCCC"), "price": np.arange(1.0, 10.0)})
    d = dunn(v).set_index(["state_a", "state_b"])
    assert len(d) == 3 and np.isclose(d.at[("A", "C"), "z"], -6 / np.sqrt(7.5 * 2 / 3))
    assert np.isclose(d.at[("A", "C"), "p"], 2 * stats.norm.sf(6 / np.sqrt(5)))
    k = kruskal_table(v).iloc[0]
    assert np.isclose(k["epsilon_sq"], k["h"] / 8) and k["smallest_group"] == 3

    # With ties and two groups, Dunn's z squared equals scipy's tie-corrected Kruskal-Wallis H
    w = pd.DataFrame({"item_code": 1, "state": list("AAAAABBBB"), "price": [1, 2, 2, 3, 5, 2, 3, 3, 6.0]})
    z = dunn(w)["z"].item()
    h = stats.kruskal(w.price[w.state == "A"], w.price[w.state == "B"])[0]
    assert np.isclose(z ** 2, h), (z ** 2, h)
    # Epsilon-squared is the share of the variation in price ranks that lies between states
    r = pd.Series(stats.rankdata(w.price))
    between = w.groupby("state").size().mul(r.groupby(w.state).mean().sub(r.mean()) ** 2).sum()
    assert np.isclose(kruskal_table(w)["epsilon_sq"].item(), between / ((r - r.mean()) ** 2).sum())
    print("state_tests.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
