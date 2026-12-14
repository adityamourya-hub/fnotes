# Chapter analysis

PDF pages 1–17 provide the front matter. Chapters 1–23 connect interfaces to pricing, then returns to risk budgets. Pages 390–443 supply implementation and mathematical appendices. The experiments draw on Greeks, lattice structure, moments, innovation laws and stability. Pages 444–459 are reference material. Legacy software, optical design, alternative American approximations, implied trees, full EM, Hessian inference and every GARCH variant are outside the executable selection.

PDF positions count the cover as page one. These are selected original experiments and adaptations. The bot rules are research choices. Common pricing, data and chart helpers come from the companion Wilmott lab.


## From a spreadsheet to a price

[Ch. 1–4 · PDF 18–58](01_Pricing_interfaces.ipynb)

Levy separates the client, calling convention, object interface and financial calculation. This Python adapter uses named arguments for direct calls and an allowlist for late dispatch. Check the same contract through both routes before trusting a spreadsheet import.

Reject invalid tenors before routing. This demonstrates the boundary in Python. It omits the historical DLL, VBA and COM build process.

## Constrained allocation

[Ch. 5 · PDF 59–68](01_Pricing_interfaces.ipynb)

The optimization interface can separate a solver from its objective. Minimize portfolio variance under a budget constraint using a fixed training window.

Re-estimate after a covariance shift. Synthetic peers deliberately share risk. The optical optimization example has no trading role.

## Data interchange and wrappers

[Ch. 6–7 · PDF 69–91](01_Pricing_interfaces.ipynb)

Parse a local XML quote, convert units and pass it into the same library. This mirrors the separation between transformations and a native wrapper.

Check timestamps and instrument identity in a real feed. This fixture covers field conversion only.

## Brownian increments and log drift

[Ch. 8 · PDF 92–101](02_Diffusion_and_valuation.ipynb)

The quadratic variation term subtracts half the variance from log drift. Reuse the shocks to isolate its impact on the expected terminal spot.

A small drift error compounds in a simulated inventory forecast. Check the first moment before pricing.

## Parity, implied volatility and barriers

[Ch. 9 · PDF 102–130](02_Diffusion_and_valuation.ipynb)

Compare analytic call and put values, invert one premium and partition paths by whether they breach a down barrier. A barrier depends on the entire monitored history.

Finer monitoring can knock out more contracts. Use the contract calendar when comparing a price with a dealer mark.

## Trees, extrapolation and finite differences

[Ch. 10 · PDF 131–235](03_American_exercise.ipynb)

Early exercise replaces a continuation value by intrinsic value where exercise dominates. Compare a recombining tree and three time schemes on the same put. The explicit step needs a fine time grid. Projection after a grid step approximates the exercise constraint.

Check grid dispersion against the quote spread. The perpetual limit removes expiry. Regression gives a feasible discrete exercise policy and has both sampling and policy error. Extrapolation can amplify lattice oscillations.

## Randomized Sobol and Monte Carlo

[Ch. 11 · PDF 236–261](04_Simulation_and_baskets.ipynb)

Generate independent batches of pseudo-random and scrambled low-discrepancy uniforms. Compare root mean squared pricing error against the same analytic value.

Use independent scrambles for error estimates. A smooth one-factor result may disappear for high-dimensional exercise rules.

## Correlated exercise

[Ch. 12 · PDF 262–288](04_Simulation_and_baskets.ipynb)

A basket put combines diversification and an exercise right. Generate correlated shocks via Cholesky factors and compare maturity exercise with an independent regression policy on the basket level.

Stress correlation before setting basket limits. Compressing all assets to one level loses information about dispersion and can weaken the stopping policy.

## Regression and missing observations

[Ch. 13 · PDF 289–301](05_Data_quality.ipynb)

Hide a subset of training returns. Conditional means can recover a missing observation more accurately than a constant while shrinking variance. A Gaussian EM update adds residual variance back into the second moment.

The closed-form conditional update assumes one missing field and random deletion. Never fill an execution price with a fitted return.

## Microstructure and stale quotes

[Ch. 14 · PDF 302–315](05_Data_quality.ipynb)

Alternate bid and ask marks and delay a peer by one session. Compare autocorrelation with the original series and test the effect of clock alignment.

A reversal filter can simply trade the spread. Synchronize data availability before estimating covariance.

## GARCH and integrated persistence

[Ch. 15 · PDF 316–325](06_Variance_dynamics.ipynb)

In a squared-return recursion the sum of shock and carry coefficients controls expected variance decay under standardized innovations. Compare responses to the same initial variance jump.

The integrated case here has zero intercept. No finite decay time exists for its jump. Avoid interpreting it as a stable long-run risk estimate.

## Asymmetric updates

[Ch. 16 · PDF 326–333](06_Variance_dynamics.ipynb)

Compare symmetric, shifted-square, volatility-scaled shift and negative-return indicator updates with prior variance four. The shift changes both the location and size of the minimum.

Negative shocks can reduce the next position more than equal gains. These parameters illustrate shapes and are not jointly calibrated.

## Standardized innovation tails

[Ch. 17 · PDF 334–341](06_Variance_dynamics.ipynb)

Unit variance keeps the innovations comparable. Rescale Student and generalized error laws before comparing a one percent quantile.

A fixed variance target does not equalize downside probabilities. Compare residual tails separately.

## Conditional likelihood

[Ch. 18 · PDF 342–350](07_Likelihood_and_diagnostics.ipynb)

Use the first 319 log returns in percentage points. Fit a zero-mean recursion with nonnegative coefficients and constrain average persistence under symmetric shocks. Compare per-observation loss on a later block.

The initial variance is estimated on training data. Keep tail degrees fixed for this comparison. Do not optimize them against the reported test block.

## Recursive likelihood gradient

[Ch. 19 · PDF 351–358](07_Likelihood_and_diagnostics.ipynb)

Differentiate the next variance with respect to intercept, shock, carry and leverage. Propagate the previous derivative through the carry term. Verify the mean Gaussian score against central differences.

Run this check away from active constraints. A correct score alone gives no guarantee of a global optimum.

## GJR fitting and implementation checks

[Ch. 20–21 · PDF 359–374](07_Likelihood_and_diagnostics.ipynb)

Compare a nested symmetric fit with a leverage fit, then reproduce the filtered path using scalar updates to test the optimized implementation.

Inspect boundary solutions. A zero leverage estimate on a short sample may reflect weak identification.

## Process identification

[Ch. 22 · PDF 375–385](07_Likelihood_and_diagnostics.ipynb)

Check serial dependence in standardized residuals and squared residuals, then compare next squared shocks by prior sign.

A large residual pattern motivates a new training study. Multiple lag checks and a boundary parameter complicate significance tests.

## Principal component volatility

[Ch. 23 · PDF 386–389](08_Factor_risk.ipynb)

Rotate centered returns into orthogonal training factors, fit one variance recursion per factor and rotate the diagonal forecasts back into asset space.

Factor correlations can reappear out of sample. Monitor rotation stability before using this matrix for position caps.

## Paper portfolio

[Ch. 14–23 · PDF 302–389](09_Volatility_sizing_bot.ipynb)

Use a 25 versus 100 session moving average as an illustrative direction rule. Hold cash otherwise. Freeze Student GJR parameters after 320 closes. Filter subsequent returns and cap exposure at the smaller of one and 12% divided by annualized volatility. Compare with exponential variance and two controls.

Signals fill one close later. The last row is marked. A 20% drawdown schedules a permanent exit at the next close. A zero trade may reflect the halt or trend filter. The forecast is one step ahead and execution introduces an extra lag.
