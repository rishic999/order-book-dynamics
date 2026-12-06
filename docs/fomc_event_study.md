# FOMC announcements and cross-market relationships

## Intraday correlation and a gold-fund cointegration diagnostic

**Research note | 6 December 2026 | Event sample: 2023–2025**

## Executive summary

This study adds an intraday perspective to the repository's daily analysis. For 24 scheduled Federal Open Market Committee (FOMC) decisions from 2023 through 2025, the pooled correlation of five-minute SPY and GLD returns was 0.16 in the half hour before the statement and 0.69 in the half hour after it. The corresponding correlations on matched days one week earlier were 0.10 and −0.11. The difference between the two changes was 0.74 correlation points, with an event-pair bootstrap interval of 0.17 to 1.14. The result is descriptive: this comparison does not isolate the causal effect of the Fed's announcement. [1, 2]

The first five minutes matter. After dropping that interval symmetrically from the event and comparison windows, the event-day correlation still rises from 0.09 to 0.45, but the matched change is 0.49 and its 95% bootstrap interval, −0.08 to 0.96, includes zero. The stronger headline therefore depends in part on the immediate release period, and the remaining association is less precisely estimated.

For a long-run diagnostic, GLD and IAU are a natural pair because both seek to track the price of gold. Their fixed one-for-one log price ratio rejects a unit root in both the 2022–2023 and 2024–2025 daily samples when a linear trend is included, but not when it is omitted. That finding supports a trend-adjusted relationship under the test assumptions; it is not proof that the relationship cannot change. [3–5]

An exploratory screen for local level or trend shifts around 16 FOMC dates found one nominally significant meeting after a Bonferroni adjustment, compared with five of 16 matched comparison dates. Because the short windows overlap, the small-sample test may be miscalibrated, and other news is present, the screen does not establish an FOMC-specific break. The 30-minute gold-fund ratio also moves more on FOMC days **before** the statement, so the observed difference cannot be attributed to the release alone.

## 1. Question and contribution

The existing repository studies daily cross-asset relationships and order-book behavior around macroeconomic events. This note asks a narrower question: **do equity and gold returns move together differently immediately before and after an FOMC decision?** It then examines whether a pair with an economic reason to share a long-run price relationship shows unusually large short-run movements or local shifts around those dates.

The two parts answer different questions. SPY–GLD correlation measures the direction and strength of co-movement over short return intervals. The GLD–IAU exercise studies a long-run relationship between two funds with exposure to the same underlying asset. It does not assert that SPY and GLD are cointegrated. Neither component estimates a trading strategy or reconstructs the order book.

## 2. Sample and event-time design

We use the 24 scheduled FOMC statement dates in 2023–2025. The Federal Reserve generally releases the statement at 2:00 p.m. Eastern and begins the Chair's press conference at 2:30 p.m. [1] For every meeting, the comparison is the same weekday exactly seven calendar days earlier. The November 2024 FOMC statement fell on a Thursday, so its matched day is also a Thursday. The reference days are not screened for other announcements.

For SPY and GLD we retrieve consolidated SIP five-minute trade bars and calculate close-to-close log returns in basis points:

`five-minute return = 10,000 × ln(current bar close / previous bar close)`

A bar labelled 2:00 p.m. covers 2:00–2:05 p.m. Its return uses the close of the 1:55 bar as the previous price and includes the immediate statement response. All times use America/New_York and account for daylight saving time. Each window contributes six return pairs per meeting, or 144 pairs per window across 24 meetings. The bar at 1:25 p.m. supplies the opening endpoint for the first pre-statement return. [2]

| Window | Eastern time | Interpretation |
|---|---|---|
| Before | 1:30–2:00 p.m. | Same-day pre-statement baseline |
| Statement | 2:00–2:30 p.m. | Statement and any simultaneous material |
| Press conference | 2:30–3:00 p.m. | Start of the Chair's press conference |

