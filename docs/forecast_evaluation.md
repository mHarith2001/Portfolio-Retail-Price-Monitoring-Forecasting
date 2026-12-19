# Forecast evaluation (Q4)

Can next month's price of each basket item be forecast better than by repeating the last price? This page reports the test in full, whether the models win or lose. The code is `src/evaluation.py`; the run is [`notebooks/08_forecast.ipynb`](../notebooks/08_forecast.ipynb).

## The test

- **What is forecast.** One monthly series per item: the average price at a fixed set of shops, the balanced-panel premises that priced the item in every month of the window (every month except August 2024 for the 8 items in the survey gap). With the set fixed, a change in the series is a change in prices, not in which shops were counted.
- **Horizon: 1 and 2 months ahead**, set before any result was seen.
- **Walk-forward testing.** Train on months 1 to 12 and forecast months 13 and 14, then train on 1 to 13 and forecast 14 and 15, and so on: 11 rounds, ending with months 23 and 24. Each forecast uses only the months before it.
- **Four forecasts.** Naive (repeat this month's price); seasonal naive (the price in the same month a year earlier); ETS (exponential smoothing with a damped trend); ARIMA(1,1,0) (this month's change carries on part of last month's). The ETS and ARIMA settings were fixed in advance and are the same for every item. Neither has a seasonal term: the first round trains on one year, from which no seasonal pattern can be estimated.
- **The score is MASE**, mean absolute scaled error: each error divided by the typical one-month price change in that round's training months, then averaged. Naive scores about 1 one month ahead and more two months ahead, so **a model beats naive when its MASE is lower than naive's on the same forecasts.** MASE below 1 alone does not mean that: naive itself is below 1 on 10 of the 24 items, where prices moved less in the test months than in the training months.
- **The August 2024 gap.** For the 8 items in it, forecasts of that month are not scored (2 of each series' 22 forecasts). Naive and ETS fill the month with the July price, from training months only; ARIMA takes it as missing, which the notebook checks. Every average is shown with and without these items.
- Extreme prices flagged in notebook 05 are left out. No step is random, so no seed is needed.

## The answer

**Did a model beat the naive forecast? No, not by a margin that matters.**

- **ARIMA ties naive.** Its mean MASE over the 24 items is 1.167, against naive's 1.164. Without the 8 items in the August 2024 gap it is 1.004, against 1.013. It does better than naive on 8 of the 24 items and worse on the other 16. It is a little worse one month ahead (1.042 against 1.002) and a little better two months ahead (1.293 against 1.326). Its large misses are smaller: one month ahead, 1 forecast in 10 misses by more than 2.65% of the price, against 3.29% for naive.
- **ETS loses**, with a mean MASE of 1.575. It does better than naive on 6 items.
- **Seasonal naive loses badly**, at 4.333: last year's price for the same month is far from today's for most items. Only one item, KACANG TANAH (IMPORT) (imported groundnuts), shows a seasonal pattern the check can detect. So the baseline that counts here is naive.
- **Basket prices move little from one month to the next.** The naive error is the actual price change: half of all changes are below 0.52% of the price over one month and 0.65% over two; 1 in 10 is above 3.29% and 5.09%.
- **The 8 items in the August 2024 gap score worse for every forecast.** They also have the smallest fixed sets of shops (126 to 270 premises).

**A likely reason, which this data cannot prove:** most shops keep a price for months and then change it in one step, so this month's price is usually the best guess for next month. Two years of history are too short to learn when the steps come.

| Forecast | Mean MASE, 24 items | Mean MASE, 16 items outside the gap | 1 month ahead | 2 months ahead | Items better than naive (of 24) |
|---|---:|---:|---:|---:|---:|
| Naive | 1.164 | 1.013 | 1.002 | 1.326 | - |
| Seasonal naive | 4.333 | 3.562 | 4.354 | 4.311 | 2 |
| ETS | 1.575 | 1.340 | 1.412 | 1.739 | 6 |
| ARIMA | 1.167 | 1.004 | 1.042 | 1.293 | 8 |

## Per item

MASE per item, sorted by the naive score. Bold marks a forecast that beats naive on that item. "(gap)" marks the 8 items in the August 2024 gap; "Shops" is the size of the fixed set.

| Item | Shops | Naive | Seasonal naive | ETS | ARIMA |
|---|---:|---:|---:|---:|---:|
| SERBUK KARI DAGING BABAS | 836 | 0.145 | 4.031 | 0.955 | 0.172 |
| TEPUNG BERAS (PELBAGAI JENAMA) | 844 | 0.263 | 4.574 | 0.696 | 0.329 |
| NESTLE CERELAC BERAS - TIN | 440 | 0.555 | 1.757 | **0.421** | **0.547** |
| NESTLE CERELAC BERAS MERAH & SUSU - TIN | 368 | 0.729 | 2.427 | 1.093 | 1.064 |
| COCA COLA (TIN) (gap) | 196 | 0.751 | 5.941 | **0.651** | 0.942 |
| UBI KENTANG IMPORT (CHINA) | 701 | 0.822 | 3.642 | 1.468 | 0.835 |
| JUS OREN PEEL FRESH (MARIGOLD) (gap) | 158 | 0.853 | 6.175 | 1.536 | 0.965 |
| LIMAU KASTURI | 827 | 0.910 | 1.580 | 1.429 | 0.924 |
| MAGGI MI SEGERA PERISA KARI | 811 | 0.929 | 2.327 | **0.895** | **0.724** |
| HALIA BASAH (TUA) | 988 | 0.971 | 2.491 | 1.133 | **0.653** |
| IKAN CENCARU (ANTARA 4 HINGGA 6 EKOR SEKILOGRAM) | 639 | 1.006 | 1.757 | 1.573 | 1.027 |
| SOS CILI MAGGI | 658 | 1.075 | 4.689 | 1.349 | 1.214 |
| PENCUCI PELBAGAI GUNA MR MUSCLE (LAVENDER) (gap) | 156 | 1.179 | 2.278 | 1.210 | **1.114** |
| CILI KERING KERINTING (BERTANGKAI/TIDAK BERTANGKAI) | 625 | 1.222 | 9.346 | **0.495** | **1.162** |
| AYAM BERSIH - STANDARD | 711 | 1.223 | **0.927** | **0.990** | 1.291 |
| NESCAFE 3 IN 1 ORIGINAL (AROMATIC & BALANCED) (gap) | 126 | 1.309 | 4.912 | 1.773 | 1.486 |
| KACANG TANAH (IMPORT) | 759 | 1.399 | 3.891 | 1.982 | 1.506 |
| PENCUCI PELBAGAI GUNA AJAX FABULOSO (LAVENDER) (gap) | 145 | 1.497 | 2.440 | **1.151** | **1.373** |
| BAWANG BESAR KUNING/HOLLAND | 1034 | 1.586 | 7.455 | 2.426 | **0.982** |
| DUTCH LADY 456 (PELBAGAI PERISA) | 588 | 1.664 | 3.089 | 2.216 | 1.776 |
| DUTCH LADY 123 (PELBAGAI PERISA) | 581 | 1.714 | 3.006 | 2.319 | 1.859 |
| UBAT GIGI COLGATE (PUDINA SEGAR) (gap) | 183 | 1.781 | **1.509** | 2.711 | 1.964 |
| UBAT GIGI DARLIE DOUBLE ACTION (PUDINA ASLI) (gap) | 140 | 2.051 | 6.143 | 2.993 | 2.244 |
| MILO (PAKET) (gap) | 270 | 2.303 | 17.599 | 4.339 | **1.863** |

All the scores, with MAE and RMSE in ringgit and the 1- and 2-month split: `data/outputs/q4_mase_by_item.csv`. Every single forecast: `data/outputs/q4_forecasts.csv`.

## Seasonality

For each item, the month-to-month changes in the first year are paired with the changes in the same calendar months of the second year and tested with a Spearman correlation, corrected for testing 24 items (Benjamini–Hochberg). One item, KACANG TANAH (IMPORT) (imported groundnuts), shows a positive pattern after the correction; 5 do before it.

Two years give one pair per calendar month, so only a strong pattern can show up: with 11 pairs, a correlation must be about 0.6 or more to count. **Finding no seasonal pattern does not prove there is none.** Results: `data/outputs/q4_seasonality.csv`.

## Limits

- **Two years exactly.** It is the shortest history in which seasonality can be looked for at all, and a third year cannot be added: after June 2025 the survey was redesigned, and a year earlier reaches back into 2022, whose data has duplicate records.
- **A fixed set of shops is smaller than the panel.** For the 8 items in the gap it keeps 126 to 270 premises.
- **10 of the 264 ARIMA fits raised a warning** (mostly that the fit did not fully converge). Their forecasts are kept as they are: refitting with other settings would be choosing settings after seeing the scores.
- **It is a forecast for 24 items at these shops**, one or two months ahead. It is not a forecast of prices in general, and it makes no inflation claim.

Source data: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics Malaysia (DOSM), licensed under CC BY 4.0.
