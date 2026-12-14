# How the book translates to a trading system

[Notebook directory](README.md) · [Daily bot](00_Paper_Bot.ipynb) · [Options bot](20_Options_Bot.ipynb) · [Validation](19_Validation.ipynb)

Paul Wilmott, *Paul Wilmott on Quantitative Finance*, second edition, Wiley, 2006. The supplied PDF contains 1,401 pages. The guide covers all 83 numbered chapters and Appendix A. Each chapter below links to an executable example. The chapter headings and section numbers are locators. The explanations, experiments and suggested controls are original.

## Five findings from the executed experiments

These results describe the default synthetic inputs only. No real price history or broker fills were supplied.

1. **Exposure explains much of the apparent protection.** The default vote lost 5.93% against a 44.50% loss for full buy-and-hold. Its annual volatility was only 4.75%, compared with 21.43% for buy-and-hold. The vote spent long periods in cash. A strategy with a different risk budget is a weak test of forecasting skill. The vote made a positive net return on only 8 of 24 additional synthetic histories. [00](00_Paper_Bot.ipynb) and [19](19_Validation.ipynb)
2. **Timing can dominate a signal.** The hand calculation in 19 buys after a price doubles. Only the next 10% return accrues to the new position. A subsequent exit still takes the intervening 25% drop. In the separate 30% gap stress, the vote’s maximum drawdown moved from 12.99% to 20.64% and the stop triggered. Drawdown limits act with a delay. [19](19_Validation.ipynb)
3. **The observation schedule changes the claim.** In the first-exit experiment 15.65% of paths finished below 85, while 33.85% breached it at least once on daily observations. In the barrier experiment, cutting observations from weekly to annually raised knock-out value from 9.24 to 9.57 per unit. Stops, barriers and terminal strikes require different records. [03](03_Hedge_Risk.ipynb) and [07](07_Exotics.ipynb)
4. **Trading less shifts risk.** At 8 bp per stock trade, checking every step with a delta band of 0.10 reduced average hedge fees from 0.377 to 0.219 per short call. Profit dispersion rose from 0.638 to 1.173. In a different experiment with delayed fills, the long-straddle bot entered 16 of 53 cycles. The banded hedge earned 30.16 simulated units cumulatively and lost 4.27 in its worst cycle. Model-generated premiums and a missing capital denominator prevent interpreting that sum as a return. [11](11_Hedge_Costs.ipynb) and [20](20_Options_Bot.ipynb)
5. **Numerical precision and model validity are separate questions.** The reference put price was 6.458. The lattice gave 6.450 and the finite-difference grid 6.443. The Monte Carlo estimate of 6.476 had standard error 0.042. A discrepancy comparable to one of these errors gives weak evidence of mispricing. A precise calculation can still omit jumps, credit exposure or execution costs. [17](17_Grids.ipynb) and [18](18_Simulation.ipynb)

## Map from method to decision

| Question | Evidence or inputs | Example | Main failure mode |
| --- | --- | --- | --- |
| Does the instrument have a directional signal? | Current and past bars, rule fixed before evaluation | [06](06_Signals.ipynb), [21](21_Chart_Rules.ipynb) | Window selection, market regime or excessive turnover |
| Can the quoted package be replicated? | Contemporaneous bids and asks, carry, exercise style | [01](01_Markets.ipynb), [23](23_Quote_Scanner.ipynb) | One leg fills while the others move |
| Is implied volatility attractive? | Realized-volatility forecast, tenor-matched IV and costs | [12](12_Volatility.ipynb), [20](20_Options_Bot.ipynb) | Forecast error, skew, discrete hedging and funding |
| How much capital should the rule use? | Risk budget, covariance, tail scenarios and drawdown | [05](05_Portfolios.ipynb), [14](14_Allocation.ipynb), [22](22_Forecast_Risk.ipynb) | Misspecified dependence and unstable expected returns |
| What obligations survive a shock? | Positions, collateral, resets, previous fixings, counterparty | [07](07_Exotics.ipynb), [10](10_Credit.ipynb), [13](13_Jumps.ipynb) | Missing state, default, gaps or inability to trade |
| Is the number reliable? | Independent solver, reference value, repeated draws | [17](17_Grids.ipynb), [18](18_Simulation.ipynb), [19](19_Validation.ipynb) | Numerical error, information leakage or scoring a fitted sample |

## Reading the source

PDF pages use the viewer’s one-based count. For the numbered body, subtract 21 to obtain printed pages. The front matter occupies PDF 1–21. It includes the edition information, volume contents, program list and prolog. The six part introductions are included in the ranges below. Chapter ranges omit trailing blank pages. The section index includes the source’s nested headings and names the parent notebook. A heading listed in that index does not guarantee a separate implementation.

## Part I · Markets, replication and risk

**PDF 22–385**

The first volume asks three distinct questions. What price rules follow from replication? How might an underlying behave? What risks can the account afford? Pricing drift belongs in replication examples. Physical drift and conditional probabilities belong in forecasting. The trading game makes inventory and settlement observable. Chapters 17–21 form the shortest route into the paper bot.

### 01 · Products and Markets

**Quote filter** · PDF 26–45 · [Notebook 01 · What makes a forward expensive?](01_Markets.ipynb)

With continuous funding r and income q, buying spot and financing the carry costs S exp((r − q)T) at delivery. Compare that amount with the side of the forward market you could sell. A high midpoint alone cannot fund the trade.

Route only a positive residual for further checks. Borrow, delivery quality, taxes and synchronized quotes can change the sign. A futures contract also has daily settlement.

### 02 · Derivatives

**Payoff design** · PDF 46–74 · [Notebook 01 · Parity and option combinations](01_Markets.ipynb)

For European contracts, call minus put replicates a prepaid forward less discounted strike. Build several terminal books from the same legs. Subtracting the financed entry price converts payoff into terminal profit.

Inspect both wings before assigning a risk budget. The right-hand profit from a risk reversal comes with exposure on the opposite wing. The chart excludes spreads, margin and early exercise.

