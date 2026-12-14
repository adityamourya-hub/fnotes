# What Monte Carlo contributes to a trading system

[Guide](README.md) · [Method index](methods.csv)

The supplied 232-page scan contains 14 chapters. The text was processed with OCR. A few figures are sideways and mathematical symbols are unreliable in extracted text. The examples use original Python implementations and numerical checks. They do not reproduce every derivation, table, historical generator, calibration variant or accompanying CD program.

The opening material occupies PDF 1–16. The book then moves from probability and state dynamics to dependence, sample construction, estimator design, risk sensitivities and applications to exercise decisions. PDF 223–228 contains the bibliography and 229–232 the index. The page offset changes because some printed numbers are skipped in this scan. Use the chapter locations below.

## What the experiments found

**Sizing did not improve the net return on the default history.** The Sobol-sized bot lost 16.06%, the fixed-size trend bot lost 13.15% and buy-and-hold lost 30.11%. Their maximum drawdowns were 19.90%, 21.17% and 60.15%, respectively. The trend-only bot halted early. The two active strategies therefore have different exposure periods. This synthetic comparison provides no evidence of a live advantage.

**A small numerical difference can flip a discrete decision.** Across five Gaussian sampling designs, net returns ranged from −16.91% to −15.87%. The antithetic and Halton runs crossed the stop while the other three did not. The historical bootstrap also halted, but changes the shock distribution itself. Increasing the Sobol run’s one-way cost from 5 to 20 bp moved its loss to 17.54%. A 30% shock during an open position produced a 21.54% drawdown despite the stop.

**Similar rank dependence can disguise very different joint losses.** In Notebook 05, Kendall correlations clustered near 0.41. Conditional on one asset falling into its worst 5%, the second fell into its worst 5% about 32% of the time for Gaussian dependence, 41% for Student and 64% for Clayton. A portfolio stress test should vary the dependence family as well as individual volatilities.

**Path construction changed simulation precision.** On a 16-fixing Asian call, the standard deviation across 24 independent scrambled Sobol runs was about 0.034 for incremental paths, 0.011 for the bridge and 0.004 for the spectral construction. All three share the same Brownian covariance. This ranking is specific to the payoff and simulation size.

**The barrier example shows why a precise quote can still be wrong.** Conditioning reduced the dispersion of the gamma estimate from roughly 0.48 to 0.001 across runs. Yet both quotes accepted in Notebook 16 had negative mean simulated profit when the evaluation volatility was raised to 28%. A numerical reserve covers only one kind of uncertainty.

**The rates examples expose residual approximation error.** The estimated two-date exercise policy was worth about 90.1 bp of notional on the test sample, with a simulation standard error around 0.6 bp. Ten-step trees across rotations gave about 91.1–91.2 bp. Refine time steps, rerun independent seeds and check moment matching before treating a difference of that size as economically meaningful.

## Chapter analysis

### 00 · [A Monte Carlo position-sizing bot](00_Paper_Bot.ipynb)

**Applied research  ·  original strategy** · Chapters 2–4, 7–10 and 14

The bot follows a simple long-or-cash trend rule. Monte Carlo controls size by estimating the loss in the worst 5% of simulated five-session outcomes. The signal and budgets are original examples. The book supplies simulation techniques.

**Configure a replay**  
Set FILE to a local Date,Close CSV or use the seeded fixture. Each close compares a 15-session average with a 60-session average. A positive trend permits exposure. A 63-return volatility estimate drives scenarios with zero arithmetic drift.

**Separate signal from risk control**  
Target weight is the smaller of 80% and 2.5% divided by estimated expected shortfall, multiplied by the signal. The five-day loss model assumes a fixed holding. Rebalance at the next close, charge 5 bp on traded value and stop permanently after a 20% drawdown, exiting at the following close.

**Audit the last instruction**  
A target is a fraction of pre-fee equity. Existing holdings earn the move up to the execution close. The final instruction is pending and has no known fill price.

The replay uses fractional units, zero cash yield and no leverage. Mark the final position at the last close. A gap can exceed the budget. Compare the signal-only baseline and check Notebook 15 before interpreting any apparent advantage.

### 01 · [Design a repeatable numerical experiment](01_Experiment.ipynb)

**Ch. 1  ·  PDF 17–20  ·  print 1–4** · Chapter 1

The opening historical examples illustrate how to turn a geometric probability into an estimator. Use a known answer to expose sampling error before giving a pricing algorithm authority over a trade.

**Drop needles**  
For needle length equal to line separation, a crossing occurs when twice the normalized center distance is below the absolute sine of the angle. The probability is 2/π.

**Apply the same discipline to a call**  
Repeat independent discounted payoff estimates. Compare standard deviation across runs with a proposed pricing margin of 0.10 per unit.

