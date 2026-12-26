# Data dictionary

This page describes every column in two sets of files:

1. **The published files the analysis reads.** These are the PriceCatcher files from the
   Malaysian government's open data portal. The monthly price files are downloaded into
   `data/raw/` and never committed. The two lookup files are kept in `data/lookups/`, because
   the publisher has replaced the versions used here.
2. **The files this repository makes.** These are the results in `data/outputs/` and the CSV
   files in `docs/`.

## Words used on this page

| Word | Meaning |
|---|---|
| Item | One product as PriceCatcher defines it, such as one brand in one pack size. Each item has an `item_code`. |
| Premise | One shop or market stall that PriceCatcher surveys. Each premise has a `premise_code`. |
| Period | A month, written `YYYY-MM`. |
| Window | 2023-07 to 2025-06, the 24 months every price question uses. |
| Basket | The 24 items the analysis studies, listed in `docs/basket.csv`. |
| Balanced panel | The premises seen in every month of the window. All price results use only these premises ([`panel_report.md`](panel_report.md)). |
| Flagged record | A price record far outside its item's usual range: below the first quartile minus 3 IQR, or above the third quartile plus 3 IQR. It is kept in the data and counted, and each analysis says whether it uses it. |
| IQR | Interquartile range: the gap between the 25th and the 75th percentile, the range covered by the middle half of the prices. |
| CV | Coefficient of variation: the standard deviation divided by the mean. It compares spread across items with very different prices. |
| August 2024 gap | In 2024-08 the source has very few records for two item groups, drinks and cleaning products. Their prices for that month are set to missing ([`limitations.md`](limitations.md)). |
| Premise-month price | One price per premise, item and month: the median of that premise's records for the item in that month. |
| RM | Malaysian ringgit. Every price and every price gap is in RM. |
| True / False | A yes/no column. True means yes. |

## 1. Published files

Source: PriceCatcher, published by KPDN and DOSM under the CC BY 4.0 licence. Notebook
`01_acquisition.ipynb` downloads the monthly files and checks all 58 files, and
`docs/provenance.csv` records the address, size and hash of each one.

### Monthly price files, `pc_YYYY-MM.parquet`

One file per month from 2022-01 to 2026-08. One row is one price seen at one premise on one
day.

| Column | Meaning |
|---|---|
| `date` | The day the price was recorded. The 2022 files store it as a timestamp; the loader turns every file's value into a plain date. |
| `premise_code` | The premise. Joins to the premise lookup. |
| `item_code` | The item. Joins to the item lookup. |
| `price` | The price in RM. |

The files up to 2023-01 store the two codes as smaller whole-number types than later files.
The loader converts all of them to the same type and stops if a file has any other layout
(`src/load.py`).

### Item lookup, `data/lookups/lookup_item.parquet`

One row per item, plus a placeholder row with code -1. An exact copy of the file as downloaded on
2026-12-15. A sample is in `docs/samples/`.

| Column | Meaning | Used |
|---|---|---|
| `item_code` | The item's code. | Yes, to join |
| `item` | The item's name, in Malay. The committed files call it `item_name`. | Yes, for labels |
| `unit` | The unit the price refers to, for example 1kg or 400g. Prices compare only within one unit. | Yes |
| `item_group` | The broad group, for example drinks or fresh goods (8 groups). | Yes |
| `item_category` | The finer category inside a group. | Yes, for the basket choice |

### Premise lookup, `data/lookups/lookup_premise.parquet`

One row per premise, plus a placeholder row with code -1 ("Unknown Premise"). An exact copy of
the file as downloaded on 2026-12-15. A sample is in `docs/samples/`.

| Column | Meaning | Used |
|---|---|---|
| `premise_code` | The premise's code. | Yes, to join |
| `premise` | The premise's name. | No. No result names a premise. |
| `address` | The premise's address. | No |
| `premise_type` | The kind of premise, for example a hypermarket or a wet market. One value has a trailing space, which the loader removes. | No |
| `state` | One of Malaysia's 16 states and federal territories. | Yes |
| `district` | The district inside the state. | No |

## 2. Files this repository makes

The notebook that writes each file is named in its heading. Notebooks `02` to `08` and `10` read the
published files only through the load rules in `src/load.py`: rows whose item or premise is
missing from a lookup are dropped, and so are placeholder premise codes of 0 or below. Each
drop is counted in [`load_log.md`](load_log.md).

### `docs/provenance.csv` (notebook 01)

One row per published file.

