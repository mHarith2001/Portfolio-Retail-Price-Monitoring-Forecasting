# Portfolio Retail Price Monitoring Forecasting

*Malaysian Retail Price Variance and Surveillance Targeting*

Work in progress: all four questions are answered, and the figures and the limitations are
written. A final review is still to come.

## The question

A price-monitoring team collects about 2.5 million price records a month from shops across
Malaysia and cannot act on all of them. It needs to know where the same item costs materially
different amounts across premises and states, which item and location pairs are unstable
enough to keep under surveillance, and what price movement to expect for a defined basket in
the near term, so that limited inspection capacity goes where prices actually vary.

Four questions, each answered for a fixed basket of 24 everyday items:

1. **Spread (Q1).** For a given item, how wide is the price spread between shops in the same
   state and month?
2. **States (Q2).** Are the differences between states larger than the differences between
   shops inside a state?
3. **Stability (Q3).** Which item and state pairs have the least stable prices over time?
4. **Forecast (Q4).** What price movement is expected one or two months ahead, and does a
   forecasting model beat simply repeating the last price?

## Headline findings

**Spread (Q1).** For imported potatoes, dried chillies and onions, the middle half of shop
prices in the same state and month spans about 31% of the median price. For Dutch Lady 123
and 456 milk powder it spans about 6%. By item group, the spread is widest for dry goods and
fresh goods, and narrowest for drinks and for milk and baby products.

![Price spread between shops, by item](docs/figures/q1_spread_by_item.png)

**States (Q2).** Shops inside a state differ more than states do, for every item. The states
account for at most 33% of the variation in shop prices (rice flour), and for 12 of the 24
items for less than 10%. The state differences are still real: 24 of 24 items differ between
states after correcting for the number of tests.

![Share of the variation that lies between states, by item](docs/figures/q2_between_states.png)

**Stability (Q3).** Lime (limau kasturi) is the least stable item in every one of the 16
states, and with ginger it fills the top 20 of the 382 ranked item and state pairs. At the
other end, 8 of the 24 items, all of them packaged products, typically keep the same price at
the same shop for 6 months at a time. A pair near the top of the list warrants continued
surveillance; it does not mean that any shop is overcharging, and no shop is named.

![Price stability by item and state](docs/figures/q3_stability_item_state.png)

**Forecast (Q4).** No model beats the naive forecast, which repeats the last price, by a
margin that matters (see "Did the forecast beat a naive baseline?" below).

