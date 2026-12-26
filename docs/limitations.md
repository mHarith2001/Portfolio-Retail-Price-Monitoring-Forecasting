# Limitations

What this analysis can and cannot claim. Each limit gives the figure that makes it concrete
and the file the figure comes from.

## What the analysis does not claim

- **No inflation claim.** PriceCatcher is a price surveillance sample, not a representative
  market sample. The publisher states that inflation analysis should use DOSM's consumer
  price index instead. No result here is a claim about inflation, the national price level
  or the market as a whole.
- **Differences are described, not explained.** The analysis measures how prices differ
  between shops and states and how they move. It makes no claim about why a shop prices
  differently.
- **No shop is named or judged.** The premise lookup names real businesses, so results are
  given by item and state, never by premise. A high spread or an unstable price is a reason
  for continued surveillance. It does not mean that any shop is overcharging, and the
  analysis does not test compliance with any price rule.
- **The basket is a selection.** It holds 24 of the 523 items in the window, chosen by how
  widely and how steadily they were surveyed, not by their prices
  ([`basket_selection.md`](basket_selection.md)). Results describe these 24 items only.

## The data

- **The window ends where the survey was redesigned.** The window runs from July 2023 to
  June 2025; the data goes on to August 2026. From July 2025 the publisher changed the
  survey: the number of premises rose from 1,670 in June 2025 to 2,394 in July, and the
  number of items fell from 516 in July to 347 in August
  (`data/outputs/profile_by_month.csv`). A series crossing that point would partly measure
  the redesign rather than prices. The findings describe the survey as it was in the
  window, not the current panel.
- **The window cannot reach into 2022.** In 11 of the 12 months of 2022, some combinations
  of shop, item and date appear more than once: 76 to 3,273 of them a month. From January 2023 to
  August 2026, 44 months, there are none (`data/outputs/profile_by_month.csv`). A duplicate
  counts a shop twice in any average, so the window starts after them.
- **Some rows describe items the lookup does not know.** 976,033 of the 59,029,299 rows in
  the window (1.65%) carry an item code missing from the publisher's item lookup, so they
  have no name, unit or group. A further 270 rows carry a premise code missing from the
  premise lookup, and 5 a placeholder premise code. All are dropped when the data is loaded,
  and counted ([`load_log.md`](load_log.md)). Totals after loading therefore match the
  publisher's totals minus the logged drops, not the totals themselves. No basket item is
  affected: the basket was chosen only from items the lookup describes.
- **August 2024 is a gap for two item groups.** That month, drinks were surveyed at 28
  premises against 1,406 in a median month, and cleaning and personal care at 24 against
  1,331.5 ([`basket_selection.md`](basket_selection.md)). Whether they were not surveyed or
  the rows are missing from the published file cannot be told from the data. Their August
  2024 prices are set to missing in all four questions: 66 drink and 58 cleaning and
  personal care records among the basket items ([`load_log.md`](load_log.md)). The state
  comparison and the spread measures use the other months; in the stability ranking, every
  6-month run that includes the month is flagged and the ranking is checked without those
  runs; in the forecast, that month is never scored, and every aggregate score is given with
  and without the 8 items in the two groups.
- **Extreme prices are flagged, not removed.** 25,609 of 5,209,692 priced basket records
  (0.49%) lie more than 3 IQRs outside the middle half of their item's prices
  ([`load_log.md`](load_log.md)). Most look like typing errors, but the data cannot prove
  that about any single record. They stay in the data and are left out of the spread,
  stability and forecast measures. No item was dropped for having them. For three items the
  flagged prices form a steady second price level; for them, keeping or leaving out the
  flags changes the spread a lot, and both versions are reported.

- **The lookups are a fixed version.** Which rows are dropped, and each shop's state, come from
  the two lookup files as downloaded on 2026-12-15. The publisher has replaced both since. The
  repository keeps the versions used, in `data/lookups/`, so the results can be rebuilt. Whether a
  newer lookup would change any result was not tested.

## The method

- **The panel keeps 74% of the premises, unevenly.** Every price question uses only the
  1,350 premises surveyed in all 24 months, 74.1% of the full sample. States kept between
  49.7% and 100% of their premises ([`panel_report.md`](panel_report.md)), so the state
  comparison runs on a geographically reshaped sample, not a smaller copy of the full one.
  Repeating Q1, Q2 and Q3 on 1,571 premises surveyed in at least 15 months left every headline
  finding unchanged, but the two panels share 85.9% of their premises, so that check is limited
  ([`panel_report.md`](panel_report.md)).
- **Two states rest on 15 premises each.** W.P. Putrajaya and W.P. Labuan have 15 balanced
  premises each, against 150 in Sarawak. Their pairwise comparisons are the least reliable in
  the study and are marked in `data/outputs/q2_dunn_pairs.csv`
  ([`statistical_method.md`](statistical_method.md)).
- **Shops are not fully independent.** The state comparison assumes independent
  observations. One value per premise removes the repeated records of the same shop, but
  shops in the same town or chain may still set prices together. The p-values are a guide,
  not exact ([`statistical_method.md`](statistical_method.md)).

## The forecast

- **Short and narrow.** The forecast looks 1 and 2 months ahead, for 24 items at fixed sets
  of shops. It is not a projection of prices in general. Its uncertainty is the spread of
  its past errors, not a prediction interval
  ([`forecast_evaluation.md`](forecast_evaluation.md)).
- **Two years hold only two seasonal cycles.** Each calendar month appears twice, so only a
  strong seasonal pattern can be detected, and finding none does not prove there is none. A
  third year cannot be added: later data crosses the July 2025 redesign, and earlier data
  reaches the 2022 duplicates.
- **Every score comes from one series per item.** That series is the average price at a
  fixed set of shops: the panel premises that priced the item in every month (every month
  but August 2024 for the 8 items in the gap). Because the
  set never changes, a move in the series is a move in prices, not in which shops were
  counted. Every forecast score, in the README, in
  [`forecast_evaluation.md`](forecast_evaluation.md) and in `data/outputs/q4_*.csv`, comes
  from this series alone.
- **The market median is a check, not a forecast.** Notebook 08 (section 10) draws a second
  series beside each item: the median over every panel shop that priced the item that
  month. If a few shops in the fixed set pushed the average, the median would not follow,
  and the two lines would part. The check finds no sign of that, but it cannot detect an
  error shared by many shops. No model or baseline is run on the median: shop prices sit on
  round price points, so the median often stays flat for months, and in a training period
  where it never changes the forecast score cannot be computed.
- **The 8 items in the August 2024 gap rest on the smallest sets.** Their fixed sets keep
  12% to 23% of the panel shops that priced them, 126 to 270 shops, against 42% to 86% for
  the other 16 items (notebook 08, section 2). Their series rest on fewer shops, which is one
  more reason every aggregate score is given with and without them.
- **The settings were fixed before any result was seen.** Different settings could score
  better on some items, but choosing them after seeing the scores would make the test
  meaningless.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
