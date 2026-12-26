"""PriceCatcher load rules. Every notebook loads data through this module.

Prerequisites:
    - Python 3.13 with pandas and pyarrow (see requirements.txt)
    - Monthly files in data/raw/ named pc_YYYY-MM.parquet (src/acquisition.py)
    - The two lookup files in data/lookups/, kept in the repository exactly as used

Rules implemented (each one closes a defect measured in the acquired files; the rows they
remove are counted in docs/load_log.md):
    load_lookups          read both lookups and repair the premise lookup
    read_month            read one monthly file, always through cast_fact
    cast_fact             three physical schema variants -> one typed schema
    repair_premise_lookup NaN drop -> integral assert -> int64 -> distinct assert
    strip_premise_type    one type stored twice: 'Pasar Basah' vs 'Pasar Basah '
    drop_orphan_items     drop item codes missing from the item lookup, log counts
    drop_orphan_premises  same rule for premise codes missing from the premise lookup
                          (decided 2026-12-16: one premise code is absent from the 2026-12-15 lookup)
    drop_placeholder_premises  drop premise codes of 0 or below (the lookup's -1 "Unknown Premise"
                          has no state), counted apart from unmatched premises (decided 2026-12-17)
    load_window           monthly chunk loop: aggregate each month, never concat raw
    mask_source_gaps      2024-08 prices set missing for MINUMAN and PRODUK KEBERSIHAN, which
                          were barely surveyed that month (docs/limitations.md)
                          (decided 2026-12-17); call it inside the aggregate, before any price measure

Self-check: python src/load.py
"""
import datetime
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
RAW_DIR = DATA_DIR / "raw"
LOOKUP_DIR = DATA_DIR / "lookups"
FACT_COLUMNS = ["date", "premise_code", "item_code", "price"]
TYPED = pa.schema([("date", pa.date32()), ("premise_code", pa.int64()),
                   ("item_code", pa.int64()), ("price", pa.float64())])
# the publisher changed its column types twice: physical types of (date, premise_code, item_code, price) by period
VARIANTS = {
    "2022": ("timestamp[us]", "int32", "int32", "double"),
    "2023-01": ("date32[day]", "int32", "int32", "double"),
    "2023-02+": ("date32[day]", "int64", "int64", "double"),
}
CATEGORY_COLUMNS = ["state", "unit", "item_group", "premise_type"]
# source gaps: (period, item_group) whose prices are set missing before any price measure
SOURCE_GAPS = {("2024-08", "MINUMAN"), ("2024-08", "PRODUK KEBERSIHAN")}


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
        raise ValueError(f"{period}: dates {span['min']}..{span['max']} leave the month; load halted")
    return out


def read_month(period, raw_dir=RAW_DIR):
    """Read one monthly file as a typed table."""
    return cast_fact(pq.read_table(raw_dir / f"pc_{period}.parquet", columns=FACT_COLUMNS), period)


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


def load_lookups(lookup_dir=LOOKUP_DIR):
    """Return (item lookup, repaired premise lookup, dict of what the repair changed)."""
    lp, null_rows = repair_premise_lookup(pd.read_parquet(lookup_dir / "lookup_premise.parquet"))
    lp, before, after = strip_premise_type(lp)
    return (pd.read_parquet(lookup_dir / "lookup_item.parquet"), lp,
            {"null_rows": null_rows, "types_before": before, "types_after": after})


def _drop(df, drop, key):
    dropped = int(drop.sum())
    kept = df[~drop]
    if len(kept) != len(df) - dropped:
        raise ValueError(f"{key} drop does not reconcile; load halted")
    return kept, {
        "rows_in": len(df),
        "rows_dropped": dropped,
        "codes_dropped": int(df.loc[drop, key].nunique()),
        "dropped_pct": round(100 * dropped / len(df), 3) if len(df) else 0.0,
    }


def drop_orphan_items(df, item_lookup):
    """Return (rows whose item_code is in the item lookup, log dict)."""
    return _drop(df, ~df["item_code"].isin(item_lookup["item_code"]), "item_code")


def drop_placeholder_premises(df):
    """Return (rows whose premise_code is above 0, log dict)."""
    return _drop(df, df["premise_code"] <= 0, "premise_code")


def drop_orphan_premises(df, premise_lookup):
    """Return (rows whose premise_code is in the repaired premise lookup, log dict)."""
    return _drop(df, ~df["premise_code"].isin(premise_lookup["premise_code"]), "premise_code")


def load_window(months, columns, aggregate, item_lookup, premise_lookup, raw_dir=RAW_DIR):
    """Chunk loop, one month in memory at a time. Returns (appended aggregates, per-month load log).

    columns   lookup columns to join, e.g. ["state", "unit", "item_group"]
    aggregate callable(month_frame, period) -> small DataFrame at the analysis grain
    The lookups come from load_lookups.
    """
    item_cols = [c for c in columns if c in item_lookup.columns]
    prem_cols = [c for c in columns if c in premise_lookup.columns and c not in item_cols]
    if len(item_cols) + len(prem_cols) != len(columns):
        raise ValueError(f"columns not in either lookup: {columns}")
    parts, log = [], []
    for period in months:
        df, items = drop_orphan_items(read_month(period, raw_dir).to_pandas(), item_lookup)
        df, placeholders = drop_placeholder_premises(df)
        df, premises = drop_orphan_premises(df, premise_lookup)
        entry = {"period": period, "rows_in": items["rows_in"],
                 "item_rows_dropped": items["rows_dropped"], "item_orphan_codes": items["codes_dropped"],
                 "placeholder_premise_rows_dropped": placeholders["rows_dropped"],
                 "premise_rows_dropped": premises["rows_dropped"], "premise_orphan_codes": premises["codes_dropped"],
                 "rows_kept": len(df)}
        if entry["rows_kept"] != (entry["rows_in"] - entry["item_rows_dropped"]
                                  - entry["placeholder_premise_rows_dropped"] - entry["premise_rows_dropped"]):
            raise ValueError(f"{period}: load does not reconcile; load halted")
        df = (df.merge(item_lookup[["item_code", *item_cols]], on="item_code", how="left", validate="many_to_one")
                .merge(premise_lookup[["premise_code", *prem_cols]], on="premise_code", how="left",
                       validate="many_to_one"))
        for c in CATEGORY_COLUMNS:
            if c in df:
                df[c] = df[c].astype("category")
        entry["frame_mb"] = round(df.memory_usage(deep=True).sum() / 1e6, 1)
        parts.append(aggregate(df, period))
        log.append(entry)
        del df
    return pd.concat(parts, ignore_index=True), pd.DataFrame(log)