| Column | Meaning |
|---|---|
| `source_id` | A short name for the source: `C-DS-01` for the monthly price files, `C-DS-02` for the item lookup and `C-DS-03` for the premise lookup. |
| `filename` | The file's name. |
| `url` | The address it was downloaded from. For the two lookups, that address now gives a newer version. |
| `period` | The month the file covers, or `static` for a lookup. |
| `retrieval_date` | The day it was downloaded. |
| `bytes` | The file's size. |
| `row_count` | The number of rows in the file. |
| `licence` | The licence the publisher gives. |
| `file_hash` | The file's SHA-256 hash, a fingerprint that changes if a single byte changes. A rerun checks every file against it and stops if one differs. |

### `docs/provenance-amendment_2026-12-15.csv` (notebook 01)

The two lookup files changed at the publisher after they were first recorded. This file
records the versions the analysis uses, which are the ones in `data/lookups/`. Its columns are those of `provenance.csv`, plus:

| Column | Meaning |
|---|---|
| `superseded_hash` | The hash of the earlier version. |
| `superseded_retrieval_date` | The day the earlier version was downloaded. |
| `amendment_reason` | Why the record changed. |

### `docs/samples/lookup_item_sample.csv` and `lookup_premise_sample.csv` (notebook 01)

The 8 rows with the lowest codes in each lookup, so the columns can be seen without running
anything. The columns are those of the two lookups above.

### `history_probe.csv` (notebook 01)

A check of which months the publisher has a price file for. One row per month asked for.

| Column | Meaning |
|---|---|
| `probe_date` | The day of the check. |
| `period` | The month asked for. |
| `http_status` | The server's answer: 200 means the file exists, 404 means it does not. |
| `bytes` | The file's size, or 0 when there is no file. |

### `profile_by_month.csv` (notebook 02)

Data-quality counts for every monthly file, 2022-01 to 2026-08. Unless a column says
otherwise, counts are taken from the file as published, before the load rules. The number at
the end of some column names is the check's number in notebook 02.

| Column | Meaning |
|---|---|
| `period` | The month. |
| `rows` | Records in the file. |
| `dup_keys_D1_1` | Records that repeat an earlier record's premise, item and date. |
| `nonpositive_price_D1_2` | Records with a price of 0 or below. |
| `price_max_D1_3` | The highest price in the file, RM. |
| `price_p999_D1_3` | The 99.9th percentile price, RM: 0.1% of records are above it. |
| `orphan_item_rows_D1_5` | Records whose item code is missing from the item lookup. |
| `orphan_item_codes_D1_5` | How many different item codes those records have. |
| `orphan_item_pct_D1_5` | Those records as a percent of all records. |
| `orphan_premise_rows_D1_5` | Records whose premise code is missing from the premise lookup. |
| `placeholder_premise_rows` | Records with a premise code of 0 or below. |
| `placeholder_premise_rows_dropped` | Of those, the records the load rule dropped. Some may already have gone with the item rule. |
| `premise_rows_dropped_after_item_drop` | Records dropped because the premise is missing from the lookup, counted after the item rule. |
| `rows_kept` | Records left after all load rules. |
| `premises` | Different premise codes in the file. |
| `items` | Different item codes in the file. |
| `premises_entered` | Premise codes in this month's file but not in last month's. Blank for the first month. |
| `premises_exited` | Premise codes in last month's file but not in this month's. Blank for the first month. |

### `item_coverage_window.csv` (notebook 02)

One row per item recorded in the window and found in the item lookup. The basket is chosen
from this table ([`basket_selection.md`](basket_selection.md)).

| Column | Meaning |
|---|---|
| `item_code` | The item. |
| `months_present` | Months of the window in which the item has a price. |
| `premise_count_median` | The median, over those months, of the number of premises pricing it. |
| `premise_count_min` | The smallest monthly number of premises pricing it. |
| `state_count_median_month` | The median, over those months, of the number of states it was priced in. |
| `state_count_min_month` | The smallest monthly number of states it was priced in. |
| `state_count_window` | States it was priced in at any time in the window. |
| `item`, `unit`, `item_group`, `item_category` | From the item lookup. |
| `s3_all_months` | True when the item has a price in all 24 months (test S3 in the basket method). |
| `s4_one_unit` | True when the item has exactly one unit of measure (test S4). |

### `group_premises_by_month.csv` (notebook 02)

One row per item group and month, 2022-01 to 2026-08, after the load rules.

| Column | Meaning |
|---|---|
| `period` | The month. |
| `item_group` | The item group. |
| `premises` | Premises that priced any item of the group that month. |
| `rows` | Price records of the group that month. |

