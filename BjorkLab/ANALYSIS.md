# Chapter analysis

PDF pages 1–14 supply front matter. Chapters 1–26 connect replication and measure changes to contracts, control and term structures. Pages 410–467 support the examples through integration, conditional probability and martingales, including stopping. Pages 468–481 contain references and index material. The scan repeats printed page 209. Examples omit proof reconstruction, full consumption optimization, full curve calibration and joint market-model simulation.

PDF positions count the cover as page one. These are selected original experiments and adaptations. The bot rules are research choices. Common pricing, data and chart helpers come from the companion Wilmott lab.


## Currency exposure and replication

[Ch. 1–2 · PDF 15–39](01_Replication_and_state_prices.ipynb)

A future foreign payment has a domestic cost that rises with the exchange rate. Model one period with two possible spot values and solve for stock and cash that reproduce a call in both states.

This example sets the foreign rate to zero. Use the foreign money account when foreign carry is nonzero.

## State prices and discount factors

[Ch. 3 · PDF 40–49](01_Replication_and_state_prices.ipynb)

Solve the dual system. State prices must value every traded payoff consistently. Dividing by physical probabilities yields a stochastic discount factor.

Screen inconsistent marks before valuing claims. A state with negative price violates positivity in this complete frictionless example.

## Predictable stochastic sums

[Ch. 4 · PDF 50–75](02_Stochastic_calculus.ipynb)

Left endpoint holdings use only information already observed. Right endpoint holdings see the increment. Their gain difference is exactly realized quadratic variation.

Lag the signal before multiplying it by a realized price change. A forward-looking convention manufactures a positive gain here.

## SDE simulation and backward valuation

[Ch. 5 · PDF 76–93](02_Stochastic_calculus.ipynb)

Use shared increments for Euler and exact geometric diffusion updates. Compare terminal errors as the grid becomes finer. Solve the backward pricing equation as a separate check.

Discretization and sampling error are distinct. A good first moment can conceal a poor pathwise hedge.

## Portfolio gains

[Ch. 6 · PDF 94–101](03_Self_financing_and_Greeks.ipynb)

Rebalance stock against a cash account at zero interest. The change in wealth must equal the old stock holding times the spot change before fees.

An external deposit can mask losses. Reconcile stock, cash and fees on every fill.

## Replication price and early exercise

[Ch. 7 · PDF 102–124](03_Self_financing_and_Greeks.ipynb)

Recover the volatility that explains a quote, then compare American and European lattice values. For positive rates and zero dividends early exercise of a plain call sacrifices time value.

Check exercise style before inverting an option quote. The inferred volatility is model dependent.

## Spanning, parity and curvature

[Ch. 8–9 · PDF 125–146](03_Self_financing_and_Greeks.ipynb)

A single stock spans local spot risk. A second option adds curvature exposure. Solve for its holding by matching gamma, then use shares to match remaining delta. Compare instantaneous price jumps with no passage of time.

Avoid dividing by tiny gamma. The paper desk caps option units and measures residual error after delayed fills.

## Changing probability weights

[Ch. 10–11 · PDF 147–182](04_Martingale_valuation.ipynb)

Under a physical drift of 9%, weight simulated outcomes with an exponential likelihood ratio. Check unit mass and the discounted spot before applying the weights to a nonlinear claim.

Large drift changes concentrate the weights. Monitor effective sample size and avoid interpreting the pricing measure as a return forecast.

## Two routes to Black–Scholes

[Ch. 12 · PDF 183–188](04_Martingale_valuation.ipynb)

Use the same shocks in a direct risk-neutral simulation. Compare discounted means, standard errors and the exact price.

The two estimators share shocks. Use paired differences for a formal comparison.

## Risk factors and market prices

[Ch. 13–14 · PDF 189–218](05_Incomplete_markets.ipynb)

Rows map traded returns to Brownian risk factors. Solve for factor prices from excess drifts and hedge a target exposure with the transposed matrix. The norm of the market price vector gives the instantaneous maximum Sharpe ratio in this model.

Monitor conditioning as well as rank. Near-collinear instruments demand large positions and amplify quote noise.

## Unspanned shocks

[Ch. 15 · PDF 219–239](05_Incomplete_markets.ipynb)

