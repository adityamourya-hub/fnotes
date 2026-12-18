# Monte Carlo trading lab

[fnotes](../README.md) · [All notebooks by subject](../docs/index.md) · [Python guide](../docs/developer.md)

**[Can a simulation change the date you stop trading?](../docs/experiments.md#3-can-the-random-numbers-change-the-exit)** Hold the trend rule fixed. Follow a change in the estimated tail loss through [mc.py](mc.py) to the first day two accounts disagree about staying invested.

Peter Jäckel · *Monte Carlo Methods in Finance* · Wiley, 2002

**17 executed notebooks · 56 Python cells · 14 figures · 7 regression tests**

[Start the bot](00_Paper_Bot.ipynb) · [Inspect results offline](Reader.html) · [Chapter analysis](ANALYSIS.md) · [Method index](methods.csv)

## Run locally

Open this folder as the working directory. Keep the Python files and notebooks together. The saved results are visible without rerunning the code. To create a fresh environment on macOS or Linux, use the following commands inside the folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 00_Paper_Bot.ipynb
```

Run all cells from the top. The notebooks are independent. No network, broker credentials or account connection is needed after installation. The captured reader is a static snapshot of the delivered run.

## Research routes

- **Paper portfolio** — 00 then 15. Compare six scenario methods, inspect fees and shocks, and verify that removing future prices preserves earlier trades.
- **Options** — 02, 10, 11 then 16. Measure pricing noise, reduce it, calculate sensitivities and evaluate a hypothetical barrier quote. The last example assumes alternative dealer prices for a single contract.
- **Rates** — 03, 04, 06, 12 then 13. Start with the dynamics and correlation factors. Compare two stopping methods in terminal bond units.
- **Simulation quality** — 01, 05, 07, 08, 09 and 14. Check the random streams, dependence, projections, tails, interpolation and performance.

## Data and fills

In 00 or 15 replace the FILE setting with a local CSV path such as `"synthetic.csv"`. Supply at least 320 daily rows with columns Date and Close. Use ISO dates in strictly increasing order and positive finite consistently adjusted prices. The fixture uses invented weekday observations. Check missing sessions and corporate actions independently. It is the same synthetic market as the companion Wilmott project to allow comparisons. The evaluation start and trading rules differ.

The paper account starts at 100,000 with zero cash yield. There are 126 observations before the replay. The trend rule compares 15 and 60 closes. The model uses 63 trailing log returns and 2,048 scenarios. It averages the worst 103 simulated five-day losses, floors the estimate at 0.1% for sizing, and divides a 2.5% budget by that estimate. Gross allocation is capped at 80%. After a 20% drawdown the system queues an exit and stays flat. The holding can still lose money before the next fill.

Orders use the following close and fractional units. The prior position earns the move into that close. Each trade costs 5 bp of traded notional by default. The last position is marked without a final sale. Turnover sums absolute traded value relative to pre-trade equity. Reported volatility and zero-rate Sharpe use 252 sessions annually. This setup omits exchange calendars, taxes, partial fills, volume constraints, actual financing and market impact.

## Notebook directory

| Number | Experiment | Source |
| --- | --- | --- |
| 00 | [A Monte Carlo position-sizing bot](00_Paper_Bot.ipynb) | Applied research  ·  original strategy |
| 01 | [Design a repeatable numerical experiment](01_Experiment.ipynb) | Ch. 1  ·  PDF 17–20  ·  print 1–4 |
| 02 | [Quantify error before accepting a quote](02_Error.ipynb) | Ch. 2  ·  PDF 21–38  ·  print 5–22 |
| 03 | [Choose a law for the underlying](03_Dynamics.ipynb) | Ch. 3  ·  PDF 39–46  ·  print 23–30 |
| 04 | [Test discretization and spurious paths](04_Time_Steps.ipynb) | Ch. 4  ·  PDF 47–55  ·  print 31–39 |
| 05 | [Stress joint losses with copulas](05_Copulas.ipynb) | Ch. 5  ·  PDF 56–72  ·  print 41–57 |
| 06 | [Repair a stressed correlation matrix](06_Correlation.ipynb) | Ch. 6  ·  PDF 73–80  ·  print 59–66 |
| 07 | [Audit random-number streams](07_Generators.ipynb) | Ch. 7  ·  PDF 81–89  ·  print 67–75 |
| 08 | [Compare random and low-discrepancy designs](08_Discrepancy.ipynb) | Ch. 8  ·  PDF 90–110  ·  print 77–97 |
| 09 | [Generate nonuniform and rare outcomes](09_Variates.ipynb) | Ch. 9  ·  PDF 111–122  ·  print 99–110 |
| 10 | [Reduce noise in path-dependent prices](10_Variance.ipynb) | Ch. 10  ·  PDF 123–150  ·  print 111–138 |
| 11 | [Estimate hedge ratios around a barrier](11_Greeks.ipynb) | Ch. 11  ·  PDF 151–169  ·  print 139–157 |
| 12 | [Train a Bermudan exercise rule](12_Swaptions.ipynb) | Ch. 12  ·  PDF 170–193  ·  print 159–182 |
| 13 | [Benchmark early exercise on a branching tree](13_Tree.ipynb) | Ch. 13  ·  PDF 194–211  ·  print 183–200 |
| 14 | [Control interpolation, stability and runtime](14_Engineering.ipynb) | Ch. 14  ·  PDF 212–222  ·  print 201–211 |
| 15 | [Stress the bot and check its timing](15_Validation.ipynb) | Applied research  ·  original strategy |
| 16 | [Screen and settle simulated option purchases](16_Quote_Bot.ipynb) | Applied research  ·  original strategy |

## Reproducibility and scope

[mc.py](mc.py) implements scenario creation, Brownian paths, risk sizing and conditional barrier valuation. [paper.py](paper.py) and [labview.py](labview.py) are local copies of the earlier Wilmott simulation and plotting helpers. This folder runs independently. Other strategies defined in that shared helper are outside this collection. In particular, the trend signal, costs and risk caps are original design choices.

All notebooks were executed with Python 3.14. The two CSV-enabled notebooks also passed a file-based replay. Run `python -m unittest -v test_lab` to check covariance, sampling, pricing, data loading, account reconciliation, timing and stop behavior. Run `python verify.py` to replace notebook outputs after a fresh execution, or `python verify.py 00 15` for selected notebooks.

For the modern scrambled Sobol implementation, the lab uses complete power-of-two batches in accordance with the [SciPy Sobol documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.qmc.Sobol.html). The source book’s older generator conventions differ. No original CD software or historical dealer quotes were provided.