### 03 · The Random Behavior of Assets

**Data diagnostic** · PDF 76–91 · [Notebook 01 · Measure randomness before fitting a trend](01_Markets.ipynb)

Use log returns to aggregate through time. Scaling sample volatility by the square root of 252 assumes comparable daily increments. Compare it with the distribution across independent simulated paths.

The log of average wealth and the average growth of one account differ. Use the latter for compound growth. Overlapping windows can make volatility estimates look more stable than they are.

### 04 · Elementary Stochastic Calculus

**Simulation diagnostic** · PDF 92–111 · [Notebook 01 · Check the Itô correction](01_Markets.ipynb)

Brownian increments shrink with the square root of the time step, so squared increments survive aggregation. For geometric Brownian motion the log drift is μ − σ²/2. A left-endpoint stochastic integral supplies a second test.

In a simulator, distinguish a mean arithmetic return input from a mean log return. Feeding the latter into a formula that subtracts half-variance again understates growth.

### 05 · The Black–Scholes Model

**Valuation** · PDF 112–120 · [Notebook 02 · Construct the hedge](02_Vanilla.ipynb)

Under frictionless continuous hedging with deterministic rates and volatility, matching the stock sensitivity removes the first-order price move. Compare a naked call with a call hedged at its opening delta.

The residual is positive here because this is a convex long option with no time passing. A daily book also pays time decay, funding and trading costs.

### 06 · Partial Differential Equations

**Model check** · PDF 122–129 · [Notebook 02 · Test the differential equation](02_Vanilla.ipynb)

Black–Scholes links calendar theta, gamma, the financed delta and discounting. At an interior point, the signed sum should approach zero as finite differences resolve the derivatives.

Use the residual as a unit test for a pricing engine. A sign mistake in time-to-maturity is visible even if the option price looks plausible.

### 07 · The Black–Scholes Formulae and the ‘Greeks’

**Hedge sizing** · PDF 130–158 · [Notebook 02 · Invert a price and report the Greeks](02_Vanilla.ipynb)

Use a bracketed root solver for volatility and bump the other inputs individually. Report vega and rho per percentage point, daily theta per calendar day and speed as the spot derivative of gamma.

Reject prices outside the model bounds. An implied volatility inferred close to expiry or far from the strike can be highly sensitive to a single tick.

### 08 · Simple Generalizations of the Black–Scholes World

**Carry adjustment** · PDF 160–171 · [Notebook 02 · Incorporate income and varying volatility](02_Vanilla.ipynb)

For deterministic inputs, integrate variance over time and use the average rates. The foreign rate acts like a continuous yield for an FX option quoted in domestic units. A discrete cash distribution requires a jump in spot instead.

Tag the domestic currency, yield and date conventions before comparing quotes. Averaging volatility directly changes the total variance.

### 09 · Early Exercise and American Options

**Exercise control** · PDF 172–189 · [Notebook 02 · Decide whether to exercise](02_Vanilla.ipynb)

Compare the continuation value with intrinsic value at every tree node. Early exercise can release strike cash for a put. A non-dividend call with positive rates provides a useful control.

Where American value touches immediate exercise, flag the position for review. A coarse lattice can move the estimated boundary. Dividends and broker deadlines require separate inputs.

### 10 · Probability Density Functions and First-exit Times

**Stop diagnostic** · PDF 190–203 · [Notebook 03 · Did the path ever cross?](03_Hedge_Risk.ipynb)

A first exit depends on the whole history. Compare the chance of finishing below 85 with the chance of crossing 85 on the way. Use the physical drift for this portfolio experiment.

The conditional median omits unhit paths. Even daily sampling misses some intraday crossings, and the next available execution price can be worse than the barrier.

### 11 · Multi-asset Options

**Cross-asset pricing** · PDF 204–216 · [Notebook 03 · Stress an exchange option](03_Hedge_Risk.ipynb)

Exchanging asset B for A is a call on their ratio. With no income, use the relative volatility from the two variances and the covariance. Compare the formula with a correlated Monte Carlo estimate.

A spread claim can lose value as correlation rises even when both marginal volatilities stay fixed. High correlation alone does not establish a stationary price spread.

### 12 · How to Delta Hedge

**Hedging bot** · PDF 218–245 · [Notebook 03 · Choose the delta input](03_Hedge_Risk.ipynb)

A seller receives the premium at 24% implied volatility. Generate paths at 18% and compare hedging at each number. Finance actual hedge trades, accrue the cash account, pay fees and settle both legs.

The 18% input is an oracle in this experiment. An actual bot must forecast volatility from historical information. The seller still bears discrete hedging and gap risk. Notebook 20 implements a forecast-based entry rule.

### 13 · Fixed-income Products and Analysis: Yield, Duration and Convexity

**Rates hedge** · PDF 246–270 · [Notebook 04 · Hedge the yield sensitivity](04_Bonds_Trees.ipynb)

For annual cash flows and a continuously compounded flat yield, duration is the present-value-weighted payment time. Convexity is its second raw moment. Compare both approximations with full repricing.

Divide portfolio DV01 by the hedge instrument’s DV01 to find the opposite exposure. One number cannot hedge a twist of the yield curve.

### 14 · Swaps

**Curve builder** · PDF 272–280 · [Notebook 04 · Recover discount factors from par swaps](04_Bonds_Trees.ipynb)

For annual payments under one curve, the fixed leg at par is the rate times the sum of discounts. The floating leg starts at one and ends with the negative final discount. Solve one new maturity at a time.

First reprice all inputs. For real contracts, align day counts, settlement lags, collateral discounting and separate projection curves.

### 15 · The Binomial Model

**Numerical validation** · PDF 282–315 · [Notebook 04 · Check tree convergence](04_Bonds_Trees.ipynb)

Choose up and down moves to match diffusion variance. The risk-neutral probability makes the discounted underlying a martingale. Sampling even and odd depths exposes strike-alignment error.

