# Wilmott quantitative finance lab

[fnotes](../README.md) · [All notebooks by subject](../docs/index.md) · [Python guide](../docs/developer.md)

**[How much of the drawdown came from exposure?](../docs/experiments.md#2-what-did-the-strategy-avoid)** Compare the vote with a constant allocation. In [paper.py](paper.py), check which units earned each move and whether the fees reconcile.

**24 executed Jupyter notebooks · 83 chapter experiments · 28 figures**

Start with [the daily bot](00_Paper_Bot.ipynb) or [the options bot](20_Options_Bot.ipynb). To browse the saved results without Python, open [the offline reader](Reader.html). For the full chapter analysis, see [the reading guide](ANALYSIS.md).

The notebooks use original Python examples based on Paul Wilmott’s *Paul Wilmott on Quantitative Finance*, second edition, Wiley, 2006. Every numbered chapter has a worked experiment, a purpose in a trading or valuation workflow, a page reference and a limitation. Appendix A has a numerical check. The [section index](sections.csv) points from 1,259 source headings to the corresponding parent notebook. It is a navigation aid. Coverage is representative within each chapter. The collection does not port every formula, exercise, product variant or Visual Basic listing.

## First run

Open the folder in a notebook-capable editor and select a Python environment with the dependencies in [requirements.txt](requirements.txt). Alternatively, in a terminal opened inside this folder on macOS or Linux, run the following.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab 00_Paper_Bot.ipynb
```

Select **Run All**. Each notebook starts from a fresh session and imports the adjacent Python modules. Keep the folder together. The saved charts and tables are visible before execution. Package installation can require internet access. Running the examples uses no network or broker credentials. For a command-line check use `python -m unittest -v test_lab`. Use `python verify.py` to execute all notebooks and replace their saved outputs, or `python verify.py 00 19` for a subset. The standalone HTML captures the delivered run.

## Data

Leave `FILE = None` for generated inputs or supply the path of a local CSV. [synthetic.csv](synthetic.csv) is a complete schema example. Dates are weekday labels on invented observations. They do not represent exchange sessions. Use a single adjustment basis, a common calendar and a single currency. The reader rejects duplicate or unsorted dates, nonpositive prices and nonfinite marks. It cannot detect omitted sessions or hindsight in vendor adjustments.

| Notebook | Required columns | Minimum observations |
| --- | --- | ---: |
| 00, 06 | Date, Close | 320 |
| 05 | Date, Close, Peer, Defensive | 320 |
| 19 | Date, Close | 502 |
| 20 | Date, Close, IV | 320 |
| 21 | Date, Open, High, Low, Close, Volume | 320 |
| 22 | Date, High, Low, Close | 320 |

Use YYYY-MM-DD dates, numeric prices and annual volatility as a decimal. For example, 0.24 means 24%. Prices for cash strategies should reflect a consistent total-return convention. In 20, use a split-consistent underlying and matched IVs. The zero-dividend assumption and simplified quote model remain. The price generator ties Peer to Close through a mean-reverting log spread by construction. The Defensive instrument also has synthetic dependence. Neither is a suggested ticker.

## Decision and execution

1. **Observe** the close, update rolling statistics and form a target weight. Earlier decisions must remain unchanged if later observations are removed.
2. **Size** by the smallest active limit. In 00, the volatility target is 12%, the historical daily 95% loss budget is 1.8%, and a 30% gap gets a 15% loss budget. The last rule alone caps long exposure at 50%.
3. **Fill** at the next available close using fractional units and target weights based on pre-fee equity. The old position earns the move into that close. A one-way 5 bp charge applies to traded notional. Cash earns zero in the daily engine. Gross exposure is capped at the rebalance. A 20% drawdown requests a next-close exit and prevents new positions. Gaps can exceed that threshold.
4. **Audit** the ledger. Units times price plus cash must equal equity. Stock borrowing for the spread example costs 3% annualized on the prior short market value. Holdings at the final close are marked without an automatic sale. Turnover sums absolute traded notional divided by pre-trade wealth. Sharpe uses a zero reference rate and 252 sessions per year. It is undefined for a flat book.
5. **Stress** the same rule in 19. Repeating experiments on the same test period makes that period part of development. Set aside independent future data for any further evaluation.

The defaults are examples chosen for research. The daily engine assumes an idealized percentage order filled at the next close. It omits volume limits, partial fills, market impact, taxes, exact borrow recalls and exchange-specific fees. The separate model hedge experiments in 03 and 11 rebalance at each simulated observation. Notebook 20 uses lagged hedge orders, option premium financing and scheduled settlement. Neither engine routes live orders. Historical market performance has not been established.

## Notebook directory

| Notebook | Chapters | Question or experiment |
| --- | --- | --- |
| [00 Paper Bot](00_Paper_Bot.ipynb) | 17–20, 44, 48 | Run a daily paper trading bot |
| [01 Markets](01_Markets.ipynb) | 1–4 | Carry, payoff engineering and random walks |
| [02 Vanilla](02_Vanilla.ipynb) | 5–9 | Price, invert and test European and American options |
| [03 Hedge Risk](03_Hedge_Risk.ipynb) | 10–12 | Exit risk, dependence and volatility bets |
| [04 Bonds Trees](04_Bonds_Trees.ipynb) | 13–16 | Duration, swap curves and distribution checks |
| [05 Portfolios](05_Portfolios.ipynb) | 17–19 | Size bets and run two portfolio bots |
| [06 Signals](06_Signals.ipynb) | 20–21 | Compare directional rules and a market-making game |
| [07 Exotics](07_Exotics.ipynb) | 22–29 | Build a path-dependent payoff engine |
| [08 Fixed Income](08_Fixed_Income.ipynb) | 30–34 | Model the curve and embedded optionality |
| [09 Curve Factors](09_Curve_Factors.ipynb) | 35–38 | Estimate rate factors and process resets |
| [10 Credit](10_Credit.ipynb) | 39–44 | Default, migration and crash protection |
| [11 Hedge Costs](11_Hedge_Costs.ipynb) | 45–48 | Trade off hedge error against cost |
| [12 Volatility](12_Volatility.ipynb) | 49–56 | Forecast volatility and stress model choice |
| [13 Jumps](13_Jumps.ipynb) | 57–61 | Jumps, speculative value and static hedges |
| [14 Allocation](14_Allocation.ipynb) | 62–67 | Choose a position under utility and crash risk |
| [15 Rate Bounds](15_Rate_Bounds.ipynb) | 68–70 | Bound rate risk without assigning probabilities |
| [16 Special Cases](16_Special_Cases.ipynb) | 71–75 | Inflation, energy and decisions outside a trading book |
| [17 Grids](17_Grids.ipynb) | 76–79 | Test finite-difference pricing engines |
| [18 Simulation](18_Simulation.ipynb) | 80–83, A | Compare simulation, integration and optimal stopping |
| [19 Validation](19_Validation.ipynb) | 16–20, 44, 47–48, 53 | Audit execution and test robustness |
| [20 Options Bot](20_Options_Bot.ipynb) | 7, 12, 47–49, 53, 59 | Run a volatility entry and delta-hedging bot |
| [21 Chart Rules](21_Chart_Rules.ipynb) | 20 | Turn chart descriptions into mechanical tests |
| [22 Forecast Risk](22_Forecast_Risk.ipynb) | 18–19, 42, 49 | Compare volatility models as position controls |
| [23 Quote Scanner](23_Quote_Scanner.ipynb) | 1–2, 5, 8, 17 | Scan two-sided quotes for parity violations |

## Code and audit trail

- [paper.py](paper.py) implements the data loader, synthetic market, indicators, exposure sizing, long-only and spread ledgers, portfolio optimization and performance measures.
- [models.py](models.py) contains European pricing, delta, implied volatility inversion, a binomial tree, paths, hedging, finite differences and least-squares exercise.
- [volbot.py](volbot.py) runs non-overlapping straddles and records individual stock trades, cash movements and settlement.
- [labview.py](labview.py) renders the figures. [test_lab.py](test_lab.py) checks financial identities, timing, malformed data, stops, costs and accounting. [Verification](VERIFICATION.md) records the delivered run.
- [chapters.csv](chapters.csv) and [sections.csv](sections.csv) give one-based PDF locations. Import the section column as text to preserve identifiers such as 20.2.10.

## Interpretation and references

The book provides the theory and the source locations. The trading thresholds, simplified markets and engineering choices are original experiments. The Options Industry Council describes how changing inputs affect [option prices](https://www.optionseducation.org/optionsoverview/options-pricing) and why [delta estimates change with the market](https://www.optionseducation.org/news/march-office-hours-faqs-option-pricing-greeks-and-market-dynamics). For context on the move from value at risk to stressed expected shortfall, see the BIS [market risk framework overview](https://www.bis.org/publications/fsi-summary-revised-market-risk-framework-executive-summary). The risk examples here are educational calculations.
