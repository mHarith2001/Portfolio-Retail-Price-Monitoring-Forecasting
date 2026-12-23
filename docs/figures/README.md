# Figures

All five figures are drawn by [`notebooks/09_figures.ipynb`](../../notebooks/09_figures.ipynb)
from the committed results in `data/outputs/`. Each one answers a single question and names
its source at the foot.

| Figure | What it shows | Why this form |
|---|---|---|
| [`window_redesign.png`](window_redesign.png) | Premises and items surveyed each month over all the data, with the analysis window shaded | A line over time shows the jump at the July 2025 redesign at a glance. Premises and items are counted on very different scales, so each gets its own panel instead of sharing one chart with two axes |
| [`q1_spread_by_item.png`](q1_spread_by_item.png) | Each item's price spread between shops: the width of the middle half of shop prices as a share of the median price | Horizontal bars sorted by size make the ranking readable and leave room for the long item names. A share of the price, not ringgit, so a cheap can of drink and a costly tin of milk powder compare fairly |
| [`q2_between_states.png`](q2_between_states.png) | For each item, the share of the variation in shop prices that lies between states (epsilon-squared) | Sorted bars on the full 0 to 1 scale, with a line at one half, show that every item stays well below it. A cut-off scale would make small shares look large |
| [`q3_stability_item_state.png`](q3_stability_item_state.png) | The stability score of every item in every state | A heat map shows all 384 item and state pairs at once, so the pattern by item (the rows) and by state (the columns) is visible without a table. One colour, light to dark, because the score only runs one way. Grey marks the 2 pairs with too few premises to rank |
| [`q4_models_vs_naive.png`](q4_models_vs_naive.png) | How much larger or smaller each model's forecast error is than the naive forecast's, in percent, item by item | Dots on one line per item compare the two models with naive and with each other. A plain percent scale with a zero line reads without explanation: left of zero the model beat naive, right of it naive won. One ETS point lies far to the right, so it is drawn at the edge with its value instead of stretching the scale for every other item |

**Colours.** Blue and orange are the first two colours of a palette checked for colour-blind
readers. Only the forecast chart needs two; every other chart uses blue alone.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
