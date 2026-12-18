# Statistical method: comparing states (Q2)

The question: are the price differences between states larger than the differences between
shops inside a state?

Notebook: [`notebooks/06_state_comparison.ipynb`](../notebooks/06_state_comparison.ipynb).
Code: [`src/state_tests.py`](../src/state_tests.py).

## What is compared

- The 1,350 premises surveyed in all 24 months ([`panel_report.md`](panel_report.md)).
- The 24 basket items. Each premise gets one value per item: the median of its monthly
  prices from July 2023 to June 2025. That gives 24,517 values.
- August 2024 prices for drinks and for cleaning and personal care are missing (a survey
  gap), so the values for those eight items come from the other 23 months.
- Extreme prices are kept. The comparison uses medians, which they barely move. The check
  at the end shows the result without them.

## The tests

| Step | Test | What it answers |
|---|---|---|
| 1 | Kruskal-Wallis, one test per item across the 16 states | Do some states price the item higher or lower than others? |
| 2 | Epsilon-squared, next to every Kruskal-Wallis p-value | How much of the variation lies between states, from 0 (none) to 1 (all) |
| 3 | Dunn's test, every pair of states, for items where step 1 is significant | Which states differ |
| 4 | Benjamini-Hochberg correction over all tests together | Keeps the expected share of false discoveries at or below 5% |

**Why Kruskal-Wallis and not ANOVA.** Prices are skewed to the right, the states have very
different numbers of premises (from 4 to 142 per item), and normal distributions cannot be
assumed. Kruskal-Wallis works on ranks, so it needs none of that.

**Epsilon-squared** here equals the share of the variation in price ranks that lies between
states. Below 0.5, shops inside a state differ more than the states do.

**Dunn's test** ranks the premises of all states together and corrects for tied prices. It
is written with scipy and pandas in `src/state_tests.py`. Its self-check reproduces a
hand-worked example, and for two groups it reproduces scipy's Kruskal-Wallis result.

## The family of tests

| | Count |
|---|---:|
| Kruskal-Wallis tests | 24 |
| Dunn's pairs (120 for each of the 24 items) | 2,880 |
| **Tests in the family** | **2,904** |
| Significance level and false discovery rate | 0.05 |
| Significant before correction | 1,234 |
| Significant after correction | 980 (24 Kruskal-Wallis, 956 pairs) |

All tests form one family, not one family per item. That way the 5% false discovery rate
covers every claim the analysis makes, as a whole. Dunn's test runs for items whose
Kruskal-Wallis test is significant before correction. All 24 were significant before and
after, so that choice changes nothing.

## Results

- **For every item, shops inside a state differ more than states do.** Epsilon-squared
  runs from 0.034 (Nestle Cerelac red rice and milk) to 0.328 (rice flour), with a median of
  0.101. At most about a third of the variation lies between states.
- **The state differences are still real.** All 24 Kruskal-Wallis tests are significant
  after correction, and 956 of the 2,880 state pairs differ.
- **Size of the gaps.** In the significant pairs, the gap between the two state medians is
  8.6% of the item's price at the median, and 61.2% at the largest (ginger, W.P. Labuan
  against Kelantan). 67 significant pairs have a gap under 2% and are labelled trivial: real,
  but too small to matter to a shopper.
- **Which states are dearer.** Ranking the state medians item by item, W.P. Labuan, Sabah,
  Sarawak, Terengganu and Kelantan are usually at the dear end, and Perak, Negeri Sembilan,
  Kedah and Pulau Pinang at the cheap end. This describes the data; it does not explain it.

## How far to trust the p-values

- **The tests assume independent observations.** One value per premise removes the
  repeated records of the same shop, but it does not remove every link: shops in the same
  town, or in the same chain, may set prices together. Read the p-values as a guide, not as
  exact.
- **Significant is not the same as large.** With 742 to 1,257 premises per item, small gaps
  can pass the test. That is why epsilon-squared and the price gap sit next to every
  p-value.
- **W.P. Putrajaya and W.P. Labuan** have 15 balanced premises each (4 to 15 for a given
  item), against 150 in Sarawak. 696 of the 2,880 pairs include one of them, and so do 173
  of the 956 significant pairs. They are marked `thin_state_pair` in
  `data/outputs/q2_dunn_pairs.csv` and are the least reliable comparisons in this study.
- **States are represented unevenly.** States kept between 49.7% and 100% of their
  premises when the panel was built, so each state is represented by the shops that stayed
  in the survey.

## Two checks

| Check | All 24 items still significant | Largest change in epsilon-squared | Item order kept (Spearman) |
|---|---|---|---:|
| Extreme prices removed | Yes | 0.013 (Dutch Lady 456) | 0.99 |
| Only values from 12 or more months | Yes | 0.049 (chicken) | 0.93 |

10.7% of the premise values rest on fewer than 12 months, and 1.1% on a single month.
Prices drift over two years, so a value from a few months reflects one point in time.
Neither check changes the answer: no item comes near 0.5.

## Output files

| File | Contents |
|---|---|
| `data/outputs/q2_kruskal_by_item.csv` | One row per item: test statistic, p-value before and after correction, epsilon-squared, group sizes, and both checks |
| `data/outputs/q2_dunn_pairs.csv` | One row per item and pair of states: sizes, medians, gap, z, p-values, and the significant, trivial and thin-state labels |
| `data/outputs/q2_state_medians.csv` | Each item's number of premises, median price and IQR in each state |

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
