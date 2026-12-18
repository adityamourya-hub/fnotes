# fnotes · Quantitative finance in Python

**81 experiments** across five books and one independent reinforcement learning study. Written by [Aditya Mourya](https://github.com/adityamourya-hub).

[Compare all 81 experiments](docs/parameters.md) · [Browse by subject](docs/index.md) · [Run the Python examples](docs/developer.md) · [Book guides](#reading-by-book)

## Eleven days in the market

A trading agent lost 6.67% while buy-and-hold lost 10.18%. I wanted to know whether the agent had picked good days. It held stock between open and close on just **11 of 248 sessions**.

So I moved those trades to different dates, keeping the same time invested and number of fills.

![The original return of −6.67% falls below the median of 239 shifted schedules](docs/figures/timing.png)

The median shifted schedule lost 0.55%. The original result looks better against a fully invested account and worse against other ways of spending eleven days in the market.

[Read the experiment](Trading_Bot.ipynb) · [Inspect the simulator](trading_bot.py) · [Check the accounting](test_trading_bot.py)

These overlapping schedules use the full synthetic test period. They help explain a past result. They cannot select tomorrow’s trades.

## Where to begin

| If you trade | If you build trading software |
| --- | --- |
| Start with [six investigations](docs/experiments.md). Trace a change in fees through a drawdown halt, compare hedges and find the quotes that disappear before execution. | Start with [one trade](docs/developer.md#one-trade). Reconcile cash and inventory, check for future data and compare a numerical price with a known answer. |
| **Take away** a way to separate timing, exposure and execution costs when evaluating a strategy. | **Take away** a set of repeatable checks for pricing models, feature pipelines and backtests. |

Each notebook opens with its source, selected parameters, a metric to inspect and a developer exercise. The settings describe these experiments. Calibrate costs, liquidity and risk limits separately for any other market.

## The first trade

A stock closes at 100, then 200, then 220. At the first close, you decide to buy. How much of that move was yours?

In this replay the order fills at the **next close**. You start with 1,000 and invest half, buying 2.5 units at 200. You sell at 220. At 10 basis points per trade, the two fees come to 1.05.

| Close | What happened | Units held after the close | Account value |
| ---: | --- | ---: | ---: |
| 100 | Queue a 50% allocation | 0 | 1,000.00 |
| 200 | Buy 2.5 units and queue the exit | 2.5 | 999.50 |
| 220 | Sell the position | 0 | 1,048.95 |

The chart's largest move earned the account nothing. I like to start here because you can check every number with a pencil. [Run the same trade in Python](docs/developer.md#one-trade) or [read the test](JackelLab/test_lab.py).

## Choose a question

**For traders** · Follow a decision from the first signal to the last cash flow. See where exposure, timing and costs change the explanation for a result.

**For developers** · Trace the same decision through a feature, a queued order and a ledger. Then write a test that would catch a convincing but impossible return.

| Question | Start with the experiment | Inspect the implementation |
| --- | --- | --- |
| Did the strategy avoid losses by sitting in cash? | [Exposure and controls](WilmottLab/00_Paper_Bot.ipynb) | [Signals and account ledger](WilmottLab/paper.py) |
| Why did a 20% halt allow a larger loss? | [Volatility sizing](LevyLab/09_Volatility_sizing_bot.ipynb) | [Fit and replay](LevyLab/risk.py) |
| Can a different set of simulated shocks change a trade? | [Six ways to size a position](JackelLab/15_Validation.ipynb) | [Scenario generation](JackelLab/mc.py) |
| Would the option discrepancy survive a second quote? | [Put–call parity](MusielaLab/00_Parity_Bot.ipynb) | [Quote filters and settlement](MusielaLab/desk.py) |
| What did a tighter hedge cost? | [Delta and gamma](BjorkLab/10_Hedging_bot.ipynb) | [Funding and hedge ledger](BjorkLab/desk.py) |
| Did the agent pick useful dates? | [Recurrent A2C](Trading_Bot.ipynb) | [Training and next-open fills](trading_bot.py) |

[Six worked investigations](docs/experiments.md) · [All 81 notebooks by subject](docs/index.md) · [Python guide and 13 indicators](docs/developer.md)

## Two results worth keeping

**A fee changed the exit date.** In one synthetic replay, paying five basis points per trade left the account 1,266 ahead of the fee-free run. Disable the drawdown halt and the ranking reverses. [Reproduce the comparison](docs/experiments.md#1-why-did-paying-fees-leave-more-money).

**A hedge changed the shape of the losses.** Across 29 synthetic short-call cycles, adding a second option to a stock hedge cut the standard deviation of profit and loss from **188 to 80 basis points** of initial spot. The mean fell from **−2 to −11**. Both numbers belong in the answer to “Did the hedge work?”

[Open the comparison](BjorkLab/10_Hedging_bot.ipynb) and look at the zero option spread run before deciding how much of the difference to blame on fees.

## Read or run

Open any notebook on GitHub to read its saved outputs. For offline reading, download the repository and open a lab's `Reader.html` locally. Each reader is a snapshot of the book experiments.

To run the book labs from the repository root on macOS or Linux with Python 3.11 or newer, use

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab WilmottLab/19_Validation.ipynb
```

Keep each notebook beside its local modules. For the separate [reinforcement learning setup](docs/developer.md#recurrent-agent), install the optional dependencies. [Verification and contributing](CONTRIBUTING.md) covers tests, package builds and refreshing saved outputs.

## Reading by book

| Study guide | Notebooks | Notes |
| --- | ---: | --- |
| [Paul Wilmott](WilmottLab/README.md) | 24 | [Markets, portfolios and derivatives](WilmottLab/ANALYSIS.md) |
| [Peter Jäckel](JackelLab/README.md) | 17 | [Monte Carlo methods and numerical error](JackelLab/ANALYSIS.md) |
| [Musiela and Rutkowski](MusielaLab/README.md) | 20 | [Replication, martingales and rates](MusielaLab/ANALYSIS.md) |
| [George Levy](LevyLab/README.md) | 9 | [Numerical pricing and volatility estimation](LevyLab/ANALYSIS.md) |
| [Tomas Björk](BjorkLab/README.md) | 10 | [State prices, control and hedging](BjorkLab/ANALYSIS.md) |

The books are reading references and are excluded from the repository. The default data are synthetic. These offline exercises place no orders and provide no evidence of a live trading edge.
