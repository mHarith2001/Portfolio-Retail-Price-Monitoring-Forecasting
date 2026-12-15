"""PriceCatcher load rules. Every notebook loads data through this module.

Prerequisites:
    - Python 3.13 with pandas and pyarrow (see requirements.txt)
    - Monthly files in data/raw/ named pc_YYYY-MM.parquet (src/acquisition.py)

Rules implemented (each one closes a defect measured in the acquired files):
    cast_fact             prep 02 §1.2   three physical schema variants -> one typed schema
    repair_premise_lookup prep 02 §3.1   NaN drop -> integral assert -> int64 -> distinct assert
    strip_premise_type    prep 02 §3.2   'Pasar Basah' vs 'Pasar Basah '
    drop_orphan_items     prep 02 §1.4.2 drop item codes missing from the item lookup, log counts
    load_window           prep 05 §0.2   monthly chunk loop: aggregate each month, never concat raw

Self-check: python src/load.py
"""
import datetime
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
FACT_COLUMNS = ["date", "premise_code", "item_code", "price"]
TYPED = pa.schema([("date", pa.date32()), ("premise_code", pa.int64()),
                   ("item_code", pa.int64()), ("price", pa.float64())])
# prep 02 §1.2: physical types of (date, premise_code, item_code, price) by period
VARIANTS = {
    "2022": ("timestamp[us]", "int32", "int32", "double"),
    "2023-01": ("date32[day]", "int32", "int32", "double"),
    "2023-02+": ("date32[day]", "int64", "int64", "double"),
}
CATEGORY_COLUMNS = ["state", "unit", "item_group", "premise_type"]


def expected_variant(period):
    return "2022" if period < "2023-01" else "2023-01" if period == "2023-01" else "2023-02+"


