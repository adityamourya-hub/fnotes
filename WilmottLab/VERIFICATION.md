# Verification record

All 24 notebooks executed in separate Python kernels. All 130 code cells have saved execution counts. The delivered files contain 28 embedded figures, no error outputs and no standard-error warnings. The notebooks use seeded inputs. There are no broker connections.

**Environment** · Python 3.14.4, numpy 2.4.3, pandas 3.0.1, scipy 1.17.1, matplotlib 3.10.8, nbformat 5.10.4, nbclient 0.10.4, ipykernel 7.2.0.

All seven notebooks that accept an input file also passed a code replay using [synthetic.csv](synthetic.csv).

The 15 regression tests in [test_lab.py](test_lab.py) passed. These checks cover first-fill timing, prefix invariance, position accounting, gross exposure and fees, stop behavior, short borrow, data rejection and fixture loading, model identities, implied volatility inversion, convergence, hedge settlement, option ledger reconciliation and the chapter index. Passing these tests verifies the examples under their stated assumptions. It does not validate a real-market edge.

| File | Executed cells | Figures |
| --- | ---: | ---: |
| [00_Paper_Bot.ipynb](00_Paper_Bot.ipynb) | 5 | 1 |
| [01_Markets.ipynb](01_Markets.ipynb) | 5 | 1 |
| [02_Vanilla.ipynb](02_Vanilla.ipynb) | 6 | 1 |
| [03_Hedge_Risk.ipynb](03_Hedge_Risk.ipynb) | 4 | 1 |
| [04_Bonds_Trees.ipynb](04_Bonds_Trees.ipynb) | 5 | 1 |
| [05_Portfolios.ipynb](05_Portfolios.ipynb) | 4 | 2 |
| [06_Signals.ipynb](06_Signals.ipynb) | 4 | 1 |
| [07_Exotics.ipynb](07_Exotics.ipynb) | 9 | 1 |
| [08_Fixed_Income.ipynb](08_Fixed_Income.ipynb) | 6 | 1 |
| [09_Curve_Factors.ipynb](09_Curve_Factors.ipynb) | 5 | 1 |
| [10_Credit.ipynb](10_Credit.ipynb) | 7 | 2 |
| [11_Hedge_Costs.ipynb](11_Hedge_Costs.ipynb) | 5 | 1 |
| [12_Volatility.ipynb](12_Volatility.ipynb) | 9 | 1 |
| [13_Jumps.ipynb](13_Jumps.ipynb) | 6 | 2 |
| [14_Allocation.ipynb](14_Allocation.ipynb) | 7 | 2 |
| [15_Rate_Bounds.ipynb](15_Rate_Bounds.ipynb) | 4 | 1 |
| [16_Special_Cases.ipynb](16_Special_Cases.ipynb) | 6 | 1 |
| [17_Grids.ipynb](17_Grids.ipynb) | 5 | 1 |
| [18_Simulation.ipynb](18_Simulation.ipynb) | 6 | 1 |
| [19_Validation.ipynb](19_Validation.ipynb) | 5 | 1 |
| [20_Options_Bot.ipynb](20_Options_Bot.ipynb) | 4 | 2 |
| [21_Chart_Rules.ipynb](21_Chart_Rules.ipynb) | 5 | 1 |
| [22_Forecast_Risk.ipynb](22_Forecast_Risk.ipynb) | 4 | 1 |
| [23_Quote_Scanner.ipynb](23_Quote_Scanner.ipynb) | 4 | 0 |
