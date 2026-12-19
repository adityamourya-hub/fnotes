<div align="center">

<img src="docs/figures/banner.png" alt="fnotes: five quant-finance classics rebuilt as 81 runnable Python notebooks. Backtests that try to prove themselves wrong." width="100%">

**Classic quantitative-finance textbooks, turned into experiments you can run, break and check with a pencil.**

[![Verify](https://github.com/adityamourya-hub/fnotes/actions/workflows/verify.yml/badge.svg)](https://github.com/adityamourya-hub/fnotes/actions/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg?logo=python&logoColor=white)](pyproject.toml)
[![86 notebooks](https://img.shields.io/badge/notebooks-86%20executed-F37626.svg?logo=jupyter&logoColor=white)](docs/index.md)
[![MCP server](https://img.shields.io/badge/MCP-Claude%20%7C%20ChatGPT-1d2bd8.svg)](fnotes_mcp/README.md)
[![Launch Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/adityamourya-hub/fnotes/main?urlpath=lab)

[Quick start](#quick-start) · [What's inside](#whats-inside) · [All 86 notebooks](docs/index.md) · [MCP server](fnotes_mcp/README.md) · [Six investigations](docs/experiments.md) · [Python guide](docs/developer.md) · [Contributing](CONTRIBUTING.md)

</div>

---

## What is fnotes?

**fnotes is a free, open-source companion to five well-known quantitative-finance textbooks.** Each chapter idea (replication, Monte Carlo, volatility models, hedging, interest-rate models) becomes a short Python experiment that runs in seconds on a laptop.

Most finance notebooks stop at the formula. These keep going until the idea has to **trade**: orders fill at the next bar, fees are charged, cash and inventory must reconcile, and every backtest is tested for look-ahead before its result is believed.

- 📚 **Read the chapter, then run it.** 86 executed Jupyter notebooks, each citing the chapters it covers, plus a chapter-by-chapter map for every book.
- 🔍 **Backtests that try to prove themselves wrong.** Shifted-date placebos, negative controls, fee sweeps and constant-exposure baselines sit next to every headline number.
- ✏️ **Small enough to check by hand.** Toy price paths with numbers you can verify with a pencil, and `assert` statements that fail when they drift.
- 🔒 **Nothing to sign up for.** Synthetic data by default, with no API keys, broker or network access. Bring your own CSV when you're ready.
- 🤖 **Use it from Claude or ChatGPT.** An [MCP server](fnotes_mcp/README.md) exposes the indicators, backtests, option pricing and a simulated paper ledger, and every backtest it returns comes with its checks attached.
- ✅ **Verified on every push.** CI runs the unit tests and audits all 361 saved code cells for errors.

### Who is it for?

| You are… | You'll get |
| --- | --- |
| **A student** reading Wilmott, Björk, Jäckel, Musiela–Rutkowski or Levy | Every abstract result turned into numbers you can change and plot |
| **A trader or quant** evaluating strategies | A way to separate timing, exposure and execution costs before trusting a result |
| **A developer** building trading or pricing software | Repeatable checks for ledgers, feature pipelines, pricing models and backtests |
| **A self-learner** moving into quant finance | A guided path from a one-trade ledger up to HJM and swaption pricing |

---

## Quick start

**Just reading?** Open any notebook on GitHub. Every table and chart is saved with its output. For offline browsing, download a lab's `Reader.html`.

**Run it in your browser, without installing anything:** [![Launch Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/adityamourya-hub/fnotes/main?urlpath=lab)

**Run it locally** (Python 3.11+, macOS or Linux):

```sh
git clone https://github.com/adityamourya-hub/fnotes.git && cd fnotes
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab WilmottLab/19_Validation.ipynb
```

On Windows, activate with `.venv\Scripts\Activate.ps1`. Keep each notebook beside its lab's modules, and use a fresh kernel when you switch labs. The optional [reinforcement-learning experiment](docs/developer.md#recurrent-agent) also needs `requirements-rl.txt` (PyTorch and Gymnasium).

---

## What's inside

Five book labs, one independent study and a lab for AI assistants. Each lab has its own guide, a chapter map and an offline reader.

| Lab | Based on | What you'll work through | Start here |
| --- | --- | --- | --- |
| [**Wilmott**](WilmottLab/README.md)<br><sub>24 notebooks</sub> | Paul Wilmott, *Paul Wilmott on Quantitative Finance*, 2nd ed. | Markets, portfolios, vanilla and exotic options, volatility, jumps, credit, fixed income, finite-difference grids | [Daily paper bot](WilmottLab/00_Paper_Bot.ipynb) |
| [**Jäckel**](JackelLab/README.md)<br><sub>17 notebooks</sub> | Peter Jäckel, *Monte Carlo Methods in Finance* | Random and low-discrepancy generators, variance reduction, copulas, correlation repair, Monte Carlo Greeks | [Tail-loss sizing bot](JackelLab/00_Paper_Bot.ipynb) |
| [**Musiela–Rutkowski**](MusielaLab/README.md)<br><sub>20 notebooks</sub> | Marek Musiela & Marek Rutkowski, *Martingale Methods in Financial Modelling*, 2nd ed. | Replication, change of measure, short-rate, HJM and market models, swaps, cross-currency | [Put–call parity bot](MusielaLab/00_Parity_Bot.ipynb) |
| [**Levy**](LevyLab/README.md)<br><sub>9 notebooks</sub> | George Levy, *Computational Finance* | Pricing interfaces, American exercise, GJR volatility, likelihood diagnostics, factor risk | [Volatility sizing bot](LevyLab/09_Volatility_sizing_bot.ipynb) |
| [**Björk**](BjorkLab/README.md)<br><sub>10 notebooks</sub> | Tomas Björk, *Arbitrage Theory in Continuous Time*, 2nd ed. | State prices, stochastic calculus, optimal control, forward measures, delta–gamma hedging | [Hedging bot](BjorkLab/10_Hedging_bot.ipynb) |
| **RL agent**<br><sub>1 notebook</sub> | Independent study | Recurrent actor–critic (A2C) trading agent with next-open fills | [Trading bot](Trading_Bot.ipynb) |
| [**MCP**](McpLab/README.md)<br><sub>5 notebooks</sub> | fnotes MCP server | Indicators, falsification-first backtests, option pricing and a paper ledger, called by Claude or ChatGPT | [Connect an assistant](McpLab/00_Connect.ipynb) |

Prefer to browse by topic? See [all 86 notebooks by subject](docs/index.md) or [compare parameters and metrics](docs/parameters.md). The repository also ships [13 pandas indicators](technical_indicators.py) as a small installable module.

> The books themselves are **not** included. Every notebook is an original Python experiment that cites the chapters it draws on. Get the books for the theory.

---

## A taste: eleven days in the market

A trading agent lost 6.67% while buy-and-hold lost 10.18%. Did the agent pick good days? It held stock between open and close on just **11 of 248 sessions**.

So I moved those trades to different dates, keeping the same time invested and the same number of fills.

![The original return of −6.67% falls below the median of 239 shifted schedules](docs/figures/timing.png)

The median shifted schedule lost 0.55%. The agent looks good next to a fully invested account and worse next to other ways of spending eleven days in the market.

[Read the experiment](Trading_Bot.ipynb) · [Inspect the simulator](trading_bot.py) · [Check the accounting](test_trading_bot.py)

These overlapping schedules use the full synthetic test period. They help explain a past result. They cannot select tomorrow's trades.

## The first trade: check every number with a pencil

A stock closes at 100, then 200, then 220. At the first close you decide to buy. How much of that move was yours?

Here the order fills at the **next close**. You start with 1,000 and invest half, buying 2.5 units at 200. You sell at 220. At 10 basis points per trade, the two fees come to 1.05.

| Close | What happened | Units held after the close | Account value |
| ---: | --- | ---: | ---: |
| 100 | Queue a 50% allocation | 0 | 1,000.00 |
| 200 | Buy 2.5 units and queue the exit | 2.5 | 999.50 |
| 220 | Sell the position | 0 | 1,048.95 |

The chart's biggest move earned the account nothing. I like to start here because you can check every number with a pencil. [Run the same trade in Python](docs/developer.md#one-trade) or [read the test](JackelLab/test_lab.py).

## Pick a question

Traders can follow a decision from the first signal to the last cash flow. Developers can trace the same decision through a feature, a queued order and a ledger, then write a test that would catch a convincing but impossible return.

| Question | Start with the experiment | Inspect the implementation |
| --- | --- | --- |
| Did the strategy avoid losses by sitting in cash? | [Exposure and controls](WilmottLab/00_Paper_Bot.ipynb) | [Signals and account ledger](WilmottLab/paper.py) |
| Why did a 20% halt allow a larger loss? | [Volatility sizing](LevyLab/09_Volatility_sizing_bot.ipynb) | [Fit and replay](LevyLab/risk.py) |
| Can a different set of simulated shocks change a trade? | [Six ways to size a position](JackelLab/15_Validation.ipynb) | [Scenario generation](JackelLab/mc.py) |
| Would the option discrepancy survive a second quote? | [Put–call parity](MusielaLab/00_Parity_Bot.ipynb) | [Quote filters and settlement](MusielaLab/desk.py) |
| What did a tighter hedge cost? | [Delta and gamma](BjorkLab/10_Hedging_bot.ipynb) | [Funding and hedge ledger](BjorkLab/desk.py) |
| Did the agent pick useful dates? | [Recurrent A2C](Trading_Bot.ipynb) | [Training and next-open fills](trading_bot.py) |

Each notebook opens with its source, selected parameters, a metric to inspect and a developer exercise. The settings describe these experiments only, so calibrate costs, liquidity and risk limits separately for any other market. [Six worked investigations](docs/experiments.md) walk through these questions step by step.

## Two results worth keeping

**A fee changed the exit date.** In one synthetic replay, paying five basis points per trade left the account 1,266 ahead of the fee-free run. Disable the drawdown halt and the ranking reverses. [Reproduce the comparison](docs/experiments.md#1-why-did-paying-fees-leave-more-money).

**A hedge changed the shape of the losses.** Across 29 synthetic short-call cycles, adding a second option to a stock hedge cut the standard deviation of profit and loss from **188 to 80 basis points** of initial spot. The mean fell from **−2 to −11**. Both numbers belong in the answer to "Did the hedge work?" [Open the comparison](BjorkLab/10_Hedging_bot.ipynb).

---

## Repository layout

```text
fnotes/
├── WilmottLab/  JackelLab/  MusielaLab/  LevyLab/  BjorkLab/
│   ├── NN_*.ipynb        # executed notebooks, one experiment each
│   ├── README.md         # lab guide: where to start, data format
│   ├── ANALYSIS.md       # chapter-by-chapter map of the book
│   ├── Reader.html       # offline snapshot of every notebook in the lab
│   ├── models.py …       # pricing models and trading ledgers (paper.py, desk.py)
│   ├── test_lab.py       # unit tests for the lab's modules
│   └── verify.py         # re-execute notebooks and refresh saved outputs
├── Trading_Bot.ipynb, trading_bot.py    # recurrent A2C agent (optional RL deps)
├── McpLab/                              # notebooks that call the MCP server through the protocol
├── fnotes_mcp/                          # MCP server for Claude, ChatGPT and other assistants
├── technical_indicators.py              # 13 pandas indicators (installable)
├── docs/                                # subject index, investigations, Python guide
└── check.py                             # run every test and audit every notebook
```

## Verify it yourself

```sh
python check.py          # all unit tests + audit of 86 notebooks' saved execution
cd WilmottLab && python verify.py 00 19   # re-run selected notebooks (rewrites outputs)
```

## Contributing

Contributions are welcome: a clearer explanation, a new negative control, a bug in a ledger, or a missing chapter. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Good first contributions include:

- adding a hand-checkable example to a notebook that only has a simulated one
- porting an experiment to real market data from a CSV you're allowed to share
- writing a test that catches look-ahead in an indicator
- fixing a typo or an unclear sentence

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) before taking part.

## Disclaimer

fnotes is for **education and research only**. It is not investment advice, and nothing here is a trading signal. Default data are synthetic, the code places no orders, and no result here is evidence of a live trading edge. The project is independent and is **not affiliated with or endorsed by** the authors or publishers of the books it references.

## Acknowledgements

Thanks to the authors whose books these experiments follow: Paul Wilmott, Peter Jäckel, Marek Musiela and Marek Rutkowski, George Levy, and Tomas Björk. The pandas indicator interface takes inspiration from [Crypto-toolbox/pandas-technical-indicators](https://github.com/Crypto-toolbox/pandas-technical-indicators), and the recurrent experiment draws on [Vishnu Kanduri's Trading Bot](https://github.com/vishnukanduri/Trading-Bot).

## Citation and license

If fnotes helps your teaching or research, please cite it with the metadata in [CITATION.cff](CITATION.cff) (GitHub's **Cite this repository** button). Released under the [MIT License](LICENSE) © Aditya Mourya.

<div align="center">

**If fnotes helped you understand a chapter or caught a bug in your own backtest, a ⭐ helps other people find it.**

</div>