Use a convergence tolerance smaller than the spread being evaluated. Pricing probabilities cannot be substituted for real-world trade frequencies.

### 16 · How Accurate is the Normal Approximation?

**Tail diagnostic** · PDF 316–320 · [Notebook 04 · Measure the cost of a Gaussian assumption](04_Bonds_Trees.ipynb)

Match the mean and variance of daily returns with a normal model. Compare the expected count of large negative moves with actual synthetic observations and a standardized Student distribution.

A single shock can dominate the outer bins. Keep a separate gap scenario even if a fitted distribution passes central goodness-of-fit checks.

### 17 · Investment Lessons from Blackjack and Gambling

**Position sizing** · PDF 322–336 · [Notebook 05 · Shrink the Kelly bet](05_Portfolios.ipynb)

For a win of b per unit at risk, the log-growth maximizing fraction is p − (1 − p)/b, subject to constraints. Test a guessed win rate against less favorable true odds.

Use net outcomes, including losses beyond a nominal stop. Shrinking a stake reduces exposure to estimation error. It cannot create an edge if expected profit is negative.

### 18 · Portfolio Management

**Portfolio bots** · PDF 338–351 · [Notebook 05 · Allocate capital and test a spread](05_Portfolios.ipynb)

The long-only optimizer shrinks the trailing covariance toward its diagonal and limits any asset to 70%. It refreshes estimates every 21 sessions. The spread rule buys the cheaper leg and shorts the richer one when the log ratio is 1.5 historical deviations from its trailing mean. Exit on a mean crossing.

The synthetic pair is linked by construction. Before using real assets, verify economic linkage, stability across windows, borrow availability and funding. The allocation book has market exposure while the pair has short exposure. Their risks differ.

### 19 · Value at Risk

**Risk monitoring** · PDF 352–363 · [Notebook 05 · Count tail breaches](05_Portfolios.ipynb)

Estimate a rolling 95% one-day loss quantile from the preceding 126 daily returns. Expected shortfall averages losses in the tail. Shift the forecast before comparing it with the observed loss.

Investigate clustered exceptions and changes in exposure. The trailing distribution mixes past holdings, so a fresh portfolio should also be repriced under historical shocks.

### 20 · Forecasting the Markets?

**Signal bots** · PDF 364–379 · [Notebook 06 · Test each forecast with the same simulator](06_Signals.ipynb)

Use the book’s 10/250 moving averages, a 12/48 exponential crossover, a 20-close breakout with opposite exit, a 40-close log-price slope, the 14-day up fraction, a smoothed 14-close range oscillator and 20-day two-standard-deviation bands. The vote needs two of the moving average, breakout and bands. Sign memory comes from Chapter 65. Every rule is long or cash. The thresholds and exits are explicit research hypotheses.

Inspect turnover, halts and drawdown before interpreting returns. The up fraction counts positive days, and the oscillator uses closes. Subjective chart patterns and wave labels lack a unique rule. The table does not establish predictive power.

### 21 · A Trading Game

**Market-making simulation** · PDF 380–384 · [Notebook 06 · Quote a five-round market](06_Signals.ipynb)

The settlement is the sum of five fair dice. Convolve the remaining dice distribution, compute a conditional fair forward and option values, then sell or buy a call at a spread with a two-unit inventory cap. One random counterparty arrives per round.

The spread is small relative to possible inventory moves. Random flow ignores informed counterparties. Change the order process to trade only against stale quotes and compare the dealer’s results.

## Part II · Exotic contracts and path dependence

**PDF 386–527**

For a running contract, market data alone cannot reconstruct the position unless the observation history is complete. Preserve counters, extrema, barriers, resets and past choices. A Monte Carlo path can price a specified policy. Selecting an optimal action requires a conditional value or a backward recursion. The payoff examples share paths so contractual differences can be isolated.

### 22 · An Introduction to Exotic and Path-dependent Derivatives

**Contract specification** · PDF 388–405 · [Notebook 07 · Identify the required state](07_Exotics.ipynb)

The terminal spot alone prices a vanilla payoff. A barrier needs a hit flag, an average needs a running sum and a lookback needs an extremum. Separate observations from payments and exercise decisions.

Decide whether the start fixing counts. Here observation begins one week after inception. A restart must restore the accumulated state before processing a new price.

### 23 · Barrier Options

**Barrier monitoring** · PDF 406–436 · [Notebook 07 · Split a call into knock-in and knock-out](07_Exotics.ipynb)

With the same strike, observation times, barrier and no rebate, down-and-in plus down-and-out equals vanilla on every path. Reduce the sampling frequency and measure the change.

Coarser monitoring misses crossings and leaves more knock-outs alive. Reconcile the contractual observation clock before treating a price difference as an opportunity.

### 24 · Strongly Path-Dependent Derivatives

**Data engineering** · PDF 438–447 · [Notebook 07 · Update the state online](07_Exotics.ipynb)

The path integral can be approximated on a grid. For an arithmetic fixing average, the recursion below is exact at each observation and uses constant memory per path.

Store fixing count, running average and highest fixing alongside the last processed timestamp. Replaying one fixing twice changes the payoff.

### 25 · Asian Options

**Monte Carlo efficiency** · PDF 448–464 · [Notebook 07 · Price an Asian with a control variate](07_Exotics.ipynb)

The average log price is Gaussian. Compute its mean and variance using the overlap of observation times. Use the geometric call as a correlated control for the arithmetic one. Estimate the control coefficient on a separate pilot sample.

Compare standard errors at equal production sample size. Using a continuous geometric control for discretely sampled paths would introduce bias.

### 26 · Lookback Options

**Extremum risk** · PDF 466–473 · [Notebook 07 · Value lookback protection](07_Exotics.ipynb)

The floating-strike call pays terminal spot less the minimum. A fixed-strike call uses the maximum instead. Measure how the floating payout changes when fixings are removed.

With a single terminal fixing the floating claim pays zero under this convention. If inception spot is also a fixing the result changes.

