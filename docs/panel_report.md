# The premise panel

PriceCatcher does not survey the same shops every month. Premises join and leave the
survey over time. If the set of shops changes, a monthly median can move even when no
price did: forty cheaper shops joining looks like a price fall. This page shows how the
analysis keeps the set of premises fixed, and what that costs.

Everything here comes from `notebooks/04_panel_construction.ipynb`, using the panel
rules in `src/panel.py`, except the near-balanced results, which come from
`notebooks/10_panel_check.ipynb`. The window is 2023-07 to 2025-06, 24 months.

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
premise 20927, which is missing from the premise lookup used here (1 month).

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

## What the near-balanced check found

The main results of Q1, Q2 and Q3 were repeated on the 1,571 near-balanced premises. Only the
set of shops changed; every rule and threshold stayed the same. The way to judge agreement was
written down before any price result was computed on this panel (notebook 10, section 1).

**Every headline finding holds on both panels.**

| Headline finding | Balanced | Near-balanced |
|---|---|---|
| Widest spread: potatoes, dried chillies and onions (median of the three) | 31.4% of the price | 30.4% |
| Narrowest spread: Dutch Lady 123 and 456 (median of the two) | 5.6% of the price | 5.9% |
| Shops inside a state differ more than states do | 24 of 24 items | 24 of 24 items |
| Largest share of the variation that lies between states (rice flour) | 0.328 | 0.310 |
| Items where that share is below 0.10 | 12 of 24 | 12 of 24 |
| Items that differ between states after the correction | 24 of 24 | 24 of 24 |
| Lime is the least stable item | 16 of 16 states | 16 of 16 states |
| Lime and ginger fill the top 20 item and state pairs | 16 and 4 | 16 and 4 |
| Items that typically keep the same price for 6 months | 8 | the same 8 |

The order of the items, and of the item and state pairs, is almost the same on both panels
(Spearman 0.979 to 0.999).

**What does move.**

- With more shops, more state pairs pass the test: 1,030 of 2,880 against 956. Of these, 903 are
  significant on both panels, 53 only on the balanced one and 127 only on the near-balanced one.
  A single pair of states near the 5% line therefore can depend on the panel.
- The item that moves most in spread is Colgate toothpaste, from 15.1% to 17.3% of the price.

**What the check cannot show.** The two panels share 85.9% of their premises. Agreement means the
findings do not hang on the 221 extra shops. It does not prove that they hold for any set of
shops. Q4 was not repeated: its series already use only shops that priced the item in every month.

All figures are in `data/outputs/near_balanced_findings.csv` and
`data/outputs/near_balanced_by_item.csv`, or printed in notebook 10.

## The window is the first control

In mid-2025 the survey changed shape. Surveyed premises jumped from 1,670 in June to
2,394 in July (+43%), and items fell from 516 in July to 347 in August (-33%). These counts
are before the load rules, from `data/outputs/profile_by_month.csv`. No panel can absorb a
change that large honestly, so the window ends in June 2025.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