The confidence intervals below resample the 24 event/comparison **pairs**, retaining the six observations within each window. They quantify sampling uncertainty under the event-pair bootstrap; they do not make the comparison causal. Pooled correlations can be influenced heavily by high-volatility meetings, and six-point within-meeting correlations are noisy.

## 3. Equity and gold returns move more closely together after statements

![SPY–GLD pooled correlations with event-pair bootstrap intervals](../workspace/research/fomc_event_study/results/correlation_intervals.png)

*Figure 1. Pearson correlations of five-minute returns, with 95% event-pair bootstrap intervals. Each point uses 144 return pairs from 24 sessions.*

| Window | FOMC day | 95% interval | Prior week | 95% interval |
|---|---:|---:|---:|---:|
| Before | 0.162 | [−0.026, 0.329] | 0.096 | [−0.166, 0.300] |
| Statement | 0.695 | [0.495, 0.834] | −0.113 | [−0.383, 0.306] |
| Press conference | 0.722 | [0.601, 0.806] | −0.044 | [−0.174, 0.103] |

The FOMC-day correlation increased by 0.532 points from the pre-statement to statement window. The prior-week correlation decreased by 0.208 points. Subtracting those changes gives 0.741, with a 95% paired event-bootstrap interval of [0.165, 1.136]. This is a difference in **correlation points**, not a percentage change or an estimated causal treatment effect.

The result remains positive across several descriptive checks. The Spearman rank correlation in the FOMC statement window is 0.550, compared with Pearson's 0.695. Leaving out any single meeting leaves the pooled FOMC-day increase between 0.493 and 0.597. In 21 of the 24 meetings, the six-return within-meeting correlation was higher after the statement; the same was true for 15 of 24 comparison days. These counts do not imply that each individual estimate is precise.

![Within-meeting correlation changes](../workspace/research/fomc_event_study/results/meeting_changes.png)

*Figure 2. Each bar is the FOMC statement-window correlation minus that meeting's pre-statement correlation. Each component uses only six return pairs.*

### The immediate release interval contributes materially

To see how much the first five minutes matter, remove the first five-minute return from both the pre-statement and statement windows on both event and comparison days. This leaves five observations per meeting per window, or 120 pooled pairs.

| Sample | Before, first five minutes removed | Statement, first five minutes removed |
|---|---:|---:|
| FOMC day | 0.094 | 0.452 |
| Prior week | 0.140 | 0.004 |

The resulting difference between changes is 0.494, with a 95% paired bootstrap interval of [−0.082, 0.960]. The point estimate remains positive, but the interval includes zero. This sensitivity check does not prove that the announcement caused the original change; it shows that excluding the first five minutes materially weakens the evidence.

### The strength varies across years

| FOMC year | Meetings | Before | Statement | Press conference |
|---|---:|---:|---:|---:|
| 2023 | 8 | 0.203 | 0.805 | 0.690 |
| 2024 | 8 | 0.340 | 0.822 | 0.813 |
| 2025 | 8 | 0.017 | 0.317 | 0.697 |

These yearly estimates each pool only 48 pairs per window. They illustrate heterogeneity rather than a reliable regime classification. The statement-window correlation is substantially lower in 2025 than in 2023 or 2024, while the press-conference estimate remains positive in all three years. The full event-level and comparison-day outputs are saved with the code.

## 4. What the gold-fund cointegration check measures

Correlation of returns and cointegration of price levels are different concepts. Two return series can be positively correlated while their price ratio drifts without limit. A cointegrating relationship means that a particular combination of nonstationary price series is stationary, possibly around an allowed deterministic trend. A stationary deviation tends to fluctuate around a stable mean or trend; that statement alone says nothing about whether the deviation can be traded profitably.

Both GLD and IAU seek to reflect gold prices, with different fees. [3, 4] That motivates a one-for-one exposure in log prices and permits a gradual deterministic drift in their ratio. We define:

`gold ratio in basis points = 10,000 × [ln(GLD price) − ln(IAU price)]`

We test this fixed ratio with an augmented Dickey–Fuller (ADF) unit-root test, with and without a linear trend and with AIC lag selection. The null is a unit root. Rejecting that null under a trend specification is consistent with stationarity **around the fitted trend**, not stationarity around an unchanging ratio. The integration-order assumptions and specification matter; a rejection does not rule out future structural change. [5]

| Daily sample | Trading days | ADF p-value with trend | ADF p-value without trend |
|---|---:|---:|---:|
| 2022–2023 | 501 | < 0.001 | 0.900 |
| 2024–2025 | 502 | < 0.001 | 0.853 |

The trend is not a cosmetic choice: without it, the fixed-ratio test does not reject the unit-root null in either period. The funds' differing expenses offer an economic reason for drift, but the observed drift may also contain other effects. In 2022–2023 the separate level ADF p-values for GLD and IAU were 0.393 and 0.403, while first-difference p-values were below 0.001; these diagnostics are consistent with, but do not prove, the usual I(1) assumption.

As a further check, fit the ratio's linear trend using 2022–2023 only and extrapolate it through 2024–2025. The later residual has a mean of 0.12 bp and a standard deviation of 2.38 bp; an ADF test of that residual rejects a unit root at p < 0.001. This is a retrospective diagnostic using the observed later period, not a demonstrated trading rule.

An unrestricted 2024–2025 Engle–Granger calculation reported near-perfect collinearity and returned an unreliable numerical result, which is not interpreted here.

## 5. Does the ratio move unusually around announcements?

For the 16 FOMC decisions in 2024–2025, we compute the absolute change in the one-for-one log ratio over each half-hour window, in basis points. This measures a **change from the start of the window**; it is not the distance from a known equilibrium price.

![Gold fund ratio movements](../workspace/research/fomc_event_study/results/gold_ratio_movements.png)

*Figure 3. Median absolute change in the GLD–IAU log ratio across 16 FOMC and matched-day pairs. One basis point is approximately 0.01%.*

| Window | FOMC day, median bp | Prior week, median bp |
|---|---:|---:|
| Before | 1.77 | 0.69 |
| Statement | 1.41 | 0.68 |
| Press conference | 1.83 | 0.95 |

The ratio moves more on FOMC days in all three windows, but the difference is already present before the statement. At the meeting-pair level, the median difference between the FOMC and comparison changes from before to statement is 0.22 bp, with a paired bootstrap interval of [−0.60, 0.52] bp; nine of 16 paired differences are positive. This statistic is the **median of paired differences**, not the difference between the medians in the table.

These are small changes in last-trade prices. Asynchronous trades, bid–ask bounce and rounding can be important at this scale. The bars contain neither executable quotes nor transaction costs, and the movement of a ratio over 30 minutes is not itself a breakdown of cointegration.

## 6. An exploratory local break screen

To examine persistence at a longer horizon, we test for a change in the restricted GLD–IAU ratio's local level or slope at each event date. For each of the 16 FOMC dates and each matched comparison date, the sample contains 20 trading-day closes before the date and 20 from the date onward. The regression is:

`ratio = intercept + trend × day + level_shift × post + slope_shift × day × post + error`

Here `day` is measured in trading sessions relative to the candidate date. We jointly test whether the level and slope shifts are zero, using a HAC covariance estimate with three lags. For the final 2025 meeting, the post window extends into January 2026. We apply Bonferroni adjustment separately to the 16 meeting tests and the 16 comparison-date tests.

| Candidate dates | Tests | Unadjusted p < 0.05 | Bonferroni-adjusted p < 0.05 |
|---|---:|---:|---:|
| FOMC | 16 | 3 | 1 |
| Prior-week comparison | 16 | 6 | 5 |

