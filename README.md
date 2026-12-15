# fnotes

<!-- portfolio-context -->
**Research track — Applied research.** Financial time-series methods and reproducible learning experiments. [Research index](https://github.com/adityamourya-hub).
<!-- /portfolio-context -->


13 pandas functions, 80 book notebooks and one end-to-end reinforcement learning experiment. The examples run offline with synthetic data and place no orders.

## [Trading bot · A2C with an LSTM](Trading_Bot.ipynb)

Compare a price-only agent with one that also observes low prices, volume, SMA, RSI and OBV. Each agent averages three trained policies. Inspect next-open fills, equity, drawdowns, fee sensitivity and the effect of shifting trades to different dates.

From the repository root in a virtual environment, run

```sh
python3 -m pip install -r requirements-rl.txt
python3 -m jupyterlab Trading_Bot.ipynb
```

Choose **Run All**. The default market combines the synthetic Levy closes with simulated opens, ranges and volume. To supply your own history, change `SOURCE` in the first cell to a CSV path with `Date,Open,High,Low,Close,Volume`. Keep the notebook, [training module](trading_bot.py), [indicators](technical_indicators.py) and [sample](LevyLab/sample.csv) in their repository locations.

The workflow takes inspiration from [Vishnu Kanduri’s notebook](https://github.com/vishnukanduri/Trading-Bot/blob/main/Trading_Bot.ipynb). The original GME CSV is absent from that repository. This implementation uses PyTorch and Gymnasium and makes decisions after each completed bar.

## Quick start

Use Python 3.11+ in a virtual environment. For the standalone [technical_indicators.py](technical_indicators.py) module, install `numpy pandas scipy`. For the five book labs, run `python3 -m pip install -r requirements.txt` from the repository root.

```python
import pandas as pd
import technical_indicators as ti

df = pd.read_csv("LevyLab/sample.csv", parse_dates=["Date"], index_col="Date")
features = (df.pipe(ti.moving_average, 25)
              .pipe(ti.relative_strength_index, 14)
              .pipe(ti.gjr_volatility)
              .pipe(ti.expected_shortfall)
              .pipe(ti.trend_target))
print(features[["Close", "MA_25", "RSI_14", "GJR_vol", "ES95_5", "Target"]].tail())
```

Each function accepts a DataFrame with an increasing unique index and positive `Close`. It returns a new frame, preserving input rows and warm-up gaps. Existing output names raise an error. A target computed at today's close can first fill at the next close under the Levy convention. The standalone module uses fixed coefficients. The Levy bot fits its own training window.

|Function|Added columns with default settings|
|---|---|
|moving_average, exponential_moving_average|MA_20, EMA_20|
|momentum, rate_of_change|Momentum_10 in price units, ROC_10 as a fraction|
|bollinger_bands, relative_strength_index|Upper_20, Lower_20, RSI_14|
|on_balance_volume|OBV starting at zero, requires nonnegative Volume|
|realized_volatility, gjr_volatility|RV_21, GJR_vol as annual decimals|
|expected_shortfall|ES95_5 as a five-day fractional loss under zero-drift lognormal scenarios|
|trend_target|Target between zero and one, requires GJR_vol|
|call_greeks|Call, Delta, Gamma for a supplied strike and trading days to expiry|
|parity_gap|ParityGap using matched Call and Put marks, strike and days|

Option features assume constant tenor across rows, a continuous annual rate and zero dividends. Parity gaps omit spreads and financing frictions. The pandas interface takes inspiration from [Crypto-toolbox](https://github.com/Crypto-toolbox/pandas-technical-indicators). Function coverage and definitions differ.

## Book labs

|Guide|Notebooks|Focus|
|---|---:|---|
|[Wilmott](WilmottLab/)|24|Derivatives, volatility and portfolios|
|[Jäckel](JackelLab/)|17|Monte Carlo and scenario risk|
|[Musiela and Rutkowski](MusielaLab/)|20|Martingale models and option quotes|
|[Levy](LevyLab/)|9|Numerical pricing and [GJR sizing](LevyLab/09_Volatility_sizing_bot.ipynb)|
|[Björk](BjorkLab/)|10|Replication and [delayed delta–gamma hedges](BjorkLab/10_Hedging_bot.ipynb)|

Open a notebook on GitHub or download a lab and open Reader.html locally. Each folder has its own study guide, analysis, source map and Python modules. Start Jupyter from the chosen lab folder so local imports resolve correctly.

## Verification

Run `python3 check.py` at the root to run isolated unit tests and check saved notebook execution records. The bot tests skip when PyTorch or Gymnasium is absent. To recompute book outputs, enter a lab and run `python3 verify.py`. The offline readers are snapshots. The original books are excluded.

## Package installation

The standalone pandas API can be built and installed locally from this repository:

```bash
python3 -m pip install --upgrade build
python3 -m build
python3 -m pip install dist/*.whl
```

The wheel exposes the `technical_indicators` module; it does not include the lab notebooks. This project is for offline study and synthetic-data research and does not place orders or connect to brokers.

## Maintenance

The repository is verified on Python 3.11 and 3.12 in GitHub Actions. See [CONTRIBUTING.md](CONTRIBUTING.md) for environment, test, build, and notebook-update instructions.