def mask_source_gaps(df, period):
    """Return (df with price set missing for gap groups in this period, rows masked per group).

    Rows stay in the frame, so premise presence is unchanged; only prices go missing.
    """
    groups = sorted(g for p, g in SOURCE_GAPS if p == period)
    if not groups:
        return df, {}
    hit = df["item_group"].isin(groups)
    df = df.copy()
    df.loc[hit, "price"] = float("nan")
    return df, {g: int((df["item_group"] == g).sum()) for g in groups}


def _selftest():
    import tempfile

    def month(period, date_type, code_type, dates):
        return pa.table({
            "date": pa.array(dates, date_type), "premise_code": pa.array([1, 2, 3, -1], code_type),
            "item_code": pa.array([10, 99, 10, 10], code_type), "price": pa.array([1.5, 2.0, 9.0, 4.0], pa.float64())})

    ts = [datetime.datetime(2022, 3, d) for d in (1, 15, 20, 31)]
    out = cast_fact(month("2022-03", pa.timestamp("us"), pa.int32(), ts), "2022-03")
    assert out.schema == TYPED and out["date"].to_pylist() == [datetime.date(2022, 3, d) for d in (1, 15, 20, 31)]
    for bad in (lambda: cast_fact(month("2024-01", pa.timestamp("us"), pa.int64(), ts), "2024-01"),  # wrong variant
                lambda: cast_fact(month("2022-02", pa.timestamp("us"), pa.int32(), ts), "2022-02")):  # dates outside the month
        try:
            bad()
            raise AssertionError("expected a halt")
        except ValueError:
            pass

    # -1 mirrors the real lookup's "Unknown Premise" placeholder row (no state)
    lp = pd.DataFrame({"premise_code": [1.0, 2.0, None, -1.0], "premise_type": ["Pasar Basah", "Pasar Basah ", None, None],
                       "state": ["A", "B", None, None]})
    lp, nulls = repair_premise_lookup(lp)
    assert nulls == 1 and lp["premise_code"].dtype == "int64" and list(lp["premise_code"]) == [1, 2, -1]
    lp, before, after = strip_premise_type(lp)
    assert (before, after) == (2, 1)
    il = pd.DataFrame({"item_code": [10], "unit": ["kg"]})
    kept, entry = drop_orphan_items(out.to_pandas(), il)
    assert len(kept) == 3 and entry["rows_dropped"] == 1 and entry["codes_dropped"] == 1
    kept, entry = drop_placeholder_premises(kept)  # -1 is in the lookup, so only this rule removes it
    assert list(kept["premise_code"]) == [1, 3] and entry["rows_dropped"] == 1 and entry["codes_dropped"] == 1
    kept, entry = drop_orphan_premises(kept, lp)  # premise 3 is not in the lookup
    assert list(kept["premise_code"]) == [1] and entry["rows_dropped"] == 1 and entry["codes_dropped"] == 1

    with tempfile.TemporaryDirectory() as d:
        il.to_parquet(Path(d) / "lookup_item.parquet")
        pd.DataFrame({"premise_code": [1.0, None], "premise_type": ["Pasar Basah ", None]}).to_parquet(Path(d) / "lookup_premise.parquet")
        items2, premises2, repaired = load_lookups(Path(d))
        assert items2.equals(il) and premises2["premise_type"].tolist() == ["Pasar Basah"] and repaired["null_rows"] == 1
        pq.write_table(month("2024-05", pa.date32(), pa.int64(),
                             [datetime.date(2024, 5, d) for d in (2, 3, 4, 5)]), Path(d) / "pc_2024-05.parquet")
        agg, log = load_window(["2024-05"], ["unit", "state"], lambda df, p: df.groupby(["state", "unit"],
                               observed=True)["price"].median().reset_index(), il, lp, raw_dir=Path(d))
    assert agg.to_dict("records") == [{"state": "A", "unit": "kg", "price": 1.5}]
    assert log.loc[0, ["rows_in", "item_rows_dropped", "placeholder_premise_rows_dropped", "premise_rows_dropped",
                       "rows_kept"]].tolist() == [4, 1, 1, 1, 1]

    g = pd.DataFrame({"item_group": ["MINUMAN", "MINUMAN", "BARANGAN SEGAR"], "price": [1.0, 2.0, 3.0]})
    masked, n = mask_source_gaps(g, "2024-08")
    assert n == {"MINUMAN": 2, "PRODUK KEBERSIHAN": 0} and masked["price"].isna().tolist() == [True, True, False] and len(masked) == 3
    assert mask_source_gaps(g, "2024-07")[1] == {} and g["price"].notna().all()  # other months and the input untouched
    print("load.py self-check: all assertions passed")


if __name__ == "__main__":
    _selftest()