The crossing estimate is unbiased for probability. Inverting it to estimate π introduces finite-sample bias. In finance, applying a nonlinear threshold to a noisy estimate can likewise change decisions.

### 02 · [Quantify error before accepting a quote](02_Error.ipynb)

**Ch. 2  ·  PDF 21–38  ·  print 5–22** · §§2.1–2.9

A discounted expectation connects pricing to numerical integration. Independent finite-variance samples give the familiar square-root error rate. A fitted model can still be biased even when its sampling interval is narrow.

**Discounted expectation and repeated intervals**  
Simulate terminal stock under risk-neutral drift. Estimate coverage against a known European value across 200 independent samples. The central limit approximation is asymptotic.

**Hedge with redundant variables**  
Use the Moore–Penrose inverse when one hedge column duplicates another. Discard singular values smaller than 1e-10 times the largest to avoid huge offsetting hedge coefficients. Train on one half of the paths and measure residual dispersion on the other half.

The pseudo-inverse picks a minimum-norm solution among equivalent fits. Unit changes or transaction costs can change the preferred portfolio. A pricing interval measures sampling uncertainty conditional on the chosen law.

### 03 · [Choose a law for the underlying](03_Dynamics.ipynb)

**Ch. 3  ·  PDF 39–46  ·  print 23–30** · §§3.1–3.8

A Brownian driver can generate radically different tail behavior under additive noise, multiplicative noise or a displacement. The state and boundary determine what a risk simulator can represent.

**Compare processes on common shocks**  
Match initial absolute diffusion at 20 price units per year to the power one half. Use zero arithmetic drift. The log correction compensates exponential convexity.

**Bessel radius and CEV**  
A three-dimensional Brownian radius is a Bessel example. For CEV, scale noise with spot raised to a power and absorb at zero on a discrete grid. Compare against the lognormal case.

A displacement shifts the lower support to minus the displacement. CEV absorption is an explicit modeling choice here. Compare stressed position sizes across plausible laws before trusting a single tail estimate.

### 04 · [Test discretization and spurious paths](04_Time_Steps.ipynb)

**Ch. 4  ·  PDF 47–55  ·  print 31–39** · §§4.1–4.4

Strong accuracy asks how close a simulated path is to its coupled reference. Weak accuracy asks how close a chosen expectation is. A small pricing bias can hide poor pathwise hedges.

**Euler, Milstein, log transform and drift correction**  
Use identical Brownian increments for all approximations. Milstein adds a centered quadratic term. The predictor corrects the drift only, preserving the Itô noise convention.

**Check the boundary**  
Increase volatility and reduce the number of steps to reveal impossible negative terminal prices.

Use the exact log step when available. If a coarse discretization crosses a forbidden boundary, refining or transforming the process is preferable to silently replacing all bad outcomes with zero.

### 05 · [Stress joint losses with copulas](05_Copulas.ipynb)

**Ch. 5  ·  PDF 56–72  ·  print 41–57** · §§5.1–5.2.3

Linear correlation does not determine joint crashes. Compare symmetric Gaussian and Student dependence, then asymmetric Archimedean examples with uniform margins. Inspect both tails.

**Gaussian and Student draws**  
Use a common chi-square scale per row to generate a Student copula. Independent scales per coordinate would change the dependence.

**Compare asymmetric dependence analytically**  
Use C(u,u) for lower joint probability and 1−2u+C(u,u) for upper joint probability. Divide by the marginal event probability. Parameters illustrate shapes and are not matched on rank correlation.

The 5% conditional frequencies are finite-threshold measures. They are distinct from asymptotic tail dependence. When U represents a return percentile the lower tail matters. For a loss percentile the direction reverses.

### 06 · [Repair a stressed correlation matrix](06_Correlation.ipynb)

**Ch. 6  ·  PDF 73–80  ·  print 59–66** · §§6.1–6.5

Changing one plausible pairwise input may invalidate the whole matrix. Compare spectral clipping, unit-vector fitting and an angular triangular factor. Every repair changes a risk assumption.

**Normalize the spectral factor**  
Replace negative eigenvalues by zero and scale the resulting rows to unit norm. Retain a factor because the repaired matrix may remain singular.

**Compare hypersphere and triangular angles**  
Treat row vectors as points on a sphere. For the triangular version, optimize three angles. Evaluate both distance from the inputs and daily risk for a fixed book.

Log the original eigenvalues and changes to stressed pairs. If certain entries are more reliable, use explicit weights. Positive semidefiniteness alone does not establish economic plausibility.

### 07 · [Audit random-number streams](07_Generators.ipynb)

**Ch. 7  ·  PDF 81–89  ·  print 67–75** · §§7.1–7.6

Chapter 7 traces the risks of weak recurrences and recommends comparing generator families. A different seed on a flawed algorithm preserves the same structural weaknesses.

