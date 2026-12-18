# Tomas Björk · Arbitrage Theory in Continuous Time (second edition)

[fnotes](../README.md) · [All notebooks by subject](../docs/index.md) · [Python guide](../docs/developer.md)

**[Would you pay for the second hedge?](../docs/experiments.md#5-what-did-the-second-hedge-buy)** Compare the worst cycle with the average cycle. Then use [the cash test](test_lab.py) to account for funding, option marks and transaction costs on each day.

**Start with the [paper simulation](10_Hedging_bot.ipynb)** or read the [chapter analysis](ANALYSIS.md). Download the [reader](Reader.html) to browse offline. All calculations use deterministic synthetic inputs by default. No broker connections.

## Default run

Across 29 synthetic cycles, P&L standard deviation fell from 623 bp of starting spot unhedged to 188 bp with delta and 80 bp with delta plus gamma. Mean P&L fell from −2 bp with delta to −11 bp with both hedges. Lower dispersion came with worse average results on these paths. The option prices are model outputs, so this comparison cannot establish a tradable premium.

## Run locally

From this lab folder with Python 3.11+ and a local Python Jupyter kernel, run the following in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest
python3 -m jupyterlab
```

To rerun and overwrite notebook outputs, use `python3 verify.py`. The reader preserves the original results. To try your own prices change source in the final notebook to a CSV path with Date (YYYY-MM-DD) and Close. Supply at least 211 unique ascending daily rows with finite positive prices. Use consistent split treatment. No dividend events, calendars or missing sessions are inferred.

## Experiments

|Notebook|Chapters|
|---|---|
|[01 Replication and state prices](01_Replication_and_state_prices.ipynb)|1–2, 3|
|[02 Stochastic calculus](02_Stochastic_calculus.ipynb)|4, 5|
|[03 Self financing and Greeks](03_Self_financing_and_Greeks.ipynb)|6, 7, 8–9|
|[04 Martingale valuation](04_Martingale_valuation.ipynb)|10–11, 12|
|[05 Incomplete markets](05_Incomplete_markets.ipynb)|13–14, 15|
|[06 Carry and path dependence](06_Carry_and_path_dependence.ipynb)|16–17, 18|
|[07 Optimal control](07_Optimal_control.ipynb)|19|
|[08 Bond risk](08_Bond_risk.ipynb)|20, 21–22|
|[09 Forward measures](09_Forward_measures.ipynb)|23, 24, 25, 26|
|[10 Hedging bot](10_Hedging_bot.ipynb)|6–12|