def cast_fact(table, period):
    """Cast one month to the typed schema. Halts on an unknown schema or a date outside the month."""
    names = table.schema.names
    types = tuple(str(table.schema.field(c).type) for c in FACT_COLUMNS) if names == FACT_COLUMNS else None
    if types != VARIANTS[expected_variant(period)]:
        raise ValueError(f"{period}: schema {names} {types} is not the expected variant; load halted")
    # timestamp[us] has no timezone, so this is a naive truncation to the day, never a shift.
    # A non-midnight time makes the safe cast raise instead of silently dropping it.
    out = table.cast(TYPED)
    first = datetime.date.fromisoformat(period + "-01")
    after = (first.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
    span = pc.min_max(out["date"]).as_py()
    if out.num_rows and (span["min"] < first or span["max"] >= after):
        raise ValueError(f"{period}: dates {span['min']}..{span['max']} leave the month (D1.4); load halted")
    return out


def repair_premise_lookup(lp):
    """Return (lookup with int64 premise_code, null rows dropped)."""
    nulls = lp["premise_code"].isna()
    lp = lp[~nulls].copy()
    if not (lp["premise_code"] % 1 == 0).all():
        raise ValueError("premise lookup has non-integral premise_code; load halted")
    distinct = lp["premise_code"].nunique()
    lp["premise_code"] = lp["premise_code"].astype("int64")
    if lp["premise_code"].nunique() != distinct:
        raise ValueError("premise_code distinct count changed on cast; load halted")
    return lp, int(nulls.sum())


def strip_premise_type(lp):
    """Return (lookup with stripped premise_type, distinct before, distinct after)."""
    before = lp["premise_type"].nunique()
    lp = lp.assign(premise_type=lp["premise_type"].str.strip())
    return lp, before, lp["premise_type"].nunique()


def drop_orphan_items(df, item_lookup):
    """Return (rows whose item_code is in the item lookup, log dict)."""
    orphan = ~df["item_code"].isin(item_lookup["item_code"])
    dropped = int(orphan.sum())
    kept = df[~orphan]
    if len(kept) != len(df) - dropped:
        raise ValueError("orphan drop does not reconcile; load halted")
    return kept, {
        "rows_in": len(df),
        "rows_dropped": dropped,
        "orphan_codes": int(df.loc[orphan, "item_code"].nunique()),
        "dropped_pct": round(100 * dropped / len(df), 3) if len(df) else 0.0,
    }


def load_window(months, columns, aggregate, item_lookup, premise_lookup, raw_dir=RAW_DIR):
    """Chunk loop (prep 05 §0.2). Returns (appended aggregates, per-month load log).

    columns   lookup columns to join, e.g. ["state", "unit", "item_group"]
    aggregate callable(month_frame, period) -> small DataFrame at the analysis grain
    The lookups must already be repaired (repair_premise_lookup, strip_premise_type).
    """
    item_cols = [c for c in columns if c in item_lookup.columns]
    prem_cols = [c for c in columns if c in premise_lookup.columns and c not in item_cols]
    if len(item_cols) + len(prem_cols) != len(columns):
        raise ValueError(f"columns not in either lookup: {columns}")
    parts, log = [], []
    for period in months:
        table = pq.read_table(raw_dir / f"pc_{period}.parquet", columns=FACT_COLUMNS)
        df, entry = drop_orphan_items(cast_fact(table, period).to_pandas(), item_lookup)
        entry["premise_unmatched"] = int((~df["premise_code"].isin(premise_lookup["premise_code"])).sum())
        df = (df.merge(item_lookup[["item_code", *item_cols]], on="item_code", how="left", validate="many_to_one")
                .merge(premise_lookup[["premise_code", *prem_cols]], on="premise_code", how="left",
                       validate="many_to_one"))
        for c in CATEGORY_COLUMNS:
            if c in df:
                df[c] = df[c].astype("category")
        entry.update(period=period, frame_mb=round(df.memory_usage(deep=True).sum() / 1e6, 1))
        parts.append(aggregate(df, period))
        log.append(entry)
        del df, table
    return pd.concat(parts, ignore_index=True), pd.DataFrame(log)


def _selftest():
    import tempfile

    def month(period, date_type, code_type, dates):
        return pa.table({
            "date": pa.array(dates, date_type), "premise_code": pa.array([1, 2], code_type),
            "item_code": pa.array([10, 99], code_type), "price": pa.array([1.5, 2.0], pa.float64())})

    ts = [datetime.datetime(2022, 3, 1), datetime.datetime(2022, 3, 31)]
    out = cast_fact(month("2022-03", pa.timestamp("us"), pa.int32(), ts), "2022-03")
    assert out.schema == TYPED and out["date"].to_pylist() == [datetime.date(2022, 3, 1), datetime.date(2022, 3, 31)]
    for bad in (lambda: cast_fact(month("2024-01", pa.timestamp("us"), pa.int64(), ts), "2024-01"),  # wrong variant
                lambda: cast_fact(month("2022-02", pa.timestamp("us"), pa.int32(), ts), "2022-02")):  # D1.4
        try:
            bad()
            raise AssertionError("expected a halt")
        except ValueError:
            pass

    lp = pd.DataFrame({"premise_code": [1.0, 2.0, None], "premise_type": ["Pasar Basah", "Pasar Basah ", None],
                       "state": ["A", "B", None]})
    lp, nulls = repair_premise_lookup(lp)
    assert nulls == 1 and lp["premise_code"].dtype == "int64" and list(lp["premise_code"]) == [1, 2]
    lp, before, after = strip_premise_type(lp)
    assert (before, after) == (2, 1)
    il = pd.DataFrame({"item_code": [10], "unit": ["kg"]})
    kept, entry = drop_orphan_items(out.to_pandas(), il)
    assert len(kept) == 1 and entry["rows_dropped"] == 1 and entry["orphan_codes"] == 1

    with tempfile.TemporaryDirectory() as d:
        pq.write_table(month("2024-05", pa.date32(), pa.int64(),
                             [datetime.date(2024, 5, 2), datetime.date(2024, 5, 3)]), Path(d) / "pc_2024-05.parquet")
        agg, log = load_window(["2024-05"], ["unit", "state"], lambda df, p: df.groupby(["state", "unit"],
                               observed=True)["price"].median().reset_index(), il, lp, raw_dir=Path(d))
    assert agg.to_dict("records") == [{"state": "A", "unit": "kg", "price": 1.5}]
    assert log.loc[0, "rows_dropped"] == 1 and log.loc[0, "premise_unmatched"] == 0
    print("load.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