### `source_gaps.csv` (notebook 03)

Months in the window where an item group has fewer than half its usual premises. These are
the rows behind the August 2024 gap.

| Column | Meaning |
|---|---|
| `period`, `item_group`, `premises`, `rows` | As in `group_premises_by_month.csv`. |
| `group_median_premises` | The group's median monthly premise count over the window. A month is listed when `premises` is below half of it. |

### `docs/basket.csv` (notebook 03)

The 24 basket items, frozen on the date in `selected_on`.

| Column | Meaning |
|---|---|
| `item_code` | The item. |
| `item_name` | The item's name, in Malay. |
| `item_group`, `item_category`, `unit` | From the item lookup. |
| `premise_count_median` | As in `item_coverage_window.csv`. |
| `state_count` | States the item was priced in at any time in the window. |
| `state_count_median_month` | As in `item_coverage_window.csv`. |
| `months_present` | Months of the window with a price. |
| `selection_rank` | The item's place in its group's selection order (1 = taken first). |
| `selected_on` | The date the basket was frozen. |

### `docs/basket_qualifying_unselected.csv` (notebook 03)

Every item that passed all four basket tests but was not picked. Its columns are those of
`basket.csv`, with `selected_on` left blank, plus:

| Column | Meaning |
|---|---|
| `same_product_as` | For an item skipped because it is another pack size of an item already picked, that item's code. Blank otherwise. |

### `panel_premises.csv` (notebook 04)

One row per premise seen in the window after the load rules.

| Column | Meaning |
|---|---|
| `premise_code` | The premise. |
| `months_present` | Months of the window in which it reported any item. |
| `balanced` | True when it reported in all 24 months: the premise is in the balanced panel. |
| `near_balanced` | True when it reported in at least 15 of the 24 months. Used only to check results. |
| `state` | The premise's state. |

### `panel_state_coverage.csv` (notebook 04)

One row per state.

| Column | Meaning |
|---|---|
| `state` | The state. |
| `full` | Premises seen in any month of the window. |
| `balanced` | Premises in the balanced panel. |
| `near_balanced` | Premises seen in at least 15 months. |
| `retained_pct` | `balanced` as a percent of `full`. |

### `panel_churn_by_month.csv` (notebook 04)

One row per month of the window.

| Column | Meaning |
|---|---|
| `period` | The month. |
| `premises` | Premises that reported any item that month. |
| `joined` | Premises present this month but not last month. Blank for the first month. |
| `left` | Premises present last month but not this month. Blank for the first month. |

### `outlier_flags_by_item.csv` (notebook 05)

Flagged records for each basket item, over all premises in the window.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `unit` | The item. |
| `records` | Records of the item with a price. |
| `flagged` | Of those, the flagged records. |
| `low` | The lower bound, RM: the first quartile minus 3 IQR. It can be below zero, and then no low price is flagged. |
| `high` | The upper bound, RM: the third quartile plus 3 IQR. |
| `flagged_pct` | `flagged` as a percent of `records`. |

### `q1_spread_item_state_month.csv` (notebook 05)

Question 1, how far prices differ between shops. One row per item, state and month: a "cell".
Prices are premise-month prices from the balanced panel, with flagged records left out.

| Column | Meaning |
|---|---|
| `item_code`, `item_group` | The item. |
| `state` | The state. |
| `period` | The month. |
| `premises` | Premises with a price in the cell. |
| `median` | The median price in the cell, RM. |
| `iqr` | The IQR of the prices in the cell, RM. |
| `p90_p10` | The 90th percentile minus the 10th percentile, RM. |
| `cv` | The CV of the prices in the cell. |
| `status` | `computed`: every value is filled. `suppressed_thin`: fewer than 8 premises, so the median is kept and the spread columns are blank. `masked_source_gap`: a month of the August 2024 gap, all values blank. `no_data`: no premise priced the item there that month. |
| `iqr_rel` | `iqr` divided by `median`: the spread as a share of the price, so cheap and costly items compare. |

### `q1_spread_by_item.csv` (notebook 05)

One row per basket item. Each value is the median over the item's `computed` cells.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `cells` | The item's `computed` cells. |
| `median_price` | The median of the cell medians, RM. |
| `iqr`, `iqr_rel`, `p90_p10`, `cv` | The median of the cell values, as in the cell table. |
| `rank_iqr_rel` | The item's rank by `iqr_rel`, 1 = the widest spread. |
| `rank_cv` | The item's rank by `cv`, 1 = the widest spread. |
| `rank_gap` | How many places the two ranks differ. |

### `q1_spread_by_state.csv` (notebook 05)