### 27 · Derivatives and Stochastic Control

**Stochastic control** · PDF 474–481 · [Notebook 07 · Optimize a passport policy](07_Exotics.ipynb)

In this two-action toy model a holder chooses a stock position before each fair up or down move and retains positive terminal trading wealth. Backward induction maximizes expected continuation, with an optional limit on position changes. Cash earns zero.

Opening a position consumes one change. In this symmetric additive walk a constant full position is already optimal. The result can change when volatility depends on state or changing position costs money.

### 28 · Miscellaneous Exotics

**Exotic triggers** · PDF 482–501 · [Notebook 07 · Add a clock or reset the strike](07_Exotics.ipynb)

A Parisian trigger requires consecutive time below a barrier. A forward-start contract sets the strike later. A realized-volatility payoff depends on squared returns. All three can use the same underlying paths.

Distinguish consecutive from cumulative time. The clock resets above the barrier. A volatility payoff needs an explicit return and annualization convention.

### 29 · Equity and FX Term Sheets

**Contract validation** · PDF 502–527 · [Notebook 07 · Translate a term sheet into tests](07_Exotics.ipynb)

Consider an illustrative note returning 100 at maturity plus up to 8 for the fraction of weekly closes in [90,110]. A second example sets a put premium payable only when the put finishes in the money.

Test inclusive endpoints and payment timing explicitly. The note assumes no issuer default. The contingent premium is conditional on the same event as the payout.

## Part III · Fixed income and derivatives

**PDF 528–657**

The curve determines discounting while the dynamic model determines future reset and exercise distributions. A fit to all current maturities does not identify future volatility. Separate the deterministic cash-flow schedule, current term structure, scenario generator and exercise logic. Rate conventions and day counts belong in the contract.

### 30 · One-factor Interest Rate Modeling

**Short-rate model** · PDF 530–545 · [Notebook 08 · Price a discount bond from a short rate](08_Fixed_Income.ipynb)

In the Vasicek model the short rate reverts to a long-run level with additive noise. Integrating the Gaussian short rate gives an exponential-affine bond price. Vary the current rate and compare the resulting curves.

These are risk-neutral parameters. Re-estimate the physical drift separately for stress simulations. Gaussian rates can cross zero.

### 31 · Yield Curve Fitting

**Curve calibration** · PDF 546–553 · [Notebook 08 · Fit a deterministic shift](08_Fixed_Income.ipynb)

Add a deterministic shift to the Gaussian rate so modeled discount factors exactly match the input curve. Infer the piecewise-constant shift as the change in the log price ratio per interval.

Exact calibration resolves today’s price mismatch but leaves future curve dynamics untested. Monitor the time variation of fitted shifts.

### 32 · Interest Rate Derivatives

**Rates option** · PDF 554–573 · [Notebook 08 · Value a caplet and a floorlet](08_Fixed_Income.ipynb)

Convert discount factors into a simple forward rate. Under a lognormal forward model, multiply the undiscounted option value by notional, accrual fraction and payment-date discount factor.

The fixing is at year one and payment at 1.25. A lognormal model here needs positive forward and strike. The parity check catches discount and accrual mistakes.

### 33 · Convertible Bonds

**Relative value** · PDF 574–591 · [Notebook 08 · Separate a convertible into legs](08_Fixed_Income.ipynb)

With conversion only at maturity, zero coupons, no default and one share per bond, the payoff is the larger of par and stock. This equals a discount bond plus a call. Add an issuer call constraint as a separate scenario.

Immediate conversion protects the holder against a call below parity in this scenario. Credit, coupon, dilution and notice-period features require joint repricing.

### 34 · Mortgage-backed Securities

**Cash-flow risk** · PDF 592–601 · [Notebook 08 · Model mortgage runoff](08_Fixed_Income.ipynb)

Apply scheduled amortization, then convert an annual prepayment rate into a monthly probability on remaining principal. Compare speeds using a ramp to 6% annual prepayment by month 30.

Faster prepayment accelerates principal and removes future coupons. This deterministic speed stress omits refinancing incentives, seasoning beyond the ramp and defaults.

### 35 · Multi-factor Interest Rate Modeling

**Factor exposure** · PDF 602–614 · [Notebook 09 · Identify the drivers of a curve](09_Curve_Factors.ipynb)

A level move and a slope move produce changes across maturities that one common shock cannot capture. Use the eigensystem of the covariance matrix to recover dominant directions.

Project key-rate sensitivities onto both factors. Eigenvector signs are arbitrary. A stable two-factor fit in generated data offers no assurance that historical loadings will persist.

### 36 · Empirical Behavior of the Spot Interest Rate

**Time-series model** · PDF 616–629 · [Notebook 09 · Estimate mean reversion](09_Curve_Factors.ipynb)

Use a discrete autoregression as the exact one-step representation of an Ornstein–Uhlenbeck short rate. Estimate a persistence coefficient, translate to an annual speed and inspect subsamples.

The level and speed are unstable near a unit root. A missing speed flags a fit outside the stationary mean-reverting range. These estimates describe historical dynamics.

### 37 · The Heath, Jarrow & Morton and Brace, Gatarek & Musiela Models

**Rate simulation** · PDF 630–646 · [Notebook 09 · Distinguish HJM and market-model forwards](09_Curve_Factors.ipynb)

For a constant one-factor instantaneous forward volatility, HJM drift under the money-market measure equals volatility squared times time to maturity. Under its own payment measure a single lognormal simple forward has zero drift. Simulate each convention separately.

Do not combine these as one joint path without changing measure. A multi-rate market model requires drift adjustments and correlations for the common numeraire.

### 38 · Fixed-income Term Sheets

**Reset logic** · PDF 648–656 · [Notebook 09 · Process a range note and amortizing swap](09_Curve_Factors.ipynb)

Select the range midpoint using the first half of a rate history and evaluate occupancy on the second half. For an amortizing swap reduce future outstanding principal after low-rate fixings. These are simplified decision and cash-flow examples.