Remove the second instrument. Least squares minimizes residual exposure. Several factor prices now fit the traded drift and assign different risk adjustments to the claim.

Set an explicit residual-risk budget. A hedge projection alone cannot select a unique price for the missing factor.

## Dividends and currency carry

[Ch. 16–17 · PDF 240–268](06_Carry_and_path_dependence.ipynb)

A continuous yield changes the prepaid forward. Foreign interest plays the same role for an exchange rate quoted as domestic units per foreign unit. Test parity across carry scenarios.

A discrete cash dividend needs an event date and a jump convention. Do not silently convert it to a constant yield.

## Barriers and running minima

[Ch. 18 · PDF 269–285](06_Carry_and_path_dependence.ipynb)

A terminal price alone cannot determine a barrier hit or a floating-strike lookback payoff. Reprice identical paths under nested observation calendars.

Persist the running minimum across process restarts. Daily sampling can miss intraday barrier hits.

## Utility and trading penalties

[Ch. 19 · PDF 286–316](07_Optimal_control.ipynb)

For constant opportunities and power utility the unconstrained risky weight is excess drift divided by risk aversion and variance. A separate discrete quadratic regulator smooths inventory around a target by penalizing changes. Work backward from a terminal inventory penalty.

The regulator uses a quadratic penalty and deterministic inventory. Its target is illustrative. Utility weights are highly sensitive to drift uncertainty.

## Par swaps and duration

[Ch. 20 · PDF 317–330](08_Bond_risk.ipynb)

Bootstrap intuition starts with discount factors. Set fixed coupons so their present value matches the floating leg of a spot-starting swap. Check the duration approximation under a parallel shift.

Convexity matters for large shifts. A single duration cannot cover curve twists or separate discount and projection curves.

## Short-rate valuation

[Ch. 21–22 · PDF 331–354](08_Bond_risk.ipynb)

Under pricing dynamics, bond prices average pathwise discount factors. Compare Gaussian mean reversion with its affine solution, a Gaussian model without reversion and square-root diffusion. Use the same random draws.

These are illustrative dynamics with different drifts. The CIR floor introduces bias. A time-dependent drift would be needed to fit an arbitrary initial curve in an extended Gaussian model.

## HJM drift and rolling tenor

[Ch. 23 · PDF 355–362](09_Forward_measures.ipynb)

With one deterministic volatility function the risk-neutral drift equals volatility times its maturity integral. In time-to-maturity coordinates the forward curve also rolls toward shorter tenors.

Keep the roll term separate from the volatility restriction. Adding it twice changes projected carry.

## Changing numeraire

[Ch. 24 · PDF 363–382](09_Forward_measures.ipynb)

Switch from cash to a maturity bond by weighting scenarios by normalized discount factors. Compare two valuations of a call on a longer bond.

The identity checks weighting on a toy joint distribution. A calibrated interest-rate model must also reproduce observed initial bonds.

## Caplets and swaptions

[Ch. 25 · PDF 383–403](09_Forward_measures.ipynb)

Use lognormal forward quotes under the respective payment and annuity measures. A caplet scales by accrual and payment discount. A payer swaption scales by the fixed-leg annuity.

The historical LIBOR framework supplies single-curve examples. These marginal calculations do not calibrate a joint forward-rate or swap-rate process.

## Forwards and futures

[Ch. 26 · PDF 404–409](09_Forward_measures.ipynb)

For a payoff delivered at maturity the forward delivery price is a discount-weighted average. Idealized continuous settlement gives the futures quote as the unweighted pricing expectation. Isolate the covariance term.

The sign changes with covariance. Check settlement and collateral terms before treating the difference as a pricing discrepancy.

## Delayed hedges with financing

[Ch. 6–12 · PDF 94–188](10_Hedging_bot.ipynb)

Sell one at-the-money European call per 42-session cycle. A second call has strike 102.5% of entry spot. Target its gamma ratio capped at two units and hedge residual delta with stock. Orders fill next close, leaving the initial interval unhedged. Cash accrues at 3%. Both calls settle in cash at expiry.

Compare dispersion, worst cycle and costs together. Stock trades pay 3 bp. Fixed 22% volatility sets both marks and Greeks. Synthetic quotes, fractional positions, symmetric funding and absent margin make these replication errors unsuitable as attainable returns. Incomplete final cycles are omitted.
