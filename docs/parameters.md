[Home](../README.md) · [Python guide](developer.md)

# Experiment reference

The settings below come from the synthetic runs. The last column proposes a check you can implement. One basis point (bp) equals 0.01%. Compare costs on the same base, especially when switching from stock notional to option premium.

## Execution and signals

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Wilmott 19 · Audit execution and test robustness](../WilmottLab/19_Validation.ipynb) | Five toy closes, initial wealth 1,000 | Return after execution delay | Verify 825 remains after the delayed exit |
| [Levy 05 · Detect missing observations and stale prices](../LevyLab/05_Data_quality.ipynb) | 320 prices, missing probability 25% | Factor sensitivity | Compare complete and masked regressions |
| [Wilmott 00 · Replay a daily portfolio with exposure limits](../WilmottLab/00_Paper_Bot.ipynb) | Capital 100,000, cost 5 bp, halt 20% | Net return and exposure | Match the evaluation dates to a constant-weight control |
| [Wilmott 06 · Compare directional rules and a market-making game](../WilmottLab/06_Signals.ipynb) | 250-session warm-up, 5 bp per side | Net performance by signal | Hold the simulator fixed across rules |
| [Wilmott 21 · Turn chart descriptions into mechanical tests](../WilmottLab/21_Chart_Rules.ipynb) | Box size 1%, reversal three boxes | Signal stability | Truncate 30 rows and compare prior directions |
| [A2C · Can indicators improve an actor–critic policy?](../Trading_Bot.ipynb) | 5 bp per side, seeds 7, 31 and 53 | Net return at matched exposure | Rotate targets while preserving total fills and final liquidation |

## Allocation and drawdown

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Wilmott 05 · Compare bet sizing and multi-asset portfolios](../WilmottLab/05_Portfolios.ipynb) | 126-session estimation window, rebalance every 21 sessions | Minimum-variance turnover | Refit on truncated data and compare past weights |
| [Wilmott 14 · Choose a position under utility and crash risk](../WilmottLab/14_Allocation.ipynb) | Scenario returns −30%, 2%, 25% | Certainty equivalent | Sweep weights from zero to one |
| [Björk 07 · Add a trading penalty to a control problem](../BjorkLab/07_Optimal_control.ipynb) | Risk aversion 1, 3, 8 | Optimal risky weight | Compare with the zero-cost policy |
| [Jäckel 00 · Size a position from simulated tail losses](../JackelLab/00_Paper_Bot.ipynb) | 2,048 scenarios, five sessions, 2.5% budget | 95% expected shortfall | Rebuild the weight with the 80% cap |
| [Jäckel 15 · Stress position sizing and check the timing](../JackelLab/15_Validation.ipynb) | One-way costs 0, 5, 20 bp | Halt frequency across methods | Remove the last 35 rows and compare earlier decisions |
| [Wilmott 22 · Compare volatility models as position controls](../WilmottLab/22_Forecast_Risk.ipynb) | Volatility target 10%, exposure cap 50% | Forecast error and tail loss | Reserve the next squared return for evaluation |
| [Levy 09 · Size a trend position and trace the drawdown halt](../LevyLab/09_Volatility_sizing_bot.ipynb) | 25/100 closes, volatility target 12%, halt 20% | Drawdown and turnover | Compare trigger date with actual exit |

## Volatility and dependence

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Levy 06 · Measure persistence and asymmetric variance updates](../LevyLab/06_Variance_dynamics.ipynb) | Persistence 0.85, 0.98, 1.00 | Variance decay | Check the unit-persistence limit |
| [Levy 07 · Fit a volatility model and check the likelihood gradient](../LevyLab/07_Likelihood_and_diagnostics.ipynb) | 319 training returns, Student t with 7 degrees of freedom | Conditional variance | Check the gradient against finite differences |
| [Wilmott 12 · Forecast volatility and stress model choice](../WilmottLab/12_Volatility.ipynb) | 21 returns, EWMA weight 0.06 | Annualized volatility | Align estimates with the next return |
| [Musiela & Rutkowski 07 · Distinguish implied, local and stochastic volatility](../MusielaLab/07_Volatility.ipynb) | Mixture weights 70/30, volatilities 15% and 34% | Smile curvature | Halve strike spacing and compare recovered volatility |
| [Jäckel 05 · Stress joint losses with copulas](../JackelLab/05_Copulas.ipynb) | 40,000 pairs, Gaussian correlation 0.6 | Conditional lower-tail frequency | Divide joint hits by first-asset hits |
| [Jäckel 06 · Repair a stressed correlation matrix](../JackelLab/06_Correlation.ipynb) | Pair correlations 0.9, 0.7, 0.3 | Portfolio variance | Check the diagonal and spectrum after repair |
| [Levy 08 · Rotate factor forecasts back to asset covariance](../LevyLab/08_Factor_risk.ipynb) | 320 prices, three assets | Portfolio covariance | Check symmetry and nonnegative eigenvalues |
| [Wilmott 03 · Exit risk, dependence and volatility bets](../WilmottLab/03_Hedge_Risk.ipynb) | Barrier 85, 6,500 paths, 252 steps | First-passage probability | Count paths that breach then recover |
| [Wilmott 13 · Jumps, speculative value and static hedges](../WilmottLab/13_Jumps.ipynb) | Jump intensity 0.55, mean log jump −0.12 | Gap exposure | Check compensation of the simulated mean |
| [Wilmott 10 · Default, migration and crash protection](../WilmottLab/10_Credit.ipynb) | Equity 30, equity volatility 65%, debt 90 | Implied asset risk | Reprice equity from the inferred asset values |