The range is chosen before scoring. The notional update happens after the current coupon. For a price, model the selection rule and discount the resulting cash flows consistently.

## Part IV · Credit, crashes and control failures

**PDF 658–765**

Structural models tie default to asset value. Intensity models specify the default clock. Rating migration can produce losses even without a default. A market risk book also needs explicit joint stresses and collateral timing. Historical losses alone do not reveal a missing trade or an unrecorded liability.

### 39 · Value of the Firm and the Risk of Default

**Structural credit** · PDF 660–668 · [Notebook 10 · Infer firm value from equity](10_Credit.ipynb)

With a single zero-coupon debt maturity, equity resembles a call on firm assets. Solve simultaneously for firm value and volatility using equity value and its delta-scaled volatility. Use logs to keep estimates positive.

This probability uses pricing drift and a single maturity. Cash-flow distress before maturity or multiple debt layers change the inference.

### 40 · Credit Risk

**Credit valuation** · PDF 670–694 · [Notebook 10 · Add recovery and migration](10_Credit.ipynb)

Assume constant default intensity, with recovery of a fraction of par paid at maturity. Contrast that price with a physical three-state migration chain. The default state absorbs all subsequent probability.

Recovery paid at default has different discounting. The chain and intensity here serve different purposes and are not calibrated to one another.

### 41 · Credit Derivatives

**Credit derivatives** · PDF 696–720 · [Notebook 10 · Price protection and stress dependence](10_Credit.ipynb)

The simplified CDS spread balances discounted quarterly premium payments against protection at quarter end. A one-factor Gaussian copula then generates correlated defaults for a pool of 100 equal names.

Holding single-name probability fixed does not hold tranche risk fixed. Review joint tail dependence, recovery correlation and premium accrual before using a hedge ratio.

### 42 · RiskMetrics and CreditMetrics

**Risk aggregation** · PDF 722–729 · [Notebook 10 · Update market and credit risk](10_Credit.ipynb)

An exponentially weighted second moment reacts quickly to price shocks. A CreditMetrics-style migration calculation revalues a bond by end-of-year rating. Preserve the full distribution for discrete outcomes.

A rare default can sit beyond a chosen quantile. Keep both state marks and default loss visible. Historical volatility responds to a shock after the fact.

### 43 · CrashMetrics

**Crash hedge** · PDF 730–750 · [Notebook 10 · Buy protection under a budget](10_Credit.ipynb)

Enumerate spot crashes including the unchanged market. Compare a stock with stock plus put positions expiring at the scenario date. Choose the lowest worst loss subject to a premium budget, accounting for financed premiums.

The worst loss is bounded only on these scenarios. Add pre-expiry volatility shifts, wider markets and collateral calls before interpreting the hedge as protection.

### 44 · Derivatives **** Ups

**Operational control** · PDF 752–765 · [Notebook 10 · Enforce independent limits](10_Credit.ipynb)

The case histories point to leverage, opaque exposures and insufficient liquid resources. Test a small control function on independent risk inputs before accepting a proposed position.

This is a control design exercise. Reconciliation should come from an independent record. A position limit alone misses the timing of margin calls.

## Part V · Market imperfections, volatility and control

**PDF 766–1209**

Most refinements change a price, hedge, position size or failure condition. A forecast of a larger move may support an option position only after premium, skew, time decay and feasible hedge costs are estimated. Later chapters change the objective itself. The best decision for a holder, a compensated trader and a firm can differ even on the same paths.

### 45 · Financial Modeling

**Model governance** · PDF 770–774 · [Notebook 11 · Reject implausible model inputs](11_Hedge_Costs.ipynb)

A pricing formula silently accepts many economically inappropriate inputs. Validate quotes against intrinsic and upper bounds before trying a volatility inversion. Keep a rejection reason.

Missing, stale or unsynchronized inputs also require checks. A solver that converges may still describe the wrong contract.

### 46 · Defects in the Black–Scholes Model

**Stress design** · PDF 776–783 · [Notebook 11 · Break an idealized assumption](11_Hedge_Costs.ipynb)

Use identical diffusion paths with and without an abrupt 20% downward jump halfway through the hedge. Recompute all deltas after the move. Compare the left tails of the short option account.

The jump is a deliberately imposed stress. It is not a calibrated distribution. Rebalancing after the discontinuity cannot erase the loss on the crossing move.

### 47 · Discrete Hedging

**Execution policy** · PDF 784–803 · [Notebook 11 · Vary hedge frequency](11_Hedge_Costs.ipynb)

For a discretely hedged option, the random quadratic contribution from gamma survives between rebalances. Start with a zero-cost simulation to isolate that effect.

More frequent rebalancing usually narrows diffusion hedge error while increasing traded volume. Compare policies under the same path sample and include inception and liquidation.

### 48 · Transaction Costs

**Cost-aware hedge** · PDF 804–832 · [Notebook 11 · Trade through a delta band](11_Hedge_Costs.ipynb)

Trade to target only if the absolute difference between current stock holdings and model delta exceeds a threshold. Compare with a fixed schedule. Include a one-way proportional charge on every stock trade.

An apparent fee saving can buy more error. This is a fixed-band experiment. The state-dependent optimum also depends on gamma, utility and liquidity.

### 49 · Overview of Volatility Modeling

**Forecast feature** · PDF 834–852 · [Notebook 12 · Compare volatility estimators](12_Volatility.ipynb)

Compare a rolling historical standard deviation with an exponentially weighted second moment and a Gaussian maximum-likelihood estimate. All estimates use past returns and can forecast only subsequent periods.

Short windows respond quickly but can whipsaw a position. An IV from an option price includes market pricing of risk. Compare like tenors before computing a spread.

### 50 · Deterministic Volatility Surfaces

**Surface diagnostic** · PDF 854–873 · [Notebook 12 · Recover local volatility from a call grid](12_Volatility.ipynb)