**Expose short cycles**  
Compare historical toy generators. Finite precision can force even a chaotic recurrence into a predictable orbit.

**Cross-check families**  
Generate a fresh stream per run. A moment check is a diagnostic and cannot certify independence.

Record generator, seed, library version and stream partition. The tiny recurrences are demonstrations. The historical ran0–ran3 implementations are discussed in the source and omitted from the production examples.

### 08 · [Compare random and low-discrepancy designs](08_Discrepancy.ipynb)

**Ch. 8  ·  PDF 90–110  ·  print 77–97** · §§8.1–8.8

Good one-dimensional coverage can hide poor two-dimensional projections. Inspect early and late coordinates, then compare integration error across independent randomizations.

**Inspect projections**  
Halton uses radical inverses in successive prime bases. Sobol uses binary direction numbers and Gray-code updates. Here scrambled SciPy engines use complete power-of-two blocks, without thinning. This differs from the book’s older nonzero-point convention.

**Test a known integral**  
The integrand is the product of six coordinates. Its true integral is 1/64. Compute root mean square error across twelve independently seeded sets.

Rank designs on the intended payoff as well as discrepancy. Report uncertainty across scrambles. SciPy implements the sequences here. Niederreiter and custom primitive-polynomial initialization remain reference topics.

### 09 · [Generate nonuniform and rare outcomes](09_Variates.ipynb)

**Ch. 9  ·  PDF 111–122  ·  print 99–110** · §§9.1–9.4

Transform uniforms carefully. Inverse functions can diverge at endpoints, rejection wastes draws, and importance weights can concentrate nearly all influence in a few paths.

**Inversion, Box–Muller and rejection**  
Generate independent normal pairs by polar transformation. Demonstrate rejection for a triangular target with density 2x on the unit interval. Its analytic mean is 2/3.

**Change the sampling density**  
Estimate P(Z > 4) by shifting the proposal toward the rare region. Multiply by the ratio of standard to shifted normal density, even for paths below the threshold.

An ordinary run can see zero events and report a misleading zero sample variance. Finite precision also creates tail limits, related to the Neave effect. Notebook 05 uses uniforms for joint draws.

### 10 · [Reduce noise in path-dependent prices](10_Variance.ipynb)

**Ch. 10  ·  PDF 123–150  ·  print 111–138** · §§10.1–10.9

Keep the evaluation budget fixed. Use independent runs to compare dependent sampling designs, then test whether changing the order of Brownian information improves an Asian option estimate.

**Antithetic, recycling, control, stratification, importance and moment matching**  
Use the discounted stock as a control with known mean 100. Fit its coefficient on a separate pilot. Latin hypercube in one dimension is randomized stratification. Moment matching changes the joint sample law.

**Incremental, spectral and bridge paths**  
All constructions target covariance min(s,t). PCA spends early dimensions on the largest eigenvalues. The bridge fixes the end before intermediate values. Use the same Sobol draws for each comparison.

**Multivariate bridge**  
Combine two independent paths through a linear factor when cross-asset correlation is constant. Recycle the same shocks across opposite spot bumps in Notebook 11.

Pair averages, independent pilot data and independent scrambles all matter when estimating error. A time-varying covariance requires a different factorization. Compare run time as well as dispersion.

### 11 · [Estimate hedge ratios around a barrier](11_Greeks.ipynb)

**Ch. 11  ·  PDF 151–169  ·  print 139–157** · §§11.1–11.9

The up-and-out call loses its payoff when any observation reaches the barrier. A spot bump changes which paths survive. Compare smooth vanilla sensitivities first, then condition the simulation on the admissible region.

**Recycled paths, pathwise derivatives and likelihood ratios**  
The call delta can be obtained by differentiating a continuous payoff almost everywhere or weighting it by the score of the terminal density. Vega and rho below use a unit change in the annual parameter, with expiry at one year.

**Condition the up-and-out call**  
At each of twelve dates restrict the normal draw to keep spot below 125. At the final date also force spot above strike. Weight by the product of the retained conditional probabilities at each step.

Naively differentiating the surviving payoff misses the moving barrier event. Conditional sampling smooths that event. The calculation uses discrete observation dates and ignores intraday crossings.

### 12 · [Train a Bermudan exercise rule](12_Swaptions.ipynb)

**Ch. 12  ·  PDF 170–193  ·  print 159–182** · §§12.1–12.10

Build a small forward market model under a terminal bond numeraire. Use one-year accruals, forwards for years 1–2 and 2–3, strike 4%, and unit notional. Exercise at year one into two payments or wait until year two for one.

**Calibrate a flat volatility proxy**  
Invert a synthetic one-year European swaption premium with a frozen initial annuity. Impose this common volatility on both forwards. This simplified mapping does not calibrate a full swaption matrix.

