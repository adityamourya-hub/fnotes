[Home](../README.md) / Python guide · [Investigations](experiments.md) · [Notebook index](index.md)

# From a pandas row to a trade

A target is the position the model wants. Units are the position the account owns. Keeping those two columns separate makes most of the examples here easier to debug.

## Setup

Run these commands from the repository root on macOS or Linux with Python 3.11 or newer. On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas scipy
```

This is enough for the snippets below and the [fee comparison](../LevyLab/fee_sweep.py). For the book notebooks and the full base test suite, install `python -m pip install -r requirements.txt`. Launch JupyterLab with `python -m jupyterlab`. Choose the environment you just created and keep the notebooks in their lab folders. Several labs have different modules named `desk` or `models`. Use a fresh kernel when switching labs.

## One trade

Paste this block into Python from the repository root. It uses the same simulator and four observations as the [timing test](../JackelLab/test_lab.py). The final flat close makes it easy to catch an extra fee.

```python
import numpy as np
import pandas as pd
from JackelLab.paper import run

dates = pd.bdate_range("2020-01-01", periods=4)
close = pd.Series([100., 200., 220., 220.], index=dates)
target = pd.Series([0.5, 0., 0., 0.], index=dates)
book = run(close, target, capital=1000, bps=10)

print(book[["units_asset", "next_asset", "fee", "cash", "nav"]])
np.testing.assert_allclose(book.nav, [1000., 999.50, 1048.95, 1048.95])
np.testing.assert_allclose(book.cash + book.units_asset * close, book.nav)
```

Now replace only the first price with 50. Leave the targets fixed. The ledger should be identical because the account held no units through the first move. Change the third price instead and the exit proceeds and fee both change.

## Build a feature and try to break it

[Implementation](../technical_indicators.py) · [Indicator tests](../test_indicators.py) · [Synthetic closes](../LevyLab/sample.csv)

```python
import pandas as pd
import technical_indicators as ti

prices = pd.read_csv("LevyLab/sample.csv", parse_dates=["Date"], index_col="Date")

def features(frame):
    return (frame.pipe(ti.moving_average, 25)
                 .pipe(ti.relative_strength_index)
                 .pipe(ti.gjr_volatility)
                 .pipe(ti.expected_shortfall)
                 .pipe(ti.trend_target))

full = features(prices)
pd.testing.assert_frame_equal(features(prices.iloc[:300]), full.iloc[:300])
print(full[["Close", "MA_25", "RSI_14", "GJR_vol", "ES95_5", "Target"]].tail())
```

The assertion asks whether adding later prices rewrites the first 300 rows. Try adding a centered rolling mean to the function and watch the check fail near the cutoff. Repeat at several cutoffs when testing your own features. A passing check cannot detect information already leaked into a vendor's data.

Each function returns a new frame with the original rows. Use unique columns, a strictly increasing unique index and finite positive `Close` values. Existing output names raise an error. Leave warm-up gaps visible. With default windows, the first trend target requires 100 closes.

| Function | Default output | Interpretation |
| --- | --- | --- |
| `moving_average` | `MA_20` | Mean of 20 closes |
| `exponential_moving_average` | `EMA_20` | Adjusted exponential mean with span 20 |
| `momentum` | `Momentum_10` | Change in price units over 10 intervals |
| `rate_of_change` | `ROC_10` | Same interval, fractional change |
| `bollinger_bands` | `Upper_20`, `Lower_20` | Mean plus or minus two population standard deviations |
| `relative_strength_index` | `RSI_14` | Wilder smoothing with an arithmetic seed |
| `on_balance_volume` | `OBV` | Signed cumulative volume, starts at zero and requires nonnegative `Volume` |
| `realized_volatility` | `RV_21` | Annualized sample deviation of 21 daily log returns |
| `gjr_volatility` | `GJR_vol` | Annualized next-day volatility forecast with fixed parameters |
| `expected_shortfall` | `ES95_5` | Mean fractional loss in the worst 5% of simulated five-day outcomes |
| `trend_target` | `Target` | Long-only weight from the 25/100 trend rule and `GJR_vol` |
| `call_greeks` | `Call`, `Delta`, `Gamma` | European call value and sensitivities, supply `strike` and `days` |
| `parity_gap` | `ParityGap` | Signed residual from matched `Call` and `Put` marks, supply `strike` and `days` |

Annual rates and volatilities are decimals. Option features hold tenor constant across rows, use 252 trading days per year, continuous rates and zero dividends. The parity residual omits bid–ask spreads and borrowing constraints. For executable-side arithmetic see [Musiela's scanner](../MusielaLab/desk.py).

The standalone GJR forecast uses fixed coefficients and decimal returns. [Levy's estimator](../LevyLab/risk.py) fits the first 319 log returns in percentage points by default, then converts its volatility forecast back to annual decimals. Comparing raw variance parameters across the two implementations mixes units.

## Execution conventions

| Engine | When the decision can fill | What happens at the end |
| --- | --- | --- |
| [Daily portfolio](../WilmottLab/paper.py) and its lab copies | Next close, with the old position earning the intervening move | Remaining holdings are marked at the last close |
| [Parity package](../MusielaLab/desk.py) | Next session only if the same side still qualifies within the expiry | Package settles at expiry |
| [Short-call hedge](../BjorkLab/desk.py) | Hedge orders lag one close | Positions settle to cash |
| [Recurrent agent](../trading_bot.py) | Next open after a completed bar | An open position is sold at the final close |

## Recurrent agent

```sh
python -m pip install -r requirements-rl.txt
python -m unittest -v test_trading_bot
python -m jupyterlab Trading_Bot.ipynb
```

Run the [notebook](../Trading_Bot.ipynb) from the root. Compare the price-only and extended inputs to the LSTM actor–critic. Each ensemble averages three policies. Look at the individual seeds and time invested before reading the net return.

The default input combines the synthetic Levy closes with generated opens, ranges and volume. To try a local CSV, set `SOURCE` in the first code cell to its path. Include `Date,Open,High,Low,Close,Volume`. Check the adjustment convention across all price columns. The last observed close has no following open to fill a new instruction.

## Verification and credits

Run `python check.py` at the root to run isolated tests and audit saved notebook execution records. The reinforcement learning tests skip when their dependencies are missing. Inside a book lab, `python verify.py` **rewrites** the saved outputs. Use a clean working copy and inspect the diff. See [Contributing](../CONTRIBUTING.md) for build commands. The wheel contains the indicator module only.

The pandas interface takes inspiration from [Crypto-toolbox](https://github.com/Crypto-toolbox/pandas-technical-indicators). The recurrent experiment draws on [Vishnu Kanduri's Trading Bot](https://github.com/vishnukanduri/Trading-Bot/blob/main/Trading_Bot.ipynb). The implementation here uses PyTorch, Gymnasium and local synthetic inputs. Each [book guide](../README.md#reading-by-book) identifies the corresponding text and maps chapters to original experiments.