The single adjusted FOMC rejection occurs at the 29 January 2025 candidate date. However, several comparison dates also trigger the screen, including dates whose windows overlap the same market periods. This is a warning that the nominal small-sample p-values may be poorly calibrated and that the procedure is sensitive to local noise or other events. The tests do not compare unrestricted cointegrating vectors, and they do not identify a causal FOMC-induced break. Multiple-testing adjustment does not repair invalid or miscalibrated individual p-values. The evidence therefore does **not** support a clean FOMC-specific break conclusion.

## 7. Limitations and recommended next test

- **Market coverage.** These are consolidated ETF trade bars. They do not provide the futures, quoted depth, order flow, executable spreads or queue information used in a market-microstructure study.
- **Event comparability.** One prior weekday controls for weekday and time of day but can contain CPI, earnings, geopolitical news or other market-moving information. Some FOMC meetings also release projections. The 2:30 window includes the press conference.
- **Sample size and selection.** There are 24 meetings for correlation and 16 for the gold-fund event checks. Windows overlap across nearby daily break tests. The choices and follow-up checks are exploratory, with potential selection and multiple-testing effects.
- **Measurement.** Five-minute trade closes need not be synchronous. The gold ETF ratio changes by only a few basis points, so stale prices and bid–ask bounce can be comparable to the measured movement. Raw daily prices are used; the gold-fund sample begins after IAU's 2021 reverse split. [6]
- **Inference.** Pooled correlations weight large moves heavily; event-pair bootstrap intervals assume meetings are suitable resampling units. ADF results depend on a fixed one-for-one coefficient and an appropriate trend, and a local regression break is not automatically a cointegration break.

The most direct next test is to repeat the same windows using synchronized **futures and bid/ask quotes** from the project's data provider. Predefine the asset pair, roll rule, event and matched-day selection, quote-age limit and test statistic. Compare the first five minutes with the remainder of the half-hour, report event-level dispersion, and use a larger set of placebo days. For a long-run break claim, first specify the cointegrating relationship and an appropriately powered structural-change test; compare its behavior at FOMC and placebo dates.

## Data and reproducibility

The analysis used Alpaca consolidated SIP historical bars retrieved on 6 December 2026. The raw bar files remain in the local ignored `data/` directory because Alpaca's published customer terms restrict redistribution without written consent. [7] The repository includes the code, a downloader for users with their own entitled credentials, aggregated results, figures, and this report. The six-slide initial presentation has been expanded to accompany this note.

Run `python analyze.py` and then `python additional_checks.py` from `workspace/research/fomc_event_study` after placing the documented raw files in `data/`, or obtain them with `download_alpaca.py`. The first script validates OHLC consistency, matching, duplicates, complete five-minute grids and daily joins. The second creates the sensitivity and local-break results. Random seeds and 5,000 bootstrap draws are fixed in the source. The December 2025 break window uses data through January 2026; the supplied 2026 download covers January–February.

## Sources

1. Federal Reserve, [FOMC meeting calendars and statements](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) and [2025–2026 schedule and release times](https://www.federalreserve.gov/newsevents/pressreleases/monetary20240809a.htm).
2. Alpaca, [Historical stock bars](https://docs.alpaca.markets/us/reference/stockbars) and [market-data FAQ](https://docs.alpaca.markets/us/docs/market-data-faq). The bar data used in the calculations are the locally retained SIP extracts.
3. State Street, [SPDR Gold Shares objective and expenses](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld).
4. iShares, [iShares Gold Trust objective and sponsor fee](https://www.ishares.com/us/products/239561/ishares-gold-trust-iau).
5. statsmodels, [augmented Dickey–Fuller test](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.adfuller.html) and [Engle–Granger cointegration test](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html).
6. iShares, [2023 annual report, including the 2021 reverse split](https://www.ishares.com/us/literature/annual-report/iau-20231231.pdf).
7. Alpaca Securities, [customer agreement, market-data use](https://files.alpaca.markets/disclosures/library/AcctAppMarginAndCustAgmt.pdf).