One row per state, over all basket items.

| Column | Meaning |
|---|---|
| `state` | The state. |
| `cells` | `computed` cells in the state. |
| `iqr_rel`, `cv` | The median over those cells. |
| `balanced_premises` | Premises of the state in the balanced panel. |

### `q1_outlier_sensitivity.csv` (notebook 05)

Whether leaving out flagged records changes the spread. One row per basket item.

| Column | Meaning |
|---|---|
| `item_code`, `item_name` | The item. |
| `iqr_rel`, `cv` | As in `q1_spread_by_item.csv`, without flagged records. |
| `iqr_rel_with_flagged`, `cv_with_flagged` | The same, with flagged records kept. |
| `cv_change_pct`, `iqr_rel_change_pct` | How much keeping them changes the value, in percent. |

### `q2_state_medians.csv` (notebook 06)

Question 2, whether states differ. The analysis gives each premise one value per item: the
median of its premise-month prices over the window, from the balanced panel, with flagged
records kept. One row per item and state.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `unit` | The item. |
| `state` | The state. |
| `premises` | Premises in the state with a value for the item. |
| `median` | The median of their values, RM. |
| `iqr` | The IQR of their values, RM. |

### `q2_kruskal_by_item.csv` (notebook 06)

One Kruskal-Wallis test per basket item: do the 16 states' prices come from the same
distribution? The method is in [`statistical_method.md`](statistical_method.md).

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `states` | States with at least one premise value. |
| `premises` | Premise values in the test. |
| `smallest_group` | Premise values in the smallest state. |
| `h` | The test statistic, corrected for tied prices. |
| `p` | The p-value before correction. |
| `epsilon_sq` | Epsilon-squared, `h` divided by (`premises` − 1): the share of the variation in price ranks that lies between states, from 0 (none) to 1 (all). |
| `p_adj` | The p-value after the Benjamini-Hochberg correction over all 24 tests and all state pairs together. |
| `epsilon_sq_no_flagged` | Epsilon-squared with flagged records left out. |
| `epsilon_sq_12_months` | Epsilon-squared using only premise values built from at least 12 months. |
| `change_no_flagged`, `change_12_months` | Each check's value minus `epsilon_sq`. |

### `q2_dunn_pairs.csv` (notebook 06)

Dunn's test for every pair of states, for every basket item: which states differ.

| Column | Meaning |
|---|---|
| `item_code`, `item_name` | The item. |
| `state_a`, `state_b` | The two states. |
| `n_a`, `n_b` | Premise values in each state. |
| `median_a`, `median_b` | Each state's median, RM, as in `q2_state_medians.csv`. |
| `gap_pct` | The gap between the two medians, as a percent of the item's median over all premises. |
| `z` | The test statistic. |
| `p` | The two-sided p-value before correction. |
| `p_adj` | The p-value after the same correction as `q2_kruskal_by_item.csv`. |
| `significant` | True when `p_adj` is below 0.05. |
| `trivial` | True when the pair is significant but the gap is under 2%: real, but too small to matter to a shopper. |
| `thin_state_pair` | True when one of the states is W.P. Putrajaya or W.P. Labuan, which have few premises. |
| `epsilon_sq` | The item's epsilon-squared, repeated on each of its rows. |

### `q3_stability_item_state.csv` (notebook 07)

Question 3, how stable each premise's price is over time. For each premise and item, the
analysis takes every run of 6 consecutive months and computes the CV of the premise's price
in that run. A run may miss one month. The premise's score is the median over its runs: 0
means the price did not change in a typical run. Prices are premise-month prices from the
balanced panel, with flagged records left out. One row per item and state.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `state` | The state. |
| `premises` | Premises with a score. |
| `score_cv` | The median of their scores. Higher means less stable. |
| `p90_cv` | The 90th percentile of their scores: how unstable the least stable premises are. |
| `share_no_change` | The share of premises whose score is 0. |
| `score_iqr_share` | The same score built with the IQR divided by the median instead of the CV. |
| `flagged_share` | The share of runs that miss one month. This is not about flagged records. |
| `status` | `ranked`, or `thin` when fewer than 8 premises have a score. |
| `rank` | The rank by `score_cv` among ranked rows, 1 = the least stable. Tied scores share the best rank. Blank for thin rows. |
| `rank_flagged` | The rank again with the runs that miss a month left out. |
| `rank_3_month`, `rank_12_month` | The rank again with runs of 3 or 12 months. |
| `rank_iqr` | The rank again by `score_iqr_share`. |

