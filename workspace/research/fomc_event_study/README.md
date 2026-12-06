# FOMC event-time relationships

This study adds intraday SPY–GLD return correlations and a GLD–IAU gold-fund price-ratio diagnostic to the project's existing daily research. The [research report](../../../docs/fomc_event_study.md) explains the data, formulas, findings, break-screen caveats and sources. A [PDF copy](../../../docs/fomc_event_study.pdf) and [presentation](../../../presentations/fomc_event_study.pptx) are also available.

## Setup

The published repository contains the code, aggregate calculations, event-level correlation and test statistics, and figures. It does **not** include raw SIP bars or event-level asset-return extracts. Those files stay in ignored local storage because Alpaca's [customer agreement](https://files.alpaca.markets/disclosures/library/AcctAppMarginAndCustAgmt.pdf) restricts distribution without written consent. Users with an appropriate Alpaca account can download their own copy.

Python 3.12 was used. From this directory:

```powershell
python -m pip install -r requirements.txt
```

To download the raw historical SIP bars, set `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` in your process environment, then run:

```powershell
python download_alpaca.py
```

Do not commit credentials. The downloader uses explicit SIP, raw adjustment, New York time and pagination. It requests the 24 scheduled 2023–2025 FOMC dates plus matched weekdays, daily GLD/IAU prices for 2022–2025, and early-2026 prices for the final post-event break window. Account entitlements and provider revisions can affect a fresh download.

If the original extracts are already present under `data/`, downloading again is unnecessary. Reproduce the results with:

```powershell
python analyze.py
python additional_checks.py
python build_report_pdf.py
```

The first script checks dates, complete five-minute grids, duplicate keys, positive consistent OHLC values and daily joins. It writes baseline correlations and cointegration diagnostics to `results/`. The second generates the first-five-minute sensitivity, yearly estimates, gold-ratio break screen and figures. Both use fixed seeds with 5,000 bootstrap replications. The PDF builder renders the tracked Markdown report; ReportLab is needed only for that step.

## Interpretation

- The headline pooled SPY–GLD correlation changes from 0.16 before the statement to 0.69 afterward across 24 FOMC meetings. Removing the first five minutes weakens the matched comparison and its bootstrap interval includes zero.
- The fixed GLD–IAU ratio rejects a unit root only under a trend in the displayed samples. A separate 2024–2025 unrestricted Engle–Granger specification reported near-perfect collinearity and is marked numerically invalid.
- The exploratory local ratio-break test flags one of 16 FOMC dates and five of 16 prior-week dates after Bonferroni adjustment. Overlapping 40-session windows and approximate small-sample p-values prevent a clean event-specific conclusion.

These calculations use ETF last-trade bars rather than futures or order-book quotes. See the report for full limitations, definitions and reproducibility details.
