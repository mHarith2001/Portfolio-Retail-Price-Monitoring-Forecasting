"""Premise panels. Every notebook takes its panel definition from this module.

A premise is present in a month when it reported any item that month, never judged from
the one item under study: a shop that reports 40 items but not the 41st has not left the
survey. Presence is counted after the load rules in load.py.

    cells          item x premise x month record counts, after the load rules
    raw_presence   months present per premise before the load rules (comparison only)
    presence       months present per premise, from cells
    assign_panels  balanced (every month) and near-balanced (at least 15 of 24 months)

Self-check: python src/panel.py
"""
import math

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

import load

NEAR_BALANCED_SHARE = 0.625  # at least 15 of 24 months; at 18 the two panels were 95.7% the same


def cells(months, item_lookup, premise_lookup, raw_dir=load.RAW_DIR):
    """Return (one row per premise, item and month with its record count, load log)."""
    def count(df, period):
        return (df.groupby(["premise_code", "item_code"]).size().rename("rows").reset_index()
                  .astype({"premise_code": "int32", "item_code": "int32", "rows": "int32"}).assign(period=period))
    out, log = load.load_window(months, [], count, item_lookup, premise_lookup, raw_dir)
    return out.astype({"period": "category"}), log


def raw_presence(months, raw_dir=load.RAW_DIR):
    """Months present per premise from any row before the load rules drop anything."""
    seen = [pd.DataFrame({"premise_code": pc.unique(load.cast_fact(
                pq.read_table(raw_dir / f"pc_{p}.parquet", columns=load.FACT_COLUMNS), p)["premise_code"]).to_numpy(),
                "period": p}) for p in months]
    return pd.concat(seen).groupby("premise_code")["period"].nunique().rename("months_present")


def presence(cell_counts):
    """Months present per premise, from any item recorded there."""
    return cell_counts.groupby("premise_code", observed=True)["period"].nunique().rename("months_present")


def assign_panels(months_present, n_months):
    """Return months_present with balanced and near_balanced flags; every row is in the full sample."""
    out = months_present.to_frame()
    out["balanced"] = out["months_present"] == n_months
    out["near_balanced"] = out["months_present"] >= math.ceil(NEAR_BALANCED_SHARE * n_months)
    return out


def _selftest():
    # premise 2 reports item 10 in months a, b and only item 11 in month c: still present all 3 months
    c = pd.DataFrame({"premise_code": [1, 1, 1, 1, 2, 2, 2, 3],
                      "item_code": [10, 10, 10, 10, 10, 10, 11, 10],
                      "rows": 1, "period": ["a", "b", "c", "d", "a", "b", "c", "a"]})
    p = assign_panels(presence(c), 4)
    assert p["months_present"].to_dict() == {1: 4, 2: 3, 3: 1}
    assert p.index[p.balanced].tolist() == [1] and p.index[p.near_balanced].tolist() == [1, 2]
    assert math.ceil(NEAR_BALANCED_SHARE * 24) == 15
    print("panel.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
