"""Hold the synthetic prices and GJR targets fixed. Vary fees and the exit rule."""
import pandas as pd

from paper import prices, run
from risk import signals


def compare(close):
    weights, _, _ = signals(close)
    target = weights["GJR"]
    market = close.loc[target.index]
    rows = []
    # run() rejects insolvency, so a 100% drawdown cannot trigger an exit.
    for halt in (0.20, 1.0):
        for bps in (0, 5, 20):
            book = run(market, target, bps=bps, halt=halt)
            stopped = book.index[book.halted]
            rows.append({
                "halt": "20%" if halt == 0.20 else "off",
                "fee_bp": bps,
                "trigger": stopped[0] if len(stopped) else pd.NaT,
                "exit_due": stopped[1] if len(stopped) > 1 else pd.NaT,
                "fees": book.fee.sum(),
                "final_nav": book.nav.iloc[-1],
            })
    return pd.DataFrame(rows).set_index(["halt", "fee_bp"])


if __name__ == "__main__":
    print(compare(prices().A).round(2).to_string())