## Pricing and replication

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Wilmott 01 · Carry, payoff engineering and random walks](../WilmottLab/01_Markets.ipynb) | Spot ask 100.05, rate 4%, yield 1.2% | Forward spread after carry | Subtract the 0.25 buffer before flagging a trade |
| [Björk 01 · Replicate a payoff in two states](../BjorkLab/01_Replication_and_state_prices.ipynb) | Strike 100, gross cash return 1.03 | Replication cost | Check both terminal payoffs separately |
| [Musiela & Rutkowski 01 · Reconcile state prices and replication](../MusielaLab/01_Replication.ipynb) | Spot and strike 100, gross risk-free return 1.03 | Replication price | Reprice both branches independently |
| [Musiela & Rutkowski 02 · Build a discrete martingale market](../MusielaLab/02_Discrete.ipynb) | Dividend yield 1%, up to 640 steps | Option value | Check odd and even tree depths |
| [Musiela & Rutkowski 15 · Check conditional expectation and stochastic calculus](../MusielaLab/15_Appendices.ipynb) | Four states with probabilities 15%, 35%, 20%, 30% | Expected payoff | Compare direct and iterated expectations |
| [Björk 02 · Check stochastic sums and a simulated diffusion](../BjorkLab/02_Stochastic_calculus.ipynb) | 252 steps, 5,000 paths | Gain from predictable holdings | Compare left and right endpoint sums |
| [Levy 02 · Check log drift, parity and implied volatility](../LevyLab/02_Diffusion_and_valuation.ipynb) | Annual volatility 20%, rate 3% | Mean terminal spot | Toggle the log drift correction on common shocks |
| [Björk 04 · Derive the same price under different probability weights](../BjorkLab/04_Martingale_valuation.ipynb) | Annual drift 9%, rate 3%, volatility 20% | Discounted spot | Check likelihood weights average near one |
| [Wilmott 02 · Price, invert and test European and American options](../WilmottLab/02_Vanilla.ipynb) | Spot 100, bumps ±1, ±2 and ±10 | Delta hedge error | Compare full repricing against the linear hedge |
| [Musiela & Rutkowski 03 · Match the price model to the quote](../MusielaLab/03_Benchmarks.ipynb) | Strike 102, one year, rate 3%, yield 1% | Forward premium | Match spot and forward representations |
| [Musiela & Rutkowski 08 · Test a numeraire and an incomplete hedge](../MusielaLab/08_Measures.ipynb) | 60,000 paths, strike 100 | Discounted claim | Reconcile cash and stock numeraires |
| [Björk 05 · Identify shocks a hedge cannot span](../BjorkLab/05_Incomplete_markets.ipynb) | Risk premiums 4% and 5% | Unhedged factor exposure | Reconstruct the target from factor loadings |
| [Musiela & Rutkowski 18 · Test continuous-state and hedge approximations](../MusielaLab/18_Extensions.ipynb) | Integration bounds −10 to 10, strike 100 | Pricing approximation error | Compare quadrature with the analytic call |

