# Portfolio Retail Price Monitoring Forecasting

*Malaysian Retail Price Variance and Surveillance Targeting*

Work in progress: the data is downloaded and checked, the 24-item basket is fixed, the
premise panel is built, the spread between premises (Q1) is measured, the states are
compared (Q2) and price stability over time (Q3) is ranked. The short-term forecast (Q4) is
in review.

## The question

## Headline findings

## Data source and licence

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of
Statistics Malaysia (DOSM), licensed under CC BY 4.0.

The monthly price files were downloaded again on 2026-12-15 and are identical to the files
first downloaded on 2026-09-05. The two lookup files (items and premises) changed at the
publisher in between, so the analysis uses the 2026-12-15 versions. This mix is deliberate,
and `docs/provenance.csv` records the version and hash of every file.

The MIT licence (see `LICENSE`) covers only the code and documentation in this repository.
It does not cover the PriceCatcher data, which stays under CC BY 4.0.

## What this analysis is NOT

**No inflation claim.** PriceCatcher is a surveillance sample, not a representative
market sample; the publisher states inflation analysis requires DOSM CPI data.
This project makes no inflation claim of any kind.

## The analysis window, and why it ends where it does

## Method

How the 24 items were chosen: [`docs/basket_selection.md`](docs/basket_selection.md).

**Comparing states (Q2).** Each premise gets one value per item, the median of its monthly
prices, and the states are compared with a Kruskal-Wallis test, which works on ranks and
does not need bell-shaped prices. Epsilon-squared, the share of the variation that lies
between states, sits next to every p-value. Dunn's test finds which pairs of states differ,
and the Benjamini-Hochberg method corrects all 2,904 p-values together. The test assumes
independent observations, which holds only in part: one value per premise removes the
repeated records of a shop, but shops in the same town or chain can still move together, so
the p-values are a guide rather than exact. Details:
[`docs/statistical_method.md`](docs/statistical_method.md).

**Price stability (Q3).** For each premise and item, the CV of its monthly prices over every
run of 6 months shows how much that shop's price moved; a shop that kept its price scores 0.
Missing months are never filled in: a run with one missing month uses the other five and is
flagged, and a run with two or more missing is dropped. Each item and state gets the median
score of its premises, and the pairs are ranked into a targeting list. A pair near the top
warrants continued surveillance; it does not mean that any shop is overcharging, and no
premise is named. The ranking is checked without the flagged runs, with 3- and 12-month runs,
and with the IQR instead of the CV:
[`notebooks/07_stability.ipynb`](notebooks/07_stability.ipynb).

**Forecasting (Q4).** Each item gets one monthly series: the average price at a fixed set of
shops that priced it in every month, so the series moves with prices, not with which shops
were counted. Four forecasts are tested 1 and 2 months ahead, walking forward through the
window in 11 rounds, each using only the months before it: naive (repeat this month's price),
seasonal naive (the same month a year earlier), exponential smoothing (ETS) and ARIMA. Their
settings were fixed before any result was seen. The score is MASE, the error divided by the
typical one-month price change. Details: [`docs/forecast_evaluation.md`](docs/forecast_evaluation.md)
and [`notebooks/08_forecast.ipynb`](notebooks/08_forecast.ipynb).

## Did the forecast beat a naive baseline?

No, not by a margin that matters. The best model, ARIMA, ties the naive forecast: a mean
MASE of 1.167 over the 24 items against naive's 1.164, better on 8 items and worse
on 16. ETS loses (1.575) and seasonal naive loses badly (4.333). Basket prices
move little month to month: half of all one-month changes are below 0.52% of the price.

Two years of data hold exactly two examples of each calendar month, the fewest in which
seasonality can be looked for at all. Only one item shows a seasonal pattern the test can
detect; for the others, finding none does not prove there is none. A third year cannot be added: later
data crosses the survey redesign of July 2025, and earlier data reaches 2022, whose records
have duplicates. Full results, item by item:
[`docs/forecast_evaluation.md`](docs/forecast_evaluation.md).

## How the panel was controlled

PriceCatcher surveys a changing set of premises, and a change in which shops are surveyed
can look like a change in prices. So every price question uses only the 1,350 premises
surveyed in all 24 months of the window. That removes 25.9% of the premises, 9.4% of the
price records and 21.0% of the item-premise pairs. All 16 states keep at least 15
premises, but states kept their premises at very different rates, from 49.7% to 100%, so
the state comparison runs on a geographically reshaped sample. Details:
[`docs/panel_report.md`](docs/panel_report.md).

## Reproducing this

## Limitations