Use strike curvature and the maturity derivative in the Dupire relation with no dividends. Recover a known flat volatility first. Reject negative curvature instead of taking an absolute value.

The second derivative amplifies quote noise. A clean analytic grid tests the differentiation code only. Real inputs require arbitrage checks, interpolation and stable boundaries.

### 51 · Stochastic Volatility

**Stochastic pricing** · PDF 874–888 · [Notebook 12 · Simulate stochastic variance](12_Volatility.ipynb)

Use a square-root variance process with leverage correlation and full truncation in the coefficients. Update log spot with variance known at the start of each step. The coefficients are illustrative risk-neutral assumptions.

Check that discounted stock remains near its starting value within sampling error. Re-run at smaller steps to diagnose discretization and variance truncation bias.

### 52 · Uncertain Parameters

**Uncertainty bounds** · PDF 890–901 · [Notebook 12 · Switch volatility by curvature](12_Volatility.ipynb)

When model volatility can vary between bounds, a long convex claim has lower value at the low bound. Use explicit finite differences to choose volatility by gamma at each point. Compare against constant-volatility calls.

For a butterfly or a capped payoff gamma changes sign. Apply the switching rule to the combined payoff because adding standalone bounds generally gives an overly wide interval.

### 53 · Empirical Analysis of Volatility

**Out-of-sample estimation** · PDF 902–909 · [Notebook 12 · Validate a volatility forecast](12_Volatility.ipynb)

Use nonoverlapping blocks of 21 log returns, estimate persistence and innovation scatter on the first two thirds and compare a one-block forecast with persistence on later data.

The volatility proxy is noisy and the test sample is small. A lower error on one sequence does not establish a robust option trading edge.

### 54 · Stochastic Volatility and Mean-variance Analysis

**Static hedge** · PDF 910–920 · [Notebook 12 · Minimize remaining hedge variance](12_Volatility.ipynb)

Regress a discretely monitored up-and-out payoff on two vanilla payoffs under the stochastic variance scenario. Hold the fitted weights fixed and report residual dispersion on separate paths.

Path dependence leaves an unhedgeable residual for a terminal-only basis. This projection measures variance reduction. It leaves entry costs and position limits to a further execution test.

### 55 · Asymptotic Analysis of Volatility

**Asymptotic check** · PDF 922–934 · [Notebook 12 · Test the fast-reversion approximation](12_Volatility.ipynb)

With initial variance above its long-run level, integrate expected mean-reverting variance over one year. Compare a call using that average with the leading fast-reversion limit and a path simulation. This is a leading-order diagnostic.

The average-variance shortcut ignores leverage and nonlinear averaging. Check sampling error before interpreting small discrepancies. Higher-order corrections are outside this example.

### 56 · Volatility Case Study: The Cliquet Option

**Structured payoff** · PDF 936–947 · [Notebook 12 · Reset a cliquet](12_Volatility.ipynb)

Apply local floors and caps before summing annual returns. Compare a five-reset structure with a single cap on total return using identical innovations. The cap interacts with the return distribution at each reset.

The same maximum payout does not imply the same sensitivity. Stress forward skew as well as volatility level before using a flat-volatility quote for this product.

### 57 · Jump Diffusion

**Jump pricing** · PDF 948–959 · [Notebook 13 · Simulate compensated jumps](13_Jumps.ipynb)

A compound Poisson log jump has a nonzero expected proportional move. Subtract its intensity times that mean in the diffusion drift so discounted stock remains a martingale under the pricing model.

One stock hedge cannot span both diffusive moves and random jump sizes. Test sensitivity to jump frequency separately from the size distribution.

### 58 · Crash Modeling

**Scenario control** · PDF 960–972 · [Notebook 13 · Stress a delta-neutral book](13_Jumps.ipynb)

Instantly reprice a short at-the-money call hedged with stock. Shock spot and volatility together, with no passage of time. Compare with a static protective put under identical conditions.

The jump scenario has no assigned probability. The net change includes the initial put mark. A real liquidation may face a wider spread or suspended trading.

### 59 · Speculating with Options

**Option entry filter** · PDF 974–989 · [Notebook 13 · Distinguish a forecast from a quote](13_Jumps.ipynb)

A speculative buyer cares about the physical distribution of terminal wealth. Hold the ask fixed, vary assumed physical drift, discount the payoff and report both the mean edge and the chance of losing money.

A positive conditional mean can coincide with frequent losses. The assumed drift is unobserved. Notebook 20 uses a separate long-straddle experiment to isolate volatility exposure.

### 60 · Static Hedging

**Hedge construction** · PDF 990–1008 · [Notebook 13 · Fit a static strip](13_Jumps.ipynb)

Approximate a digital payout with cash, stock and a finite set of vanilla calls. Fit on one spot grid and score on an offset, denser grid. Penalize extreme weights to reduce sensitivity to quote errors.

Least squares reduces average error and can leave a large error near the strike. Include lot sizes, quoted spreads and a worst-loss test when choosing a strip.

### 61 · The Feedback Effect of Hedging in Illiquid Markets

**Liquidity guard** · PDF 1010–1024 · [Notebook 13 · Model hedge feedback](13_Jumps.ipynb)

Suppose a price move triggers dealer hedging that produces another move proportional to aggregate gamma. A linear fixed point amplifies a shock by 1/(1 − impact × sensitivity). This is a local approximation to feedback.

The iteration breaks down at unit gain. Treat an unstable estimate as a liquidity warning. The simple coefficient is illustrative and has no order-book calibration.

### 62 · Utility Theory

**Objective design** · PDF 1026–1033 · [Notebook 14 · Compute certainty equivalents](14_Allocation.ipynb)

Convert uncertain terminal wealth to the sure wealth with equal expected utility. Compare logarithmic and power utility across position sizes with the same asymmetric return scenarios.

An optimizer answers the objective supplied to it. Restrict wealth to positive values for log utility and examine sensitivity to the least reliable probability.

### 63 · More About American Options and Related Matters

