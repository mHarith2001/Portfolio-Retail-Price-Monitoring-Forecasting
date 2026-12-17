# The premise panel

PriceCatcher does not survey the same shops every month. Premises join and leave the
survey over time. If the set of shops changes, a monthly median can move even when no
price did: forty cheaper shops joining looks like a price fall. This page shows how the
analysis keeps the set of premises fixed, and what that costs.

Everything here comes from `notebooks/04_panel_construction.ipynb`, using the panel
rules in `src/panel.py`. The window is 2023-07 to 2025-06, 24 months.

## Three panels

A premise counts as present in a month if it reported any item that month, not only the
item under study. A shop that reports 40 items but not the 41st has not left the survey.

| Panel | Rule | Premises | Share of full sample | Used for |
|---|---|---:|---:|---|
| Full sample | Seen in any month of the window | 1,822 | 100.0% | Data-quality reporting only |
| Near-balanced | Seen in at least 15 of the 24 months | 1,571 | 86.2% | Checking whether a result depends on the panel |
| Balanced | Seen in all 24 months | 1,350 | 74.1% | Every price question: spread, state comparison, stability and forecast |

The full sample counts premises after the load rules. Before them it has 1,824 premises.
The two that drop out are the placeholder code `-1` ("Unknown Premise", 2 months) and
premise 20927, which is missing from the current premise lookup (1 month).

**The load rules do not shrink the balanced panel.** Counted before the rules drop
unmatched items and premises, it also has 1,350 premises, and none leaves it because of
the drops.

## What balancing costs

| Panel | Premises excluded | Price records excluded | Item-premise pairs excluded |
|---|---:|---:|---:|
| Balanced | 25.9% | 9.4% | 21.0% |
| Near-balanced | 13.8% | 3.8% | 10.9% |

The three measures differ because every excluded premise was surveyed for only part of
the window: they are a quarter of the premises but hold under a tenth of the price records. There is no
money-value measure, because a price here is the cost of one item on one day. Adding
prices together gives a number with no meaning.

## Premises joining and leaving

The full sample grew from 1,493 premises in 2023-07 to 1,670 in 2025-06. In a typical
month 8 premises joined and 7 left (medians). The biggest intake came in 2024-02 (86
joined) and 2024-03 (52 joined). Without the balanced panel, those new premises would
change the monthly figures by themselves. The full table is in
`data/outputs/panel_churn_by_month.csv`.

## Premises per state

All 16 states keep balanced premises. The fewest are 15, in W.P. Putrajaya and W.P.
Labuan, so no state is dropped from the state comparison.

| State | Full | Balanced | Near-balanced | Retained |
|---|---:|---:|---:|---:|
| W.P. Putrajaya | 30 | 15 | 21 | 50.0% |
| W.P. Labuan | 15 | 15 | 15 | 100.0% |
| Melaka | 32 | 27 | 27 | 84.4% |
| Negeri Sembilan | 51 | 41 | 47 | 80.4% |
| Perlis | 46 | 45 | 46 | 97.8% |
| Pahang | 163 | 81 | 144 | 49.7% |
| Kedah | 119 | 87 | 88 | 73.1% |
| Selangor | 105 | 88 | 93 | 83.8% |
| Pulau Pinang | 116 | 93 | 99 | 80.2% |
| Perak | 156 | 103 | 146 | 66.0% |
| Terengganu | 123 | 110 | 115 | 89.4% |
| W.P. Kuala Lumpur | 140 | 111 | 118 | 79.3% |
| Sabah | 161 | 126 | 139 | 78.3% |
| Kelantan | 169 | 128 | 141 | 75.7% |
| Johor | 200 | 130 | 169 | 65.0% |
| Sarawak | 196 | 150 | 163 | 76.5% |

Two points for anyone reading the state comparison:

- **Putrajaya and Labuan rest on 15 premises each**, against 150 in Sarawak. Their
  pairwise comparisons carry the most uncertainty.
- **States kept their premises at very different rates**, from 49.7% (Pahang) to 100%
  (Labuan). The balanced panel is not a smaller copy of the full sample; its geography
  is reshaped. States are compared on panels that were filtered unevenly.

## Items missing at premises that are present

A balanced premise is present every month, but it does not record every item every
month. For each item-premise pair seen at least once in the window, this is the share of
months with no record:

| Items | Months with no record |
|---|---:|
| All items, balanced panel | 29.6% |
| Basket items, balanced panel | 15.4% |
| Basket items, without 2024-08 | 14.4% |

| Basket item group | All 24 months | Without 2024-08 |
|---|---:|---:|
| BARANGAN BERBUNGKUS (packaged goods) | 8.1% | 8.1% |
| BARANGAN KERING (dry goods) | 13.9% | 13.9% |
| BARANGAN SEGAR (fresh goods) | 8.6% | 8.6% |
| MINUMAN (drinks) | 27.2% | 24.1% |
| PRODUK KEBERSIHAN (cleaning and personal care) | 26.9% | 23.8% |
| SUSU DAN BARANGAN BAYI (milk and baby products) | 10.6% | 10.7% |

The August 2024 survey gap (see `basket_selection.md`) shows up here as missing items in
drinks and in cleaning and personal care, not as premises leaving. Those two groups also
have the most gaps in the other months.

## How strong the near-balanced check is

The near-balanced panel exists to test whether a result depends on the choice of panel.
It can only do that if it differs enough from the balanced panel.

The first rule was 18 or more months. At 18, the 1,350 balanced premises made up 95.7% of
the 1,410 near-balanced ones: the two panels were almost the same, so agreement between
them would have meant little. At 15 or more months, the balanced premises make up 85.9% of
the 1,571 near-balanced ones. Of the 221 near-balanced premises that are not in the
balanced panel, 129 first appeared in 2024-02 or 2024-03, so the check tests exactly the
intake described above.

The rule was changed after the panel sizes were measured, but before any price was
analysed.

## The window is the first control

In mid-2025 the survey changed shape. Surveyed premises jumped from 1,670 in June to
2,394 in July (+43%), and items fell from 516 in July to 347 in August (-33%). These counts
are before the load rules, from `data/outputs/profile_by_month.csv`. No panel can absorb a
change that large honestly, so the window ends in June 2025.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