## Quotes and hedging

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Wilmott 23 · Scan two-sided quotes for parity violations](../WilmottLab/23_Quote_Scanner.ipynb) | Six months, rate 3%, reserve 0.10 | Executable parity gap | Widen spreads with unchanged midpoints |
| [Musiela & Rutkowski 00 · Test put–call parity with two-sided quotes](../MusielaLab/00_Parity_Bot.ipynb) | Fee 0.03 per package, quote age limit 100 ms | Executable parity residual | Require consecutive signals in the same expiry |
| [Musiela & Rutkowski 17 · Try to falsify the paper signals](../MusielaLab/17_Validation.ipynb) | Stale control 999 ms, high fee 0.50 | Confirmed trade count | Remove planted gaps and require zero tickets |
| [Björk 03 · Reconcile portfolio gains and option sensitivities](../BjorkLab/03_Self_financing_and_Greeks.ipynb) | 100 closes, initial wealth 100 | Self-financing P&L | Reconcile cash after every change in units |
| [Musiela & Rutkowski 16 · Replay a short-call delta hedge](../MusielaLab/16_Delta_Bot.ipynb) | Default delta band 0.05, stock fee 2 bp | Turnover and terminal cash | Reconcile every order and financing flow |
| [Björk 10 · Compare delayed delta and delta–gamma hedges](../BjorkLab/10_Hedging_bot.ipynb) | 42 sessions, stock 3 bp, options 30 bp of premium | Worst cycle and P&L dispersion | Reconcile terminal cash including hedge fees |
| [Wilmott 11 · Trade off hedge error against cost](../WilmottLab/11_Hedge_Costs.ipynb) | Hedge band 0–0.10, stock cost 8 bp in band comparison | Fees and hedge dispersion | Hold the interval fixed across bands |
| [Wilmott 20 · Model a volatility entry and a delayed delta hedge](../WilmottLab/20_Options_Bot.ipynb) | Entry threshold 2.5 volatility points, band 0.10 | Straddle P&L | Reconcile premium, funding and hedge trades |
| [Jäckel 11 · Estimate hedge ratios around a barrier](../JackelLab/11_Greeks.ipynb) | Spot 100, vanilla bump ±0.10 | Delta stability | Reuse shocks across bumps and halve the step |
| [Jäckel 16 · Screen and settle simulated option purchases](../JackelLab/16_Quote_Bot.ipynb) | 12 observation dates, barrier 125, fee 0.03 | Discounted settlement P&L | Freeze purchase decisions before changing the settlement law |

## Simulation and numerical error

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Jäckel 01 · Design a repeatable numerical experiment](../JackelLab/01_Experiment.ipynb) | 64–65,536 trials | Estimator precision | Repeat with independent seeds |
| [Jäckel 02 · Quantify error before accepting a quote](../JackelLab/02_Error.ipynb) | 200 batches of 4,096 paths | Quote versus model error | Check interval coverage against the analytic price |
| [Jäckel 03 · Choose a law for the underlying](../JackelLab/03_Dynamics.ipynb) | 50,000 shocks, initial price 100 | Downside tail | Compare laws on matched draws |
| [Jäckel 04 · Test discretization and spurious paths](../JackelLab/04_Time_Steps.ipynb) | Volatility 60%, 12,000 paths | Boundary risk | Count negative prices before any clipping |
| [Jäckel 07 · Audit random-number streams](../JackelLab/07_Generators.ipynb) | 1,000 draws per toy stream | Repeatability of risk estimates | Measure cycle length before reuse |
| [Jäckel 08 · Compare random and low-discrepancy designs](../JackelLab/08_Discrepancy.ipynb) | 512 points in 64 dimensions | Sampling uncertainty | Compare projections and independent scrambles |
| [Jäckel 09 · Generate nonuniform and rare outcomes](../JackelLab/09_Variates.ipynb) | 50,000 uniform pairs | Tail quantiles | Check endpoint clipping before taking logs |
| [Jäckel 10 · Reduce noise in path-dependent prices](../JackelLab/10_Variance.ipynb) | 5,000 pilot shocks | Error per unit of compute | Keep pilot and valuation draws separate |
| [Jäckel 14 · Control interpolation, stability and runtime](../JackelLab/14_Engineering.ipynb) | Tenors 0.25, 1, 2 years | Forward variance | Check total variance between quoted maturities |
| [Levy 01 · Pass a contract through two pricing interfaces](../LevyLab/01_Pricing_interfaces.ipynb) | Spot 98, strike 100, tenor 0.4 years, volatility 24% | Call premium | Compare direct and dispatched pricing |
| [Wilmott 17 · Test finite-difference pricing engines](../WilmottLab/17_Grids.ipynb) | 50,000 Monte Carlo paths, strike 100 | Put pricing error | Compare grid and tree with the analytic value |
| [Wilmott 18 · Compare simulation, integration and optimal stopping](../WilmottLab/18_Simulation.ipynb) | Correlation 0.6, volatilities 20% and 28% | Basket delta | Reuse the same shocks for both bumps |