**Exercise policy** · PDF 1034–1054 · [Notebook 14 · Compare exercise preferences](14_Allocation.ipynb)

An unhedged holder with restricted resale may maximize utility under a physical distribution. At one decision time, compare the certainty equivalent of waiting with exercising now. Also report the European market continuation value.

This is a two-date decision with fixed background wealth in discounted units. If resale is possible, include the executable bid as an alternative to exercise.

### 64 · Advanced Dividend Modeling

**Corporate actions** · PDF 1056–1065 · [Notebook 14 · Stress discrete dividends](14_Allocation.ipynb)

Use a cash-dividend jump condition at the midpoint of the finite-difference grid. Compare a known payout with a two-point mixture of possible payouts. The mixture assumes the regime is fixed and pricing probabilities are given.

The option value after a discrete event is sampled at the reduced spot. Do not also apply the same cash dividend as a continuous yield.

### 65 · Serial Autocorrelation in Returns

**Signal validation** · PDF 1066–1071 · [Notebook 14 · Check persistent directions](14_Allocation.ipynb)

In a symmetric two-state walk the probability of repeating the last sign is 1/2 + φ. The lag-one correlation equals 2φ. Compare that identity with a simulated series, then run a trailing sign rule on a separate synthetic price history.

Sign prediction can create heavy turnover. Empirical sign persistence may be unstable and short-lived, particularly after a one-session execution delay.

### 66 · Asset Allocation in Continuous Time

**Capital allocation** · PDF 1072–1081 · [Notebook 14 · Solve a continuous allocation benchmark](14_Allocation.ipynb)

For constant parameters and power utility, an unconstrained diffusion benchmark uses inverse covariance times excess drift divided by risk aversion. Fit a long-only version with a cash residual and test sensitivity to expected return.

The unconstrained position may imply borrowing. The constrained solution changes the optimization itself. Rebalancing costs and nonstationary drift invalidate a literal continuous implementation.

### 67 · Asset Allocation under Threat of a Crash

**Horizon control** · PDF 1082–1096 · [Notebook 14 · Reduce exposure near a crash deadline](14_Allocation.ipynb)

Compare the log-optimal weight with the chapter’s conservative half-bound construction for at most one crash. The remaining risk-free growth floor requires exposure to fall as time runs out.

The half-bound is a feasible example under the specified model. It is not the full optimal policy. Multiple crashes, a larger loss or abrupt parameter changes alter the guarantee.

### 68 · Interest-rate Modeling Without Probabilities

**Scenario valuation** · PDF 1098–1118 · [Notebook 15 · Build a yield envelope](15_Rate_Bounds.ipynb)

Bound each quarterly change in the short rate and enumerate up and down moves. Discount along each history and extract minimum and maximum zero yields. This is a discrete version of a bounded rate-of-change model.

The width is conditional on the chosen move bounds. These extremes have no statistical confidence level. Intermediate moves could matter for nonlinear products.

### 69 · Pricing and Optimal Hedging of Derivatives, the Non-probabilistic Model Cont’d

**Portfolio optimization** · PDF 1120–1137 · [Notebook 15 · Find a minimax static hedge](15_Rate_Bounds.ipynb)

Fit a fixed price and a hedge using a shorter discount bond. Minimize the largest absolute error in the three-year discount factor across the allowed histories. Joint evaluation preserves offsetting exposures.

This is a pathwise discount-factor tracking problem. An executable hedge also needs the quoted price of the two-year bond, funding and a reinvestment convention.

### 70 · Extensions to the Non-probabilistic Interest-rate Model

**Rate stress** · PDF 1138–1149 · [Notebook 15 · Add a target curve and liquidity shocks](15_Rate_Bounds.ipynb)

Center feasible paths on a rising forward curve. Pull deviations toward zero between shocks. Then widen the allowed innovations and add an adverse discrete rate jump halfway through the horizon.

Changing the permitted dynamics changes both endpoints. Liquidity costs can be added to the hedge objective. Do not interpret the midpoint as a uniquely fair price.

### 71 · Modeling Inflation

**Inflation scenario** · PDF 1150–1160 · [Notebook 16 · Discount an indexed cash flow](16_Special_Cases.ipynb)

An index-linked payment grows with cumulative inflation and discounts at nominal rates. Joint shocks matter because the two exponentials multiply. Simulate correlated cumulative log changes over a five-year horizon.

These means describe selected scenarios. Pricing needs market-consistent joint dynamics, a publication lag, an index base and any deflation floor.

### 72 · Energy Derivatives

**Commodity model** · PDF 1162–1171 · [Notebook 16 · Infer convenience yield and stress spikes](16_Special_Cases.ipynb)

Back out net convenience yield from the forward curve under a simple storage model. Add a mean-reverting short component and a slower equilibrium factor to a synthetic log spot, then shock the prompt market.

This illustrative two-speed process is not a calibration of a specific energy market. Delivery location, storage limits, seasonality and potentially nonpositive prices can break log models.

### 73 · Real Options

**Real options** · PDF 1172–1181 · [Notebook 16 · Value a decision to abandon](16_Special_Cases.ipynb)

Project profits follow a discrete random walk. Compare committing to operate for ten periods with a right to close permanently before the current cash flow. Backward induction selects continuation or salvage at each node.

The option is a management decision. The assumed transition weights and discount rate are illustrative. Project risk may be impossible to replicate with traded assets.

### 74 · Life Settlements and Viaticals

**Actuarial valuation** · PDF 1182–1195 · [Notebook 16 · Discount contingent policy cash flows](16_Special_Cases.ipynb)

Use synthetic annual conditional mortality probabilities to derive survival, end-of-year benefit payments and beginning-of-year premium costs for a finite-term portfolio. No individual data are used.

The model assumes no lapse, no benefit after year 30 and a fixed discount rate. Systematic longevity changes are not diversified away by adding more policies.

### 75 · Bonus Time

**Governance diagnostic** · PDF 1196–1208 · [Notebook 16 · Identify incentives to inflate risk](16_Special_Cases.ipynb)

