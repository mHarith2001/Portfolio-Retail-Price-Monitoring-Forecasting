# Load log

What the load rules removed or flagged in the analysis window (2023-07 to 2025-06), and how
much memory each notebook needs. The row counts and table sizes come from
`notebooks/04_panel_construction.ipynb` and `notebooks/05_dispersion.ipynb`. The rules themselves are in `src/load.py` and
`src/dispersion.py`.

## Rows removed by the load rules

All items, all premises, 24 months:

| Step | Rows |
|---|---:|
| Rows read | 59,029,299 |
| Item code missing from the item lookup | 976,033 |
| Placeholder premise code (0 or below) | 5 |
| Premise code missing from the premise lookup | 270 |
| **Rows kept** | **58,052,991** |

The counts reconcile: 59,029,299 - 976,033 - 5 - 270 = 58,052,991. The loader checks this
for every month and stops if a month does not add up. The unmatched items are 1.65% of the
rows read.

## The August 2024 survey gap

For drinks (MINUMAN) and cleaning and personal care (PRODUK KEBERSIHAN), every 2024-08
price is set to missing before any price measure. Among the 24 basket items this affected
66 drink records and 58 cleaning and personal care records. The records stay in the data,
so the premises still count as present that month.

## Extreme prices

A record is flagged when its price lies more than 3 IQRs outside the middle half of its
own item's prices, over all premises and the whole window. Flagged records are kept in the
data, left out of the spread measures, and reported here.

**25,609 of 5,209,692 priced basket records are flagged (0.49%).** The count for each item
is in `data/outputs/outlier_flags_by_item.csv`.

The ten highest flagged prices:

| Item | Unit | Price (RM) | State | Month |
|---|---|---:|---|---|
| 2010 DUTCH LADY 456 (PELBAGAI PERISA) | 850g | 2,299.00 | Johor | 2024-07 |
| 95 HALIA BASAH (TUA) | 1kg | 1,400.00 | Selangor | 2024-12 |
| 47 IKAN CENCARU (ANTARA 4 HINGGA 6 EKOR SEKILOGRAM) | 1kg | 1,099.00 | Johor | 2023-08 |
| 95 HALIA BASAH (TUA) | 1kg | 1,030.00 | W.P. Kuala Lumpur | 2025-06 |
| 368 KACANG TANAH (IMPORT) | 1kg | 1,000.00 | Sabah | 2025-03 |
| 1 AYAM BERSIH - STANDARD | 1kg | 880.00 | W.P. Kuala Lumpur | 2025-06 |
| 129 BAWANG BESAR KUNING/HOLLAND | 1kg | 600.00 | Pahang | 2025-06 |
| 1131 UBI KENTANG IMPORT (CHINA) | 1kg | 269.00 | W.P. Kuala Lumpur | 2025-05 |
| 1591 TEPUNG BERAS (PELBAGAI JENAMA) | 500 g | 250.00 | Terengganu | 2025-03 |
| 1131 UBI KENTANG IMPORT (CHINA) | 1kg | 248.00 | Terengganu | 2025-02 |

These look like typing errors: a ginger price of RM 1,400 a kilo is not a real price.

**Three items are different.** For them, the flagged prices form a steady second price
level, not scattered errors:

| Item | Records flagged | Usual price (median) | Flagged prices (middle half) | Premises with a flagged price | Months with flags |
|---|---:|---:|---|---:|---:|
| 2009 DUTCH LADY 123 (PELBAGAI PERISA), 850g | 4.35% | RM 23.90 | RM 33.75 to 33.80 | 177 | 24 of 24 |
| 2010 DUTCH LADY 456 (PELBAGAI PERISA), 850g | 4.43% | RM 23.90 | RM 33.12 to 33.80 | 189 | 24 of 24 |
| 368 KACANG TANAH (IMPORT), 1kg | 2.73% | RM 9.50 | RM 16.90 to 17.99 | 93 | 24 of 24 |

It may be a different pack size or grade recorded under the same item code, but the data
cannot show that. These items stay in the basket: dropping an item for having odd prices
would make the basket look more stable than it is.

**What the flags change.** Over all 24 items, the median CV is 0.0967 without the flagged
records and 0.0984 with them. For the three items above the difference is large: CV rises
by 65.6% (Dutch Lady 456), 56.7% (Dutch Lady 123) and 20.1% (groundnut) when the flagged
records are kept. For every other item it changes by 5.5% or less. Both versions are in
`data/outputs/q1_outlier_sensitivity.csv`.

## Memory

**Size of the tables held in memory:**

| Table | Size |
|---|---:|
| Largest single month, after the lookups are joined | 181.0 MB |
| Basket records for the whole window (notebook 05) | 140.7 MB |
| Premise, item and month record counts for all items (notebook 04) | 81.8 MB |
| One price per premise, item and month (notebook 05) | 12.9 MB |

**Peak memory of each notebook:** the most its Python process ever held, measured on
2026-12-26 in a run of all ten notebooks on Windows, rounded to 10 MB. A run three
days earlier gave figures within 10% of these.

| Notebook | Peak |
|---|---:|
| `01_acquisition` | 140 MB |
| `02_profiling` | 880 MB |
| `03_basket_selection` | 140 MB |
| `04_panel_construction` | 860 MB |
| `05_dispersion` | 1,210 MB |
| `06_state_comparison` | 1,260 MB |
| `07_stability` | 1,220 MB |
| `08_forecast` | 1,300 MB |
| `09_figures` | 190 MB |
| `10_panel_check` | 1,350 MB |

The raw window is never held in one table: each month is reduced before the next is read, and
that loop peaks at about 830 MB. The higher peaks come after it, when notebooks 05 to 08 and 10
flag extreme prices and build one price per premise and month from 5.2 million basket records.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