### `q3_stability_by_item.csv` (notebook 07)

The same score for each basket item over all states.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `premises`, `score_cv`, `p90_cv`, `share_no_change` | As in the item and state table. |
| `rank` | The item's rank by `score_cv`, 1 = the least stable. |

### `near_balanced_findings.csv` (notebook 10)

Whether the main findings of questions 1 to 3 also hold on the near-balanced panel. One row per
finding ([`panel_report.md`](panel_report.md)).

| Column | Meaning |
|---|---|
| `check` | The finding's number. `A`: a headline finding, which must be true as worded. `B`: a headline number, which must stay within a set margin. `C`: a whole ranking, which must agree between the panels. |
| `finding` | The finding. |
| `balanced` | What the balanced panel gives. Blank for `C`, which compares the two panels. |
| `near_balanced` | What the near-balanced panel gives. For `C`, the Spearman correlation between the two panels' rankings. |
| `holds` | True when the finding passes its rule on the near-balanced panel. |

### `near_balanced_by_item.csv` (notebook 10)

Each basket item's main figures on both panels. Columns ending in `_near` are from the
near-balanced panel; the others are from the balanced panel.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `premises`, `premises_near` | Premises with a value for the item in question 2. |
| `iqr_rel`, `iqr_rel_near` | As in `q1_spread_by_item.csv`. |
| `epsilon_sq`, `epsilon_sq_near` | As in `q2_kruskal_by_item.csv`. |
| `score_cv`, `score_cv_near` | As in `q3_stability_by_item.csv`. |

### `q4_forecasts.csv` (notebook 08)

Question 4, whether simple models forecast prices one and two months ahead. The forecast
series for an item is the average price over a fixed set of premises: those in the balanced
panel with a price in every month of the window, not counting the August 2024 gap. Flagged
records are left out. Each forecast round, or origin, trains on the months up to it and
forecasts the next two. The method is in [`forecast_evaluation.md`](forecast_evaluation.md).
One row per item, origin, horizon and model.

| Column | Meaning |
|---|---|
| `item_code` | The item. |
| `origin` | The forecast round, 1 to 11. |
| `train_months` | Months of the window the models were trained on, 12 to 22. |
| `horizon` | How many months ahead: 1 or 2. |
| `target_period` | The month forecast. |
| `model` | `naive` (next month = this month), `seasonal_naive` (next month = the same month last year), `ets` (exponential smoothing with a damped trend) or `arima` (ARIMA with one autoregressive term on the monthly change). |
| `forecast` | The forecast price, RM. |
| `actual` | The series' real value that month, RM. Blank in the August 2024 gap. |
| `scale` | The average size of the month-to-month change in the training months, RM. Errors are divided by it to give MASE. |
| `scored` | True when `actual` exists and the forecast counts in the scores. |

### `q4_mase_by_item.csv` (notebook 08)

The forecast scores. One row per item and model, over that item's scored forecasts.

| Column | Meaning |
|---|---|
| `item_code`, `item_name`, `item_group`, `unit` | The item. |
| `gap` | True for the 8 items in the August 2024 gap. |
| `premises` | Premises in the item's fixed set. |
| `model` | As in `q4_forecasts.csv`. |
| `forecasts` | Scored forecasts. |
| `mae` | Mean absolute error, RM. |
| `rmse` | Root mean squared error, RM. It weighs large misses more than `mae`. |
| `mase` | Mean absolute scaled error: each error divided by its `scale`, then averaged. Below 1 means the model beat a naive forecast made inside the training months. |
| `mase_1_month`, `mase_2_months` | MASE for one horizon only. |
| `vs_naive` | `mase` divided by the naive model's `mase` for the same item. Below 1 means the model beat naive on this item: 0.8 means 20% smaller error. |
| `vs_seasonal_naive` | The same, against the seasonal naive model. |

### `q4_seasonality.csv` (notebook 08)

Whether an item's prices move with the calendar. For each item, the analysis pairs each
month's price change in the first year of the window with the change in the same calendar
month a year later, and measures how well they agree.

| Column | Meaning |
|---|---|
| `item_code`, `item_name` | The item. |
| `pairs` | Month pairs compared. A pair is skipped when either change is missing. |
| `spearman` | The Spearman rank correlation of the pairs, from −1 to 1. |
| `p` | Its p-value before correction. |
| `p_bh` | The p-value after the Benjamini-Hochberg correction over the 24 items. |
| `seasonal` | True when `spearman` is above 0 and `p_bh` is below 0.05. |

---

Data: PriceCatcher, KPDN and DOSM, CC BY 4.0.
