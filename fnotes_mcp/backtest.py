"""Backtests that report the checks next to the headline, in the style of the labs.

Execution comes from WilmottLab/paper.py: a decision at close t fills at close t+1,
fees are charged on traded value, a drawdown halt latches, and the last row is marked.
"""
import numpy as np
import pandas as pd

from .engines import paper

RULES = {
    "moving_average": "Long when the 10-close average is above the 250-close average.",
    "ema": "Long when the 12-span EMA is above the 48-span EMA.",
    "breakout": "Enter above the prior 20-close high, exit below the prior 20-close low.",
    "trend": "Long while the 40-close log-price slope is positive.",
    "up_fraction": "Enter when under 30% of the last 14 days rose, exit above 70%.",
    "oscillator": "Enter when a smoothed 14-close range oscillator is under 30%, exit above 70%.",
    "bands": "Enter below the lower 20-day, 2-SD band, exit at the moving average.",
    "sign_memory": "Long when daily return signs persist (63-day sign autocorrelation).",
    "vote": "Long when at least two of moving_average, breakout and bands agree.",
    "buy_and_hold": "Always fully invested.",
}
SIZING = {
    "full": "Signal times 100% of equity.",
    "risk_scaled": "Signal times the smallest of a 12% vol target, a 1.8% one-day 95% loss "
                   "budget and a 15% loss under a 30% gap (WilmottLab rules).",
}


def targets(close: pd.Series, rule: str, sizing: str) -> pd.Series:
    if rule not in RULES:
        raise ValueError(f"Unknown rule '{rule}'. Choose one of: {', '.join(RULES)}.")
    if sizing not in SIZING:
        raise ValueError(f"Unknown sizing '{sizing}'. Choose 'full' or 'risk_scaled'.")
    signal = (pd.Series(1.0, index=close.index) if rule == "buy_and_hold"
              else paper.indicators(close)[rule])
    scale = paper.risk_scale(close) if sizing == "risk_scaled" else 1.0
    return (signal * scale).clip(0, 1).fillna(0.0).rename("asset")


def _summary(book: pd.DataFrame) -> dict:
    rep = paper.report(book)
    out = {k: (None if pd.isna(v) else round(float(v), 4)) for k, v in rep.items()}
    out["time_invested_pct"] = round(100 * float((book.units_asset.abs() > 1e-12).mean()), 2)
    out["average_gross_pct"] = round(100 * float(book.gross.mean()), 2)
    out["final_nav"] = round(float(book.nav.iloc[-1]), 2)
    return out


def run(close: pd.Series, rule="vote", sizing="full", bps=5.0, halt=0.20,
        capital=100_000.0, truncate=35, placebos=60):
    close = close.rename("asset")
    if len(close) < 300:
        raise ValueError(f"Backtests need at least 300 daily closes; got {len(close)}.")
    w = targets(close, rule, sizing)
    settings = dict(bps=bps, halt=halt, capital=capital)
    book = paper.run(close, w, **settings)
    result = {"rule": rule, "rule_definition": RULES[rule], "sizing": SIZING[sizing],
              "execution": f"Decision at close t fills at close t+1; {bps} bp per trade; "
                           f"{int(halt*100)}% drawdown halt latches; final position marked, not sold.",
              "strategy": _summary(book)}

    hold = paper.run(close, pd.Series(1.0, index=close.index, name="asset"), bps=bps, halt=1.0,
                     capital=capital)
    result["buy_and_hold"] = {**_summary(hold), "note": "Fully invested throughout, no drawdown halt."}
    level = float(book.gross.mean())
    const = paper.run(close, pd.Series(level, index=close.index, name="asset"), **settings)
    result["constant_exposure_baseline"] = {
        "weight_pct": round(100 * level, 2), **_summary(const),
        "why": "Same average exposure as the strategy, no timing. If it does as well, "
               "the result came from holding less, not from the signal."}

    # Look-ahead: dropping later prices must not change any earlier decision or fill.
    cut = len(close) - truncate
    short = paper.run(close.iloc[:cut], targets(close.iloc[:cut], rule, sizing), **settings)
    cols = ["nav", "units_asset", "trade_asset", "fee"]
    gap = float((book[cols].iloc[:cut] - short[cols]).abs().to_numpy().max())
    result["lookahead_check"] = {
        "dropped_last_rows": truncate, "max_difference_before_cut": gap,
        "passed": gap < 1e-8,
        "meaning": "Earlier orders and fills are unchanged when future data is removed."}

    # Placebo: the same target sequence rotated to other dates (same exposure, other timing).
    net = result["strategy"]["net %"]
    if w.abs().sum() > 0 and placebos > 0:
        start = int(np.argmax(w.to_numpy() != 0))
        span = len(w) - start
        shifts = np.unique(np.linspace(span // 20, span - span // 20, placebos).astype(int))
        values = []
        for k in shifts:
            rolled = w.copy()
            rolled.iloc[start:] = np.roll(w.iloc[start:].to_numpy(), k)
            values.append(paper.report(paper.run(close, rolled, **settings))["net %"])
        values = np.array(values)
        result["shifted_date_placebo"] = {
            "rotations": int(len(values)),
            "placebo_net_pct": {"p5": round(float(np.percentile(values, 5)), 3),
                                "median": round(float(np.median(values)), 3),
                                "p95": round(float(np.percentile(values, 95)), 3)},
            "strategy_beats_pct_of_placebos": round(100 * float((values < net).mean()), 1),
            "meaning": "Rotations keep the exposure pattern but move it in time. Beating most of "
                       "them hints that timing mattered; this is a retrospective diagnostic."}

    result["fee_sweep"] = [
        {"bps": b, "net %": round(float(paper.report(paper.run(close, w, bps=b, halt=halt,
                                                                capital=capital))["net %"]), 4)}
        for b in (0.0, 5.0, 10.0, 25.0)]
    result["fee_sweep_note"] = ("If a higher fee ever looks better, fees moved the drawdown-halt "
                                "date; compare the halt flags before reading it as a cost effect.")
    result["recent_ledger"] = [
        {"date": d.strftime("%Y-%m-%d"), "close": round(float(close.loc[d]), 4),
         "target_next_close": round(float(r.next_asset), 4),
         "units": round(float(r.units_asset), 6), "nav": round(float(r.nav), 2),
         "halted": bool(r.halted)}
        for d, r in book.tail(5).iterrows()]
    result["caveat"] = ("Simulated research result. Fractional units, no slippage beyond the fee, "
                        "no taxes or market impact. Not evidence of a live trading edge.")
    return result
