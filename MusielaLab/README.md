# Martingale methods for trading and hedging

[fnotes](../README.md) · [All notebooks by subject](../docs/index.md) · [Python guide](../docs/developer.md)

**[How many apparent opportunities survive a second quote?](../docs/experiments.md#4-which-leg-of-the-trade-was-unavailable)** Start with the [negative controls](17_Validation.ipynb). Then follow one conversion through [desk.py](desk.py), from the executable bid and ask to the expiry cash flow.

Marek Musiela and Marek Rutkowski · *Martingale Methods in Financial Modelling* · Second edition, Springer, 2005

**20 executed notebooks · 56 experiments · 76 code cells · 19 figures**

[Open the offline reader](Reader.html) · [Chapter analysis](ANALYSIS.md) · [Section coverage](sections.csv) · [Experiment index](methods.csv)

## Start here

- **Trade a replication discrepancy** — [00](00_Parity_Bot.ipynb) scans European option quotes, confirms the trade on the next observation and settles the package. [17](17_Validation.ipynb) removes the artificial discrepancies and tests stale data, costs, borrowing and timing.
- **Replay a hedge** — [16](16_Delta_Bot.ipynb) records stock orders, funding, cash and terminal exercise for one written call at a time. Compare hedge bands and assumed volatilities. This simulation is independent of the parity bot.
- **Study the methods** — 01–08 cover spot, futures, currency, exercise and volatility. 09–14 cover rates and cross-currency instruments. 15 covers both appendices. 18 and 19 supply additional analytical examples.

These are original implementations with illustrative inputs. No credentials, brokerage account or live orders are involved. The printed scan has omissions detailed in [the source audit](ANALYSIS.md).

## Run locally

Keep the directory together. Open a terminal in this folder on macOS or Linux. If your Python environment already includes the dependencies, select it directly in a notebook editor. Otherwise run these commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 00_Parity_Bot.ipynb
```

Run each notebook from its first cell. The delivered notebooks already contain their results. The HTML reader is a snapshot. It does not update when code is edited. Installation may require internet access. The notebook examples run offline.

## Quote input

In 00 and 16, leave FILE at None for synthetic data or use a path such as `"quotes.csv"`. The included [sample](quotes.csv) spans 504 observations in 24 nonoverlapping blocks. Supply a single underlying, European style, no dividends, one share per option, and synchronous quotes. A daily close file without option and borrow inputs cannot support these tests.

| Columns | Meaning |
| --- | --- |
| day, expiry | Integer session counters. One row per session through expiry, at least three observations per block. The rate clock uses 252 sessions per year. |
| strike, rate | Positive strike and continuously compounded annual rate in decimals. Fixed within a contract. |
| bid, ask | Stock market. Its expiry midpoint serves as the settlement price. |
| cb, ca | Call bid and ask at the same strike and expiry. |
| pb, pa | Put bid and ask. Use the same pricing and split basis for every leg. |
| age_ms | Maximum age in milliseconds across the snapshot. Default eligibility requires no more than 100. |
| borrow_ok | 1 when short stock is available and 0 otherwise. |

The parser rejects crossed quotes, duplicate sessions, missing rows inside a contract, varying terms and nonfinite data. It cannot validate vendor timestamps, locate quality or corporate actions. Use complete contract histories. The paper replay assumes all relevant legs fill simultaneously at displayed prices with no depth constraint. The separate hedge replay needs a fresh opening and settlement. A stale intermediate quote cancels that stock trade.

## Execution assumptions

A conversion buys stock and put, writes a call and borrows the present value of strike. A reversal takes all opposite legs. Financing is symmetric except for the reversal borrow reserve, modeled as 1.5% annually on initial ask times remaining years, deducted upfront. The package fee is 0.03 and the minimum additional residual is 0.04 per unit. Filled positions are held to expiry. No partial fills, stock recalls, margin, taxes, legging losses, early assignment or counterparty failure are modeled. For context on financing, dividends and exercise, see the [Options Industry Council’s parity discussion](https://www.optionseducation.org/advancedconcepts/put-call-parity).

The hedge lab sells at the second observation’s bid and trades stock against the spread with an additional 2 bp charge. Position updates use the previous observation. Account cash earns or pays the stated rate. It does not charge option commissions. Terminal cash per unit is not a portfolio return. Both examples need instrument-specific changes before using any other market convention.

## Directory

| Lab | Question | Source |
| --- | --- | --- |
| 00 | [Run a put–call parity paper bot](00_Parity_Bot.ipynb) | Applied trading |
| 01 | [Reconcile state prices and replication](01_Replication.ipynb) | Chapter 1 · PDF 11–27 · print 3–34 |
| 02 | [Build a discrete martingale market](02_Discrete.ipynb) | Chapter 2 · PDF 27–50 · print 35–82 |
| 03 | [Match the price model to the quote](03_Benchmarks.ipynb) | Chapter 3 · PDF 50–81 · print 83–146 |
| 04 | [Separate currency conversion and quanto effects](04_Foreign_Assets.ipynb) | Chapter 4 · PDF 81–93 · print 147–170 |
| 05 | [Find the early exercise boundary](05_American.ipynb) | Chapter 5 · PDF 93–104 · print 171–192 |
| 06 | [Account for path and decision features](06_Exotics.ipynb) | Chapter 6 · PDF 104–116 · print 193–216 |
| 07 | [Distinguish implied, local and stochastic volatility](07_Volatility.ipynb) | Chapter 7 · PDF 116–147 · print 217–278 |
| 08 | [Test a numeraire and an incomplete hedge](08_Measures.ipynb) | Chapter 8 · PDF 147–163 · print 279–311 |
| 09 | [Reconstruct a curve and change the pricing measure](09_Rates.ipynb) | Chapter 9 · PDF 165–181 · print 315–346 |
| 10 | [Test affine short-rate models](10_Short_Rates.ipynb) | Chapter 10 · PDF 181–198 · print 347–380 |
| 11 | [Build a Gaussian forward-rate experiment](11_HJM.ipynb) | Chapter 11 · PDF 198–223 · print 381–430 |
| 12 | [Price a cap and simulate two forwards](12_Market_Rates.ipynb) | Chapter 12 · PDF 223–245 · print 431–474 |
| 13 | [Change to the swap annuity numeraire](13_Swaps.ipynb) | Chapter 13 · PDF 245–271 · print 475–526 |
| 14 | [Value cross-currency exposures consistently](14_Cross_Currency.ipynb) | Chapter 14 · PDF 271–289 · print 527–561 |
| 15 | [Check conditional expectation and stochastic calculus](15_Appendices.ipynb) | Appendices A and B · PDF 291–299 · print 565–581 |
| 16 | [Replay a short-call delta hedge](16_Delta_Bot.ipynb) | Applied trading |
| 17 | [Try to falsify the paper signals](17_Validation.ipynb) | Implementation audit |
| 18 | [Test continuous-state and hedge approximations](18_Extensions.ipynb) | Supplement · Chapters 2, 4–7 |
| 19 | [Cross-check rates under alternative models](19_Rate_Extensions.ipynb) | Supplement · Chapters 9–13 |

## Implementation and testing

[desk.py](desk.py) contains the simulated quotes, parser, parity scanner, order logic and delta hedge. [models.py](models.py) and [labview.py](labview.py) use the pricing and plotting helpers developed for the earlier Wilmott lab. All dependencies on those local helpers are bundled. The earlier projects are unchanged.

The saved run used Python 3.14 and isolated Jupyter kernels. All 20 notebooks executed with no error or warning outputs. Both bot notebooks also passed a CSV replay. Nine regression tests cover inputs, settlement, pricing identities, fees, future-data isolation, stale observations, early exercise and account reconciliation. Run `python -m unittest -v test_lab` to repeat the tests. Use `python verify.py` to execute all notebooks and replace saved outputs, or `python verify.py 00 16 17` for the two desks and controls.