A payout based only on positive profits rewards dispersion even when the mean is zero. Compare its value at different risk levels with the retained result for the firm. Add a downside penalty to study incentive design.

A favorable headline metric can reward undesirable tail exposure. Inspect the bot’s optimization target, loss distribution and independent position limits together.

## Part VI · Numerical methods and programs

**PDF 1210–1337**

Use a tractable price as a reference, then add one difficulty at a time. Finite differences expose boundary conditions and permit backward decisions. Simulation handles path features and high dimensionality. Quadrature works well with few integration variables. Keep independent control prices and test the scale of numerical error against the economic decision.

### 76 · Overview of Numerical Methods

**Solver choice** · PDF 1212–1218 · [Notebook 17 · Select a numerical method](17_Grids.ipynb)

Use an analytic European put as a control. Price it by lattice, finite differences and discounted simulation. Compare deterministic error and Monte Carlo sampling uncertainty on the same scale.

Low-dimensional exercise decisions favor backward methods. Multi-asset terminal payoffs are convenient to simulate. Always compare the error with the size of the trading threshold.

### 77 · Finite-difference Methods for One-factor Models

**Price convergence** · PDF 1220–1247 · [Notebook 17 · Refine an explicit grid](17_Grids.ipynb)

Discretize spot from zero to three strikes and use centered differences in the interior. The explicit diffusion stability restriction forces time steps to grow approximately with the square of the number of spot intervals.

The guard in models.py checks the explicit time step for this example. Revisit monotonicity, boundaries and grid extent for other parameter settings.

### 78 · Further Finite-difference Methods for One-factor Models

**Exercise solver** · PDF 1248–1272 · [Notebook 17 · Compare implicit time stepping](17_Grids.ipynb)

The theta scheme weights the new and old spatial operators. Use theta one for backward Euler and one half for Crank–Nicolson. Approximate exercise by projecting onto payoff after each step. Compare with a refined exercise tree.

Time refinement eventually hits spatial error. Exercise projection is a splitting approximation. A full complementarity solver can improve boundary accuracy. Notebook 14 demonstrates a dividend jump.

### 79 · Finite-difference Methods for Two-factor Models

**Two-factor grid** · PDF 1274–1283 · [Notebook 17 · Check a mixed derivative in two dimensions](17_Grids.ipynb)

Use the exchange option with no dividends. In log spots the covariance multiplies the mixed derivative. Price on a square explicit grid using a linear far-field boundary and compare with the exact exchange formula. Equal interest rates cancel in the exchange value, so set both to zero.

Only the interior point is compared. The remote boundaries use intrinsic values and the mixed stencil may lose monotonicity. Refine the mesh and widen the domain before extending to extreme correlations.

### 80 · Monte Carlo Simulation

**Monte Carlo pricing** · PDF 1284–1305 · [Notebook 18 · Generate a basket and its delta](18_Simulation.ipynb)

Use a Cholesky factor to generate correlated normal shocks. Compute pathwise delta and compare with a centered spot bump using common random numbers. The basket contains two equally weighted assets.

Common shocks isolate the bump effect. Discontinuous payoffs can defeat a naive pathwise derivative. Validate the correlation matrix before factorization.

### 81 · Numerical Integration

**Numerical integration** · PDF 1306–1314 · [Notebook 18 · Integrate a call three ways](18_Simulation.ipynb)

Integrate the one-dimensional discounted call payoff against a standard normal density. Compare a uniform quadrature grid, independent sampling and a scrambled Halton sequence. Use an exact call for scale.

One randomization does not establish a convergence rate. Grid integration is efficient here because the dimension is one. Compare independent scrambles for the basket below.

### 82 · Finite-difference Programs

**Numerical implementation** · PDF 1316–1330 · [Notebook 18 · Test a forward probability grid](18_Simulation.ipynb)

Implement the forward diffusion equation as mass transport on a log-price grid with drift. Compare the resulting expected payoff with a backward spot-grid price. Outflow is absorbed at the computational boundaries.

Mass conservation catches several boundary and indexing mistakes. The other grid examples in Notebooks 12, 14 and 17 cover volatility switching, cash jumps and exercise. This is a Python selection from the program topics.

### 83 · Monte Carlo Programs

**Exercise and sampling** · PDF 1332–1337 · [Notebook 18 · Cross-check basket and American simulations](18_Simulation.ipynb)

Compare basket prices across twelve independent plain and scrambled Halton runs. For a put with monthly exercise dates, regress discounted continuation on a polynomial of moneyness and evaluate the learned rule on fresh paths.

A monthly stopping rule has fewer opportunities than an American claim. Monte Carlo uncertainty, basis choice and a suboptimal policy all contribute to the gap. Avoid scoring on the path set used to train.


## Appendix and reference material

**Appendix A · PDF 1338–1349.** The reusable mathematical tools are discounting, log returns, expectations, variance and Taylor expansion. [Notebook 18](18_Simulation.ipynb) measures the error from omitting gamma as the spot shock grows. [Notebook 01](01_Markets.ipynb) checks the role of squared changes under Brownian scaling.

**Bibliography · PDF 1350–1371.** The bibliography provides further reading. The experiments rely on the book as the source of the chapter topics and on explicitly stated simulation choices. The bibliography’s external works have not been independently reproduced.

**Index · PDF 1372–1401.** Use the index for concepts that recur across volumes. Use [sections.csv](sections.csv) to jump to a numbered section in this particular PDF and [chapters.csv](chapters.csv) to find the runnable chapter example.

## Coverage limits

These examples demonstrate central techniques rather than reproducing every derivation, figure, contract or program. In particular, the work includes a single forward under its own measure, a leading fast-reversion approximation, simplified controls and selected grid schemes. It leaves a full multi-forward market simulation, every asymptotic correction, full state-dependent optimal control and many specialized term-sheet cases outside the implemented set. Subjective chart readings are separated from mechanical proxies. A valuation diagnostic alone cannot justify an order.
