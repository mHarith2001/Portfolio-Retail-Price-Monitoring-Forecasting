# Portfolio Retail Price Monitoring Forecasting

*Malaysian Retail Price Variance and Surveillance Targeting*

Work in progress: the data is downloaded and checked, the 24-item basket is fixed, and the
premise panel is built. The first price measure, the spread between premises (Q1), is in
review.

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

## Did the forecast beat a naive baseline?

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
