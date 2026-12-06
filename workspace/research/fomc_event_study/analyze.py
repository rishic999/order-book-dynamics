"""Reproduce the FOMC cross-market and gold-pair study from saved Alpaca bars.

Run: python analyze.py
Intraday bars are consolidated SIP trade bars, labeled by bar start in UTC.
All event windows and the matched same-weekday reference use New York time.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from statsmodels.tsa.stattools import adfuller, coint
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
RNG = np.random.default_rng(47283)
BOOTSTRAPS = 5000
WINDOWS = ["Before", "Statement", "Press conference"]


def validate_intraday(df, symbols, expected_meetings):
    assert set(df.symbol) == set(symbols)
    assert df.meeting_date.nunique() == expected_meetings
    assert not df.duplicated(["meeting_date", "session_type", "symbol", "timestamp_utc"]).any()
    assert np.isfinite(df[["open", "high", "low", "close"]].to_numpy()).all()
    assert (df[["open", "high", "low", "close"]] > 0).all().all()
    assert ((df.high >= df[["open", "close", "low"]].max(axis=1)) &
            (df.low <= df[["open", "close", "high"]].min(axis=1))).all()
    df = df.copy()
    df["local"] = pd.to_datetime(df.timestamp_utc, utc=True).dt.tz_convert("America/New_York")
    assert (df.local.dt.strftime("%Y-%m-%d") == df.session_date).all()
    df["minute"] = df.local.dt.hour * 60 + df.local.dt.minute
    expected = set(range(13 * 60 + 20, 15 * 60 + 1, 5))
    for key, group in df.groupby(["meeting_date", "session_type", "symbol"]):
        if set(group.minute) != expected:
            raise ValueError(f"Missing, extra or off-grid bars in {key}")
    assert len(df) == expected_meetings * 2 * len(symbols) * len(expected)
    return df


def five_minute_returns(df):
    close = df.pivot(index=["meeting_date", "session_date", "session_type", "minute"],
                     columns="symbol", values="close").sort_index().reset_index()
    close = close.sort_values(["meeting_date", "session_type", "minute"])
    for col in ["SPY", "GLD"]:
        close[col + "_return_bp"] = (np.log(close[col]).groupby(
            [close.meeting_date, close.session_type]).diff() * 10000)
    close = close.loc[(close.minute >= 13 * 60 + 30) & (close.minute < 15 * 60)].copy()
    close["window"] = pd.cut(close.minute, [809, 839, 869, 899], labels=WINDOWS)
    # Each return is close(current 5-minute bar)/close(previous 5-minute bar).
    # A bar labelled 14:00 spans 14:00-14:05 and includes the statement.
    assert len(close) == 24 * 2 * 18
    assert close[["SPY_return_bp", "GLD_return_bp"]].notna().all().all()
    assert close.window.notna().all()
    return close


def correlation(frame):
    return float(frame.SPY_return_bp.corr(frame.GLD_return_bp))


def summarize_correlation(returns):
    grouped = returns.groupby(["session_type", "window"], observed=True)
    point = {(kind, str(w)): correlation(g) for (kind, w), g in grouped}
    meetings = np.array(sorted(returns.meeting_date.unique()))
    chunks = {m: returns[returns.meeting_date == m] for m in meetings}
    draws = {key: [] for key in point}
    diffdraws = []
    for _ in range(BOOTSTRAPS):
        selected = RNG.choice(meetings, size=len(meetings), replace=True)
        sample = pd.concat([chunks[m] for m in selected], ignore_index=True)
        vals = {(kind, str(w)): correlation(g) for (kind, w), g in
                sample.groupby(["session_type", "window"], observed=True)}
        for k in draws:
            draws[k].append(vals[k])
        diffdraws.append((vals[("FOMC", "Statement")] - vals[("FOMC", "Before")]) -
                         (vals[("PriorWeek", "Statement")] - vals[("PriorWeek", "Before")]))
    rows = []
    for (kind, window), val in point.items():
        g = returns[(returns.session_type == kind) & (returns.window == window)]
        lo, hi = np.percentile(draws[(kind, window)], [2.5, 97.5])
        rows.append(dict(session_type=kind, window=window, correlation=val,
                         ci_low=float(lo), ci_high=float(hi), n_returns=len(g), n_meetings=g.meeting_date.nunique(),
                         spearman=float(spearmanr(g.SPY_return_bp, g.GLD_return_bp).statistic)))
    diff = ((point[("FOMC", "Statement")] - point[("FOMC", "Before")]) -
            (point[("PriorWeek", "Statement")] - point[("PriorWeek", "Before")]))
    loo = []
    for m in meetings:
        x = returns[(returns.meeting_date != m) & (returns.session_type == "FOMC")]
        a = correlation(x[x.window == "Before"])
        b = correlation(x[x.window == "Statement"])
        loo.append(dict(excluded=m, pre=a, statement=b, change=b-a))
    individual = []
    for (m, kind, w), g in returns.groupby(["meeting_date", "session_type", "window"], observed=True):
        individual.append(dict(meeting=m, session_type=kind, window=str(w), corr=correlation(g)))
    summary = {"difference_in_changes":diff,
               "difference_in_changes_bootstrap_95":np.percentile(diffdraws,[2.5,97.5]).tolist(),
               "fomc_change_leave_one_out_range":[min(x["change"] for x in loo),max(x["change"] for x in loo)]}
    return pd.DataFrame(rows), pd.DataFrame(individual), pd.DataFrame(loo), summary


def daily_close(path):
    x = pd.read_csv(path)
    x["date"] = pd.to_datetime(x.timestamp_utc, utc=True).dt.tz_convert("America/New_York").dt.date
    if x.duplicated(["date", "symbol"]).any() or (x.close <= 0).any():
        raise ValueError(f"Duplicate or invalid daily prices in {path}")
    return x.pivot(index="date", columns="symbol", values="close")


def cointegration(daily, start, end, trend):
    sub = daily.loc[(daily.index >= pd.to_datetime(start).date()) &
                    (daily.index <= pd.to_datetime(end).date()), ["GLD", "IAU"]].dropna()
    log = np.log(sub)
    t = np.arange(1, len(sub) + 1, dtype=float)
    design = np.column_stack([np.ones(len(sub)), log.IAU, t]) if trend == "ct" else np.column_stack([np.ones(len(sub)), log.IAU])
    coef = np.linalg.lstsq(design, log.GLD, rcond=None)[0]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        stat, p, crit = coint(log.GLD, log.IAU, trend=trend, autolag="aic")
    numerically_valid = bool(np.isfinite(stat) and not any("colinear" in str(w.message).lower() for w in caught))
    # With beta fixed at one for two funds holding the same asset, the directly
    # observed log ratio can be tested using ordinary ADF critical values.
    ratio = log.GLD - log.IAU
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        ratio_test = adfuller(ratio, regression=trend, autolag="AIC")
        adf_gld = adfuller(log.GLD, regression="c", autolag="AIC")[1]
        adf_iau = adfuller(log.IAU, regression="c", autolag="AIC")[1]
        adf_dgld = adfuller(log.GLD.diff().dropna(), regression="c", autolag="AIC")[1]
        adf_diau = adfuller(log.IAU.diff().dropna(), regression="c", autolag="AIC")[1]
    return {"n":len(sub), "start":str(sub.index[0]), "end":str(sub.index[-1]),
            "trend":trend, "stat":float(stat) if numerically_valid else None,
            "pvalue":float(p) if numerically_valid else None,
            "engle_granger_numerically_valid":numerically_valid,
            "ratio_adf_stat":float(ratio_test[0]), "ratio_adf_pvalue":float(ratio_test[1]),
            "ratio_adf_lags":int(ratio_test[2]),
            "critical_5pct":float(crit[1]), "intercept":float(coef[0]),
            "beta":float(coef[1]), "time_coefficient":float(coef[2]) if trend == "ct" else None,
            "residual_sd_bp":float(np.std((log.GLD - design @ coef)*10000, ddof=1)),
            "adf_level_p_gld":float(adf_gld), "adf_level_p_iau":float(adf_iau),
            "adf_difference_p_gld":float(adf_dgld), "adf_difference_p_iau":float(adf_diau)}


def gold_pair_changes(gold, beta):
    wide = gold.pivot(index=["meeting_date", "session_date", "session_type", "minute"],
                      columns="symbol", values="close").reset_index()
    output = []
    for (meeting, day, kind), g in wide.groupby(["meeting_date", "session_date", "session_type"]):
        g = g.set_index("minute")
        for phase, start, end in [("Before", 805, 835), ("Statement", 835, 865),
                                  ("Press conference", 865, 895)]:
            # Bar closes: 13:25 = 13:30, 13:55 = 14:00, etc.
            delta = 10000 * (np.log(g.loc[end, "GLD"] / g.loc[start, "GLD"]) -
                             beta * np.log(g.loc[end, "IAU"] / g.loc[start, "IAU"]))
            output.append({"meeting":meeting,"date":day,"session_type":kind,"window":phase,
                           "hedged_change_bp":float(delta),"absolute_hedged_change_bp":abs(float(delta))})
    return pd.DataFrame(output)


def main():
    base = validate_intraday(pd.read_csv(DATA / "spy_gld_sip_5min.csv"), ["SPY", "GLD"], 24)
    returns = five_minute_returns(base)
    results, individual, loo, diff = summarize_correlation(returns)
    results.to_csv(OUT / "correlations.csv", index=False)
    individual.to_csv(OUT / "meeting_correlations.csv", index=False)
    loo.to_csv(OUT / "leave_one_out.csv", index=False)
    returns.to_csv(OUT / "five_minute_returns.csv", index=False)
    daily = daily_close(DATA / "spy_gld_sip_daily_2018_2025.csv")[["GLD"]].join(
        daily_close(DATA / "iau_sip_daily_2022_2025.csv"), how="inner")
    assert len(daily) == 1003 and daily.notna().all().all()
    train = cointegration(daily, "2022-01-01", "2023-12-31", "ct")
    test = cointegration(daily, "2024-01-01", "2025-12-31", "ct")
    # Separate fixed specification without trend is a sensitivity check, not model selection.
    train_no_trend = cointegration(daily, "2022-01-01", "2023-12-31", "c")
    test_no_trend = cointegration(daily, "2024-01-01", "2025-12-31", "c")
    raw = pd.read_csv(DATA / "spy_gld_sip_5min.csv")
    raw = raw[(raw.symbol == "GLD") & (raw.meeting_date >= "2024-01-01")]
    iau = pd.read_csv(DATA / "iau_sip_5min_2024_2025.csv")
    gold = validate_intraday(pd.concat([raw, iau], ignore_index=True), ["GLD", "IAU"], 16)
    # Fix the hedge elasticity to 1: both funds aim to track the same metal.
    gold_changes = gold_pair_changes(gold, 1.0)
    gold_changes.to_csv(OUT / "gold_pair_hedged_changes.csv", index=False)
    medians = (gold_changes.groupby(["session_type", "window"])["absolute_hedged_change_bp"]
               .agg(["median", "mean", "count"]).reset_index())
    medians.to_csv(OUT / "gold_pair_summary.csv", index=False)
    paired = gold_changes[gold_changes.window == "Statement"].pivot(index="meeting", columns="session_type", values="absolute_hedged_change_bp")
    d = (paired.FOMC - paired.PriorWeek).to_numpy()
    boot = np.array([np.median(RNG.choice(d, size=len(d), replace=True)) for _ in range(BOOTSTRAPS)])
    payload = {"comparison":diff, "gold_training":train, "gold_out_of_sample":test,
               "gold_training_no_trend":train_no_trend,
               "gold_out_of_sample_no_trend":test_no_trend,
               "gold_hedge_beta":1.0,
               "gold_statement_paired_median_difference_bp":float(np.median(d)),
               "gold_statement_paired_median_difference_bootstrap_95_bp":np.percentile(boot,[2.5,97.5]).tolist(),
               "gold_statement_event_greater_count":int((d>0).sum())}
    (OUT / "summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print("CORRELATIONS\n", results.to_string(index=False))
    print("\nGOLD HEDGE CHANGES\n", medians.to_string(index=False))
    print("\nSUMMARY\n", json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
