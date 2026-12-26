"""Download the monthly PriceCatcher files listed in a provenance CSV, and verify them and the two lookups.

Prerequisites:
    - Python 3.13 with pandas and pyarrow (see requirements.txt)
    - A provenance CSV with the nine fields:
      source_id, filename, url, period, retrieval_date, bytes, row_count, licence, file_hash
    - The two lookup files in data/lookups/, kept in the repository
    - Network access to storage.data.gov.my

Usage:
    python src/acquisition.py <provenance.csv> <raw_dir> <result.csv>

Rules:
    - Monthly files (source_id C-DS-01) must match the recorded SHA-256 exactly. Any mismatch
      makes the run exit non-zero: the build stops and the mismatch is reported.
    - Lookups (source_id C-DS-02, C-DS-03) are never downloaded: the publisher has replaced the
      versions used here, so the repository keeps them. They must match their recorded SHA-256 too.
    - The physical schema of every monthly file must be one of the three in
      SCHEMA_VARIANTS below, or the run exits non-zero.
"""
import csv
import datetime
import hashlib
import sys
import urllib.request
from pathlib import Path

import pyarrow.parquet as pq

from load import LOOKUP_DIR

FIELDS = ["source_id", "filename", "url", "period", "retrieval_date",
          "bytes", "row_count", "licence", "file_hash"]

# the publisher changed its column types twice: types of (date, premise_code, item_code, price)
SCHEMA_VARIANTS = {
    ("timestamp[us]", "int32", "int32", "double"): "2022",
    ("date32[day]", "int32", "int32", "double"): "2023-01",
    ("date32[day]", "int64", "int64", "double"): "2023-02+",
}
FACT_COLUMNS = ["date", "premise_code", "item_code", "price"]


def preflight(provenance, raw_dir):
    if not provenance.is_file():
        sys.exit(f"preflight: provenance file not found: {provenance}")
    with provenance.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows or list(rows[0].keys()) != FIELDS:
        sys.exit("preflight: provenance header is not the nine-field set")
    if any(not v.strip() for r in rows for v in r.values()):
        sys.exit("preflight: provenance has blank cells")
    raw_dir.mkdir(parents=True, exist_ok=True)
    return rows


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest):
    if dest.exists():
        return  # re-runs reuse a file already on disk; its hash is still checked
    part = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
    with urllib.request.urlopen(req, timeout=120) as r, part.open("wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    part.replace(dest)


def schema_variant(path):
    s = pq.read_schema(path)
    if s.names != FACT_COLUMNS:
        return None
    return SCHEMA_VARIANTS.get(tuple(str(s.field(c).type) for c in FACT_COLUMNS))


def main(provenance, raw_dir, result_path):
    rows = preflight(provenance, raw_dir)
    today = datetime.date.today().isoformat()
    results, failures = [], []
    for r in rows:
        is_month = r["source_id"] == "C-DS-01"
        path = (raw_dir if is_month else LOOKUP_DIR) / r["filename"]
        if is_month:
            download(r["url"], path)
        meta = pq.read_metadata(path)
        got = {"bytes": path.stat().st_size, "row_count": meta.num_rows, "file_hash": sha256(path)}
        variant = schema_variant(path) if is_month else ""
        hash_ok = got["file_hash"] == r["file_hash"]
        if not hash_ok:
            failures.append(f"HASH MISMATCH {r['filename']}")
        if is_month and variant is None:
            failures.append(f"UNKNOWN SCHEMA {r['filename']}")
        results.append({
            **{k: r[k] for k in ("source_id", "filename", "url", "period", "licence")},
            "retrieval_date": today, **got,
            "recorded_bytes": r["bytes"], "recorded_row_count": r["row_count"],
            "recorded_hash": r["file_hash"], "hash_match": hash_ok,
            "columns": "|".join(meta.schema.names), "schema_variant": variant,
        })
        print(f"{r['filename']:28} {'MATCH' if hash_ok else 'DIFF '} {variant or ''}", flush=True)
    with result_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    months = [x for x in results if x["source_id"] == "C-DS-01"]
    print(f"files {len(results)}; monthly {len(months)}; monthly hash matches "
          f"{sum(x['hash_match'] for x in months)}")
    if failures:
        print("BUILD STOPS:\n" + "\n".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