**Factor shocks and correct drift**  
The last forward is driftless under the terminal measure. The earlier forward has drift proportional to minus covariance times the later rate divided by one plus that rate. Average the drift at predicted and initial states on each substep.

**Fit on one sample and evaluate on another**  
In terminal-bond units exercise when the current positive payoff exceeds a scaled single-period continuation value. This yields a two-variable boundary. The analytic continuation in this small example makes the scale-one policy a useful control.

Use held-out paths when comparing stopping rules. Training maxima can be optimistic. This example uses a continuation proxy in place of the chapter’s larger hyperbolic boundary fit. Compare with Notebook 13 under the same assumed forward volatilities.

### 13 · [Benchmark early exercise on a branching tree](13_Tree.ipynb)

**Ch. 13  ·  PDF 194–211  ·  print 183–200** · §§13.1–13.10

Construct a non-recombining two-factor tree with three equally likely children per step. A small tree can check a simulated exercise policy independently. Tree size grows exponentially.

**Rotate a regular simplex and match variance**  
Each triangle has zero mean and identity covariance. Rotate its orientation at successive steps. Adjust the exponential scale to match the relative variance of an isolated lognormal factor.

**Enforce the terminal-measure martingales**  
Normalize the later rate first. Adjust the earlier rate so the conditional mean of the product of bond ratios equals its parent value. Stop expanding at year one and integrate the final caplet exactly. Conditioning can slightly alter an individual variance.

Compare the range across rotations with the simulation error in Notebook 12. Ten steps require 59,049 leaves. Rotation sensitivity and discretization remain. Clustering and optimized orientation are possible extensions.

### 14 · [Control interpolation, stability and runtime](14_Engineering.ipynb)

**Ch. 14  ·  PDF 212–222  ·  print 201–211** · §§14.1–14.7

A stable simulator validates the input curve, monitors convergence and partitions work into reproducible streams. Numerical effort is useful only when it changes the decision or its confidence.

**Interpolate total variance**  
A declining implied volatility can produce negative forward variance between quoted dates even if both endpoints are admissible. Compare linear IV interpolation with linear interpolation of maturity times squared IV.

**Embed paths and stabilize exponentials**  
Use a Cholesky factor of the Brownian covariance to construct levels directly. Normalize extreme log weights without first exponentiating large numbers.

**Parallelize independent batches**  
Assign a spawned seed to each batch and preserve reduction order. Compare elapsed time on the local machine. Small experiments often spend more time coordinating workers than computing.

Reject a decreasing input total-variance curve under this deterministic variance model. Interpolation cannot repair bad nodes. The timing is local and variable, so repeat measurements before changing the implementation.

### 15 · [Stress the bot and check its timing](15_Validation.ipynb)

**Applied research  ·  original strategy** · Chapters 2, 4, 7–10, 14

Compare five normal sampling designs and a historical bootstrap. Hold the signal and costs fixed. Sampling design changes numerical precision. Resampling daily returns changes the distributional model.

**Run on one common history**  
Use the same front buffer and dates for each book. Bootstrap resampling uses only the trailing observations. It loses serial dependence and can miss unprecedented shocks.

**Prove timing and stress friction**  
Re-run after dropping the last 35 sessions. Earlier orders, prices and fills must match. For a hand-verifiable first fill, double the price before the order executes.

**Evaluate tail predictions and adverse shocks**  
Score nonoverlapping five-session returns starting at the decision close, separately from the delayed portfolio. Expected shortfall is a tail mean, so the realized exceedance frequency need not equal 5%. Apply a 30% drop after the first active holding.

These checks diagnose timing and model risk. The scenarios have no live liquidity, broker or exchange assumptions. Use the historical test as a development sample once its results have been inspected.

### 16 · [Screen and settle simulated option purchases](16_Quote_Bot.ipynb)

**Applied research  ·  original strategy** · Chapters 8–11

Use randomized quasi-Monte Carlo to value a monthly up-and-out call. A paper buyer accepts a quote only when a conservative simulation estimate exceeds the ask plus a fixed cost. This illustrates a model disagreement, without claiming a real edge.

**Define the contract and quotes**  
The underlying starts at 100. Strike 100, upper barrier 125, twelve monthly observations over one year, 3% continuously compounded funding and no dividends. Generate a hypothetical dealer quote from a different volatility input. Compare independent scrambles in the buyer model.

**Settle independently of quote formation**  
For each candidate, simulate monthly spot under a separate physical scenario. If touched, pay zero. Charge premium and fee once. Report discounted profit per unit including skipped opportunities.

The numerical reserve reflects only scatter across scrambles. The buyer can still lose the entire premium and fee. These are alternative quotes for a single purchase, with independent evaluation scenarios and no exchange routing.

