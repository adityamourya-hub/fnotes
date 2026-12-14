# George Levy · Computational Finance — Numerical Methods for Pricing Financial Instruments (2004)

**Start with the [paper bot](09_Volatility_sizing_bot.ipynb)** or read the [chapter analysis](ANALYSIS.md). The downloadable Reader.html opens offline. All calculations use deterministic synthetic inputs by default. No broker connections.

## Default run

All four simulated portfolios triggered the drawdown halt. From 100,000, GJR finished at 81,397 after 482 of fees, below the trend control at 81,726. The volatility rule did not prevent a large loss. The stop acts on the following close and cannot guarantee a loss ceiling. Compare the fee sweep before attributing differences to volatility forecasting.

## Run locally

From this lab folder with Python 3.11+ and a local Python Jupyter kernel, run the following in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest
python3 verify.py
python3 -m jupyterlab
```

The verification command reruns and overwrites notebook outputs. The reader preserves the original results. To try your own prices change source in the final notebook to a CSV path with Date (YYYY-MM-DD) and Close. Supply at least 420 unique ascending daily rows with finite positive prices. Use consistent split treatment. No dividend events, calendars or missing sessions are inferred.

## Experiments

|Notebook|Chapters|
|---|---|
|[01 Pricing interfaces](01_Pricing_interfaces.ipynb)|1–4, 5, 6–7|
|[02 Diffusion and valuation](02_Diffusion_and_valuation.ipynb)|8, 9|
|[03 American exercise](03_American_exercise.ipynb)|10|
|[04 Simulation and baskets](04_Simulation_and_baskets.ipynb)|11, 12|
|[05 Data quality](05_Data_quality.ipynb)|13, 14|
|[06 Variance dynamics](06_Variance_dynamics.ipynb)|15, 16, 17|
|[07 Likelihood and diagnostics](07_Likelihood_and_diagnostics.ipynb)|18, 19, 20–21, 22|
|[08 Factor risk](08_Factor_risk.ipynb)|23|
|[09 Volatility sizing bot](09_Volatility_sizing_bot.ipynb)|14–23|
