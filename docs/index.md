[Compare parameters, metrics and exercises](parameters.md) · [Home](../README.md) / Notebook index · [Investigations](experiments.md) · [Python guide](developer.md)

# 86 notebooks by subject

Each notebook appears once below. The numbers refer to the original lab order. You can read the saved tables and figures directly on GitHub.

- [Execution and signals](#execution-and-signals) · 6
- [Allocation and drawdown](#allocation-and-drawdown) · 7
- [Volatility and dependence](#volatility-and-dependence) · 10
- [Pricing and replication](#pricing-and-replication) · 13
- [Quotes and hedging](#quotes-and-hedging) · 10
- [Simulation and numerical error](#simulation-and-numerical-error) · 12
- [Exercise and path dependence](#exercise-and-path-dependence) · 9
- [Rates and currencies](#rates-and-currencies) · 14
- [Research tools for AI assistants](#research-tools-for-ai-assistants) · 5

## Execution and signals

Which return belongs to the position? Follow the fill before reading performance.

| Lab | Experiment |
| --- | --- |
| Wilmott 19 | [Audit execution and test robustness](../WilmottLab/19_Validation.ipynb) |
| Levy 05 | [Detect missing observations and stale prices](../LevyLab/05_Data_quality.ipynb) |
| Wilmott 00 | [Replay a daily portfolio with exposure limits](../WilmottLab/00_Paper_Bot.ipynb) |
| Wilmott 06 | [Compare directional rules and a market-making game](../WilmottLab/06_Signals.ipynb) |
| Wilmott 21 | [Turn chart descriptions into mechanical tests](../WilmottLab/21_Chart_Rules.ipynb) |
| A2C | [Can indicators improve an actor–critic policy?](../Trading_Bot.ipynb) |

## Allocation and drawdown

Separate the rule that chooses direction from the rule that sets size.

| Lab | Experiment |
| --- | --- |
| Wilmott 05 | [Compare bet sizing and multi-asset portfolios](../WilmottLab/05_Portfolios.ipynb) |
| Wilmott 14 | [Choose a position under utility and crash risk](../WilmottLab/14_Allocation.ipynb) |
| Björk 07 | [Add a trading penalty to a control problem](../BjorkLab/07_Optimal_control.ipynb) |
| Jäckel 00 | [Size a position from simulated tail losses](../JackelLab/00_Paper_Bot.ipynb) |
| Jäckel 15 | [Stress position sizing and check the timing](../JackelLab/15_Validation.ipynb) |
| Wilmott 22 | [Compare volatility models as position controls](../WilmottLab/22_Forecast_Risk.ipynb) |
| Levy 09 | [Size a trend position and trace the drawdown halt](../LevyLab/09_Volatility_sizing_bot.ipynb) |

## Volatility and dependence

Change one assumption about shocks, persistence or correlation. Watch which risk estimate moves first.

| Lab | Experiment |
| --- | --- |
| Levy 06 | [Measure persistence and asymmetric variance updates](../LevyLab/06_Variance_dynamics.ipynb) |
| Levy 07 | [Fit a volatility model and check the likelihood gradient](../LevyLab/07_Likelihood_and_diagnostics.ipynb) |
| Wilmott 12 | [Forecast volatility and stress model choice](../WilmottLab/12_Volatility.ipynb) |
| Musiela & Rutkowski 07 | [Distinguish implied, local and stochastic volatility](../MusielaLab/07_Volatility.ipynb) |
| Jäckel 05 | [Stress joint losses with copulas](../JackelLab/05_Copulas.ipynb) |
| Jäckel 06 | [Repair a stressed correlation matrix](../JackelLab/06_Correlation.ipynb) |
| Levy 08 | [Rotate factor forecasts back to asset covariance](../LevyLab/08_Factor_risk.ipynb) |
| Wilmott 03 | [Exit risk, dependence and volatility bets](../WilmottLab/03_Hedge_Risk.ipynb) |
| Wilmott 13 | [Jumps, speculative value and static hedges](../WilmottLab/13_Jumps.ipynb) |
| Wilmott 10 | [Default, migration and crash protection](../WilmottLab/10_Credit.ipynb) |

## Pricing and replication

Start with a payoff you can reproduce state by state. Then add uncertainty that the available instruments cannot remove.

| Lab | Experiment |
| --- | --- |
| Wilmott 01 | [Carry, payoff engineering and random walks](../WilmottLab/01_Markets.ipynb) |
| Björk 01 | [Replicate a payoff in two states](../BjorkLab/01_Replication_and_state_prices.ipynb) |
| Musiela & Rutkowski 01 | [Reconcile state prices and replication](../MusielaLab/01_Replication.ipynb) |
| Musiela & Rutkowski 02 | [Build a discrete martingale market](../MusielaLab/02_Discrete.ipynb) |
| Musiela & Rutkowski 15 | [Check conditional expectation and stochastic calculus](../MusielaLab/15_Appendices.ipynb) |
| Björk 02 | [Check stochastic sums and a simulated diffusion](../BjorkLab/02_Stochastic_calculus.ipynb) |
| Levy 02 | [Check log drift, parity and implied volatility](../LevyLab/02_Diffusion_and_valuation.ipynb) |
| Björk 04 | [Derive the same price under different probability weights](../BjorkLab/04_Martingale_valuation.ipynb) |
| Wilmott 02 | [Price, invert and test European and American options](../WilmottLab/02_Vanilla.ipynb) |
| Musiela & Rutkowski 03 | [Match the price model to the quote](../MusielaLab/03_Benchmarks.ipynb) |
| Musiela & Rutkowski 08 | [Test a numeraire and an incomplete hedge](../MusielaLab/08_Measures.ipynb) |
| Björk 05 | [Identify shocks a hedge cannot span](../BjorkLab/05_Incomplete_markets.ipynb) |
| Musiela & Rutkowski 18 | [Test continuous-state and hedge approximations](../MusielaLab/18_Extensions.ipynb) |

## Quotes and hedging

Check a price against both sides of the market, then reconcile a hedge through expiry.

| Lab | Experiment |
| --- | --- |
| Wilmott 23 | [Scan two-sided quotes for parity violations](../WilmottLab/23_Quote_Scanner.ipynb) |
| Musiela & Rutkowski 00 | [Test put–call parity with two-sided quotes](../MusielaLab/00_Parity_Bot.ipynb) |
| Musiela & Rutkowski 17 | [Try to falsify the paper signals](../MusielaLab/17_Validation.ipynb) |
| Björk 03 | [Reconcile portfolio gains and option sensitivities](../BjorkLab/03_Self_financing_and_Greeks.ipynb) |
| Musiela & Rutkowski 16 | [Replay a short-call delta hedge](../MusielaLab/16_Delta_Bot.ipynb) |
| Björk 10 | [Compare delayed delta and delta–gamma hedges](../BjorkLab/10_Hedging_bot.ipynb) |
| Wilmott 11 | [Trade off hedge error against cost](../WilmottLab/11_Hedge_Costs.ipynb) |
| Wilmott 20 | [Model a volatility entry and a delayed delta hedge](../WilmottLab/20_Options_Bot.ipynb) |
| Jäckel 11 | [Estimate hedge ratios around a barrier](../JackelLab/11_Greeks.ipynb) |
| Jäckel 16 | [Screen and settle simulated option purchases](../JackelLab/16_Quote_Bot.ipynb) |

## Simulation and numerical error

Decide whether the difference between two prices is larger than the numerical error.

| Lab | Experiment |
| --- | --- |
| Jäckel 01 | [Design a repeatable numerical experiment](../JackelLab/01_Experiment.ipynb) |
| Jäckel 02 | [Quantify error before accepting a quote](../JackelLab/02_Error.ipynb) |
| Jäckel 03 | [Choose a law for the underlying](../JackelLab/03_Dynamics.ipynb) |
| Jäckel 04 | [Test discretization and spurious paths](../JackelLab/04_Time_Steps.ipynb) |
| Jäckel 07 | [Audit random-number streams](../JackelLab/07_Generators.ipynb) |
| Jäckel 08 | [Compare random and low-discrepancy designs](../JackelLab/08_Discrepancy.ipynb) |
| Jäckel 09 | [Generate nonuniform and rare outcomes](../JackelLab/09_Variates.ipynb) |
| Jäckel 10 | [Reduce noise in path-dependent prices](../JackelLab/10_Variance.ipynb) |
| Jäckel 14 | [Control interpolation, stability and runtime](../JackelLab/14_Engineering.ipynb) |
| Levy 01 | [Pass a contract through two pricing interfaces](../LevyLab/01_Pricing_interfaces.ipynb) |
| Wilmott 17 | [Test finite-difference pricing engines](../WilmottLab/17_Grids.ipynb) |
| Wilmott 18 | [Compare simulation, integration and optimal stopping](../WilmottLab/18_Simulation.ipynb) |

## Exercise and path dependence

Ask which observations the contract remembers and when a decision is allowed.

| Lab | Experiment |
| --- | --- |
| Björk 06 | [Compare carry and barrier monitoring](../BjorkLab/06_Carry_and_path_dependence.ipynb) |
| Musiela & Rutkowski 06 | [Account for path and decision features](../MusielaLab/06_Exotics.ipynb) |
| Wilmott 07 | [Build a path-dependent payoff engine](../WilmottLab/07_Exotics.ipynb) |
| Levy 04 | [Simulate correlated baskets](../LevyLab/04_Simulation_and_baskets.ipynb) |
| Levy 03 | [Compare trees and grids for American exercise](../LevyLab/03_American_exercise.ipynb) |
| Musiela & Rutkowski 05 | [Find the early exercise boundary](../MusielaLab/05_American.ipynb) |
| Jäckel 13 | [Benchmark early exercise on a branching tree](../JackelLab/13_Tree.ipynb) |
| Jäckel 12 | [Train a Bermudan exercise rule](../JackelLab/12_Swaptions.ipynb) |
| Wilmott 16 | [Inflation, energy and decisions outside a trading book](../WilmottLab/16_Special_Cases.ipynb) |

## Rates and currencies

Track the unit of account, the discount curve and the dates of the cash flows.

| Lab | Experiment |
| --- | --- |
| Wilmott 04 | [Duration, swap curves and distribution checks](../WilmottLab/04_Bonds_Trees.ipynb) |
| Björk 08 | [Measure bond duration and short-rate risk](../BjorkLab/08_Bond_risk.ipynb) |
| Musiela & Rutkowski 09 | [Reconstruct a curve and change the pricing measure](../MusielaLab/09_Rates.ipynb) |
| Musiela & Rutkowski 10 | [Test affine short-rate models](../MusielaLab/10_Short_Rates.ipynb) |
| Wilmott 08 | [Model the curve and embedded optionality](../WilmottLab/08_Fixed_Income.ipynb) |
| Wilmott 09 | [Estimate rate factors and process resets](../WilmottLab/09_Curve_Factors.ipynb) |
| Musiela & Rutkowski 11 | [Build a Gaussian forward-rate experiment](../MusielaLab/11_HJM.ipynb) |
| Björk 09 | [Switch numeraires for forwards and interest-rate options](../BjorkLab/09_Forward_measures.ipynb) |
| Musiela & Rutkowski 12 | [Price a cap and simulate two forwards](../MusielaLab/12_Market_Rates.ipynb) |
| Musiela & Rutkowski 13 | [Change to the swap annuity numeraire](../MusielaLab/13_Swaps.ipynb) |
| Musiela & Rutkowski 19 | [Cross-check rates under alternative models](../MusielaLab/19_Rate_Extensions.ipynb) |
| Wilmott 15 | [Bound rate risk without assigning probabilities](../WilmottLab/15_Rate_Bounds.ipynb) |
| Musiela & Rutkowski 04 | [Separate currency conversion and quanto effects](../MusielaLab/04_Foreign_Assets.ipynb) |
| Musiela & Rutkowski 14 | [Value cross-currency exposures consistently](../MusielaLab/14_Cross_Currency.ipynb) |

## Research tools for AI assistants

Give an assistant the tools, then check what it was given. Every call below goes through the MCP protocol. [Server guide](../fnotes_mcp/README.md)

| Lab | Experiment |
| --- | --- |
| MCP 00 | [Connect an assistant to the research tools](../McpLab/00_Connect.ipynb) |
| MCP 01 | [Compute features through the protocol](../McpLab/01_Indicators.ipynb) |
| MCP 02 | [Backtest a rule with its checks attached](../McpLab/02_Backtest_checks.ipynb) |
| MCP 03 | [Price and invert options with cross-checks](../McpLab/03_Options.ipynb) |
| MCP 04 | [Keep a simulated ledger that reconciles](../McpLab/04_Paper_ledger.ipynb) |