## Exercise and path dependence

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Björk 06 · Compare carry and barrier monitoring](../BjorkLab/06_Carry_and_path_dependence.ipynb) | Dividend yields 0%, 2%, 6% | Forward carry | Verify discounted put–call parity for each yield |
| [Musiela & Rutkowski 06 · Account for path and decision features](../MusielaLab/06_Exotics.ipynb) | 24,000 paths, 52 observations, barrier 125 | Knockout probability | Compare terminal and pathwise hits |
| [Wilmott 07 · Build a path-dependent payoff engine](../WilmottLab/07_Exotics.ipynb) | 12,000 paths, 52 observations, strike 100 | Barrier premium | Check knock-in plus knock-out against vanilla |
| [Levy 04 · Simulate correlated baskets](../LevyLab/04_Simulation_and_baskets.ipynb) | 16 batches, 64–8,192 draws per batch | Pricing error | Compare RMSE at equal sample sizes |
| [Levy 03 · Compare trees and grids for American exercise](../LevyLab/03_American_exercise.ipynb) | Tree steps 48, 96, 192 | Early exercise premium | Compare extrapolated tree and grid prices |
| [Musiela & Rutkowski 05 · Find the early exercise boundary](../MusielaLab/05_American.ipynb) | 300 steps, strike 100, volatility 25% | Exercise boundary | Store the exercise mask by date |
| [Jäckel 13 · Benchmark early exercise on a branching tree](../JackelLab/13_Tree.ipynb) | Correlation 0.6, tree depth 2–10 | Exercise value in bp | Vary orientation at fixed depth |
| [Jäckel 12 · Train a Bermudan exercise rule](../JackelLab/12_Swaptions.ipynb) | Forwards 4.1% and 4.3%, strike 4% | Exercise policy value | Score the fitted rule on independent paths |
| [Wilmott 16 · Inflation, energy and decisions outside a trading book](../WilmottLab/16_Special_Cases.ipynb) | Five years, correlation −0.75, 0, 0.75 | Indexed cash-flow value | Separate inflation and discount shocks |

## Rates and currencies

| Notebook | Selected inputs | Trader metric | Developer check |
|---|---|---|---|
| [Wilmott 04 · Duration, swap curves and distribution checks](../WilmottLab/04_Bonds_Trees.ipynb) | Yield 3.5%, seven annual payments | Duration | Compare symmetric yield bumps with full repricing |
| [Björk 08 · Measure bond duration and short-rate risk](../BjorkLab/08_Bond_risk.ipynb) | Annual maturities 1–10 years | Duration and par coupon | Reprice the coupon bond at par |
| [Musiela & Rutkowski 09 · Reconstruct a curve and change the pricing measure](../MusielaLab/09_Rates.ipynb) | Five par rates from 3.2% to 3.9% | Discount curve | Reprice each input instrument |
| [Musiela & Rutkowski 10 · Test affine short-rate models](../MusielaLab/10_Short_Rates.ipynb) | Initial rate 3.5%, long-run level 4.5% | Bond price sensitivity | Compare transition moments with theory |
| [Wilmott 08 · Model the curve and embedded optionality](../WilmottLab/08_Fixed_Income.ipynb) | Initial short rate 3%, mean reversion 0.6 | Discount bond sensitivity | Perturb volatility while holding initial rates fixed |
| [Wilmott 09 · Estimate rate factors and process resets](../WilmottLab/09_Curve_Factors.ipynb) | 900 observations, eight tenors | Curve factor exposure | Inspect the residual after removing the largest component |
| [Musiela & Rutkowski 11 · Build a Gaussian forward-rate experiment](../MusielaLab/11_HJM.ipynb) | Initial forward 3.5%, volatility 0.012 | Discounted bond value | Simulate the cash account on matching paths |
| [Björk 09 · Switch numeraires for forwards and interest-rate options](../BjorkLab/09_Forward_measures.ipynb) | Forward volatility scale 0.015, decay 0.3 | Forward drift | Separate tenor roll from the drift term |
| [Musiela & Rutkowski 12 · Price a cap and simulate two forwards](../MusielaLab/12_Market_Rates.ipynb) | Accrual 0.5 years, strike 4%, volatility 22% | Cap premium | Check caplet–floorlet parity by reset |
| [Musiela & Rutkowski 13 · Change to the swap annuity numeraire](../MusielaLab/13_Swaps.ipynb) | Annual grid out to year 10 | Swap annuity | Reconstruct par rates from discount factors |
| [Musiela & Rutkowski 19 · Cross-check rates under alternative models](../MusielaLab/19_Rate_Extensions.ipynb) | Initial rate 3%, fixing in 2 years, accrual 0.5 years | Futures–forward spread | Reduce rate volatility toward zero |
| [Wilmott 15 · Bound rate risk without assigning probabilities](../WilmottLab/15_Rate_Bounds.ipynb) | Quarterly steps, initial rate 4%, shocks ±30 bp | Worst-case hedge loss | Identify the binding rate path |
| [Musiela & Rutkowski 04 · Separate currency conversion and quanto effects](../MusielaLab/04_Foreign_Assets.ipynb) | FX spot 1.15, domestic 4.5%, foreign 2% | Currency carry | Verify forward direction and put–call parity |
| [Musiela & Rutkowski 14 · Value cross-currency exposures consistently](../MusielaLab/14_Cross_Currency.ipynb) | FX spot 1.2, rates 4.5% and 2.5% | Domestic present value | Convert each payment at its matching forward |