![Each model's error compared with the naive forecast, by item](docs/figures/q4_models_vs_naive.png)

## Data source and licence

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of
Statistics Malaysia (DOSM), licensed under CC BY 4.0.

The monthly price files were downloaded again on 2026-12-15 and are identical to the files
first downloaded on 2026-09-05. The two lookup files (items and premises) changed at the
publisher in between, so the analysis uses the 2026-12-15 versions. This mix is deliberate,
and `docs/provenance.csv` records the version and hash of every file.

**The two lookup files are kept in this repository.** The publisher has replaced both again
since (the premise lookup on 2026-12-21, the item lookup most recently on 2026-12-23), so the
versions used here can no longer be downloaded. Exact copies are in `data/lookups/`, and the
notebooks read those. To see their columns without running anything, open the 8-row samples in
[`docs/samples/`](docs/samples/). The premise lookup lists shop names and addresses, as the
publisher releases them; no result here names a shop.

The MIT licence (see `LICENSE`) covers only the code and documentation in this repository.
It does not cover the PriceCatcher data, which stays under CC BY 4.0. That includes the two
lookup files and the samples taken from them.

## What this analysis is NOT

**No inflation claim.** PriceCatcher is a surveillance sample, not a representative
market sample; the publisher states inflation analysis requires DOSM CPI data.
This project makes no inflation claim of any kind.

## The analysis window, and why it ends where it does

The window runs from July 2023 to June 2025, 24 months, although the published data runs on
to August 2026, 14 months later. That is deliberate. From July 2025 the publisher
redesigned the survey: the number of premises rose from 1,670 in June 2025 to 2,394 in
July, and the number of items fell from 516 in July to 347 in August. A price series that
crossed that point would partly measure the redesign instead of prices. The findings describe
the survey as it was designed before July 2025, not the current panel.

Earlier data has a different problem. In 11 of the 12 months of 2022, some combinations of
shop, item and date appear more than once, up to 3,273 of them in a month, which would count
those shops twice; from January 2023 on, none does. The window is the longest this project allows,
24 months, ending with the last month before the redesign.

![Premises and items surveyed per month, with the analysis window](docs/figures/window_redesign.png)

## Method

How the 24 items were chosen: [`docs/basket_selection.md`](docs/basket_selection.md).

**Price spread (Q1).** Each premise first gets one price per item and month, the median of its
records that month. Spread is then measured across the balanced-panel premises in each state
and month, as the IQR (the width of the middle half of prices), the gap between the 90th and
10th percentiles, and the CV; a state and month with fewer than 8 premises is skipped. Each
item's spread is the median over its states and months, and items are compared by the IQR as
a share of the median price. Extreme prices, more than 3 IQRs outside the middle half of an
item's prices, are flagged and left out, and the results are also shown with them:
[`notebooks/05_dispersion.ipynb`](notebooks/05_dispersion.ipynb) and [`docs/load_log.md`](docs/load_log.md).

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
the state comparison runs on a geographically reshaped sample.

To test whether the answers depend on that choice of shops, the main results of Q1, Q2 and Q3
were repeated on a wider panel: the 1,571 premises surveyed in at least 15 of the 24 months.
How to judge agreement was written down first. **Every headline finding holds on both
panels.** The two share 85.9% of their premises, so this shows that the findings do not hang on
the 221 extra shops, not that they would hold for any set of shops. Details:
[`docs/panel_report.md`](docs/panel_report.md) and
[`notebooks/10_panel_check.ipynb`](notebooks/10_panel_check.ipynb).

## Reproducing this

1. Install Python 3.13 and the pinned packages: `pip install -r requirements.txt`.
2. Run the notebooks in `notebooks/` in order, 01 to 10.
   - **01** downloads the 56 monthly price files into `data/raw/`, which is never committed.
     It checks them and the two lookup files in `data/lookups/` against the hashes in
     `docs/provenance.csv`, and stops if any file differs.
   - **02 to 08, and 10**, read the monthly files and the lookups only through `src/load.py`,
     which applies the load rules.
     Each month is reduced before the next is read, so the full window is never in memory at
     once. The heaviest notebooks still need about 1.4 GB
     ([`docs/load_log.md`](docs/load_log.md)).
   - **09** draws the figures from the committed results alone, so it runs without the raw data.
3. Each module in `src/` checks itself when run directly, for example `python src/evaluation.py`.
   The exception is `src/acquisition.py`, the download step that notebook 01 runs.

`data/outputs/` holds the results the notebooks write, so a rerun can be compared with them
file by file. Every column of those files, and of the published files the analysis reads, is
described in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Limitations

The full list, each limit with the figure behind it, is in
[`docs/limitations.md`](docs/limitations.md). The ones a reader most needs:

- **No inflation claim**, as stated above.
- **The window ends at the July 2025 survey redesign**, as shown above.
- **1.65% of the rows are dropped** because their item code is missing from the publisher's
  item lookup. The drop is counted, and no basket item is affected.
- **August 2024 is a gap** for drinks and for cleaning and personal care. That month is set to
  missing for them in all four questions.
- **The panel keeps 74% of the premises, unevenly across states**, so the state
  comparison runs on a reshaped sample.
- **Shops are not fully independent**, so the state comparison's p-values are a guide, not exact.
- **Two years hold only two seasonal cycles**, so finding no seasonality does not prove there is none.
- **No shop is named or judged.** A high spread or an unstable price is a reason for continued
  surveillance, not evidence that a shop is overcharging.
