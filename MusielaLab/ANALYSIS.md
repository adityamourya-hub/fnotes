# How to use martingale methods in a trading system

[Run guide](README.md) · [All experiments](methods.csv) · [Section map](sections.csv)

The central distinction is between pricing and prediction. A pricing measure makes a tradable value expressed in the selected numeraire a martingale under suitable conditions. It does not predict the physical direction of tomorrow’s price. A trading application can compare replication cost with an executable package or reduce exposure by rebalancing a hedge. Neither use creates a directional edge by itself.

## Source audit

The supplied 327-page PDF is a scan of the 2005 second edition by Marek Musiela and Marek Rutkowski. Most images contain two facing pages, so several chapter ranges overlap at a scan boundary. OCR covered all 327 images. Printed headings, page transitions and selected pages were checked against the scan. Mathematical symbols and layout in OCR can be unreliable. The examples are independently written, with numerical checks in place of copied equations.

| PDF location | What is present |
| --- | --- |
| 1–10 | Cover, publishing information, prefaces, contents and Part I opening |
| 11–163 | Chapters 1–8 on spot and futures markets |
| 164–289 | Part II and Chapters 9–14 on fixed-income markets |
| 290–299 | Part III and Appendices A and B |
| 300–322 | References |
| 323–327 | Index, series material and back cover |

**Gaps in the supplied file** affect what can be verified. PDF 48 ends at printed 77 and PDF 49 starts at 80. This skips printed 78–79 in the finite futures and forward comparison. PDF 78 ends at 139 and PDF 79 starts at 142, omitting printed 140–141 in the uncertain volatility discussion. PDF 317 ends at 617 and PDF 318 starts at 620, omitting printed 618–619 in the bibliography. PDF 272 and 273 both show printed 528–529. The financial examples use the surviving material and independent derivations. No missing text is represented as having been read.

The section map distinguishes direct examples, simplified examples and reading-only material. It is organized at the numbered section level. Nested subsections, model variants, proofs and bibliography entries do not each have separate implementations.

## Results from the saved run

**Quote selection.** The parity bot saw 24 qualifying observations and filled nine packages, six conversions and three reversals. The signals include repeated observations. Requiring an additional eligible quote rejects the planted one-day events. The sum of terminal cash amounts across different settlement dates was 2.4513 units. It is neither discounted to the same date nor divided by committed capital. Removing the injected differences gave zero fills. Disabling short stock left six fills. Stale quotes or a 0.50 package fee each left zero.

**Hedging.** At 21% hedge volatility and a 0.05 band, the mean result was −0.4882 per written call and the worst was −4.2388 over 24 simulated contracts. Increasing the band to 0.15 reduced mean stock volume from 2.162 to 1.810 shares. All nine parameter combinations had negative means. These data are an engineering fixture. Choosing a winning rule here would have little economic meaning.

**Completeness and pricing.** The two-state call cost 12.4056 with 0.5556 stock units and borrowed cash of 43.1499. In a different three-state system with only a bank and one stock, the range from nonnegative state prices was approximately 2.913 to 18.308. A chosen fair value in such a range carries model assumptions. Compare a residual with a robust bound before considering a trade.

**Exercise and volatility.** A 300-step American put exceeded its European counterpart by about 0.5202 in the illustrated case. A European parity test would ignore that right. In the vega experiment a common one-point bump left a 0.0026 change, whereas a one-point move at the target and a half-point at the hedge changed the package by −0.1928. A single Greek cannot describe every surface deformation.

**Rates and currency.** The Gaussian HJM bond estimate was 0.839599 versus an initial discount factor of 0.839457, with standard error 0.000420. The caplet valued under a terminal measure was about 0.000161 versus 0.000159 under the payment measure. Pricing the same fixed cross-currency swap by spot conversion or dated forwards gave 4.90035 in domestic units either way. These checks test calculation consistency under the assumptions. They do not establish that the chosen curve dynamics fit a market.

## Chapter analysis and extensions

### 00 · [Run a put–call parity paper bot](00_Parity_Bot.ipynb)

**Applied trading** · Chapters 1–3, 8

The bot compares executable sides of a European call, put and underlying. It checks that a proposed package survives one more observation, records simulated legs and settles at expiry. The fixture contains deliberately planted price differences.

**Choose the tape**  
Use FILE = None for the built-in 24 synthetic contracts or supply a compatible CSV. One row represents one session with a simultaneous quote snapshot. There is one active contract at a time. No dividends or early exercise.

**Price both directions**  
A conversion buys stock and put, sells a call and borrows the discounted strike. A reversal sells stock, sells a put, buys a call and deposits the discounted strike. Deduct 0.03 per package and a simple annualized 1.5% stock borrow reserve for reversals. Require another 0.04 per unit and a quote at most 100 ms old.

**Reconcile and settle**  
A positive signal is a conversion and a negative one a reversal. Recheck quotes at the next observation and assume simultaneous fills only if the same side still qualifies. Hold at most one package per contract. At expiry, stock plus put minus call equals strike at any terminal spot.

This is a consistency test on engineered quotes. The balance after financing is a per-package cash amount. No capital base, margin model or real executable liquidity is supplied. See 17 for negative controls and 16 for a separate short-call hedge.

### 01 · [Reconcile state prices and replication](01_Replication.ipynb)

**Chapter 1 · PDF 11–27 · print 3–34** · §§1.1–1.8

A single-period market makes pricing and forecasting separable. Choose stock and cash to match both future payoffs. The cost is independent of the historical probability of an up move.

**Replicate both branches**  
Terminal stock is 80 or 125. The bank account grows by 3%. Solve a two-equation system and recover the unique pricing probability from the financed spot.

**Futures and forwards**  
A futures position enters at zero value and generates gains on price moves. With this deterministic single-period rate its fair delivery level equals financed spot. Use the same terminal states to check the gains.

**Screen a strike strip**  
Increasing strikes should lower call prices. Equal-width butterflies should have nonnegative value. Inject a high central price and identify the local violation.

If the financed stock is outside the two possible terminal values, a strictly positive pricing probability fails. Repeat a midpoint violation with actual bid and ask legs before deciding whether it survives costs.

### 02 · [Build a discrete martingale market](02_Discrete.ipynb)

**Chapter 2 · PDF 27–50 · print 35–82** · §§2.1–2.9

Backward induction prices a claim by matching its next possible cash flows. Add a third state without another traded security and the same argument may yield only a range.

**Converge to the European reference**  
Use the binomial risk-neutral probability at each node and discount the conditional payoff. Compare even and odd depths, with continuous dividend yield.

**Bound an incomplete claim**  
Find minimum and maximum call values over nonnegative state probabilities satisfying the bank and stock constraints. Endpoints allow zero probability and describe the closure of the interval.

**Switch the numeraire**  
Reweight money-market probabilities by discounted stock. Convert the payoff into shares before averaging under the new probabilities. Then contrast forward and futures prices with stochastic discounting in a separate scenario.

Price bounds depend on which securities can actually be traded. A change of numeraire changes probability weights and payoff units together. Forward and futures prices can diverge when gains are settled at different times.

### 03 · [Match the price model to the quote](03_Benchmarks.ipynb)

**Chapter 3 · PDF 50–81 · print 83–146** · §§3.1–3.5

Black–Scholes uses spot and carry. Black prices a lognormal forward with a discount factor. Bachelier uses absolute normal volatility and admits nonpositive forwards. Trading a volatility quote requires knowing its units.

**Translate spot to forward**  
With deterministic rates and continuous dividend yield, discounted Black and spot Black–Scholes agree. Use the same annualized total variance.

**Compare normal and lognormal wings**  
Match the normal standard deviation approximately at the forward. Differences grow away from the central strike.

**Stress convexity and check the PDE**  
For the convex call use low and high volatility scenarios. Verify the calendar-time derivative enters with the opposite sign from the maturity derivative.

For a nonconvex portfolio gamma may change sign, so two constant volatility endpoints need not give robust prices. Changing the assumed process changes hedge behavior as well as value.

### 04 · [Separate currency conversion and quanto effects](04_Foreign_Assets.ipynb)

**Chapter 4 · PDF 81–93 · print 147–170** · §§4.1–4.5

Quote FX as domestic units per foreign unit. A foreign stock paid at future FX is a different exposure from a stock paid at an exchange rate fixed in advance. The pricing measure changes the stock drift.

**Check FX carry**  
Treat the foreign interest rate as continuous yield on the currency. The cash-and-carry forward must agree with call minus put.

**Reprice across correlations**  
For fixed FX settlement reduce foreign equity drift by correlation times both volatilities. For an option on converted stock combine the return variances and covariance.

The two contracts have different hedges. Record strike currency, conversion time, dividend assumption and FX orientation before comparing a model residual with a market quote.

### 05 · [Find the early exercise boundary](05_American.ipynb)

**Chapter 5 · PDF 93–104 · print 171–192** · §§5.1–5.6

The Snell envelope compares immediate exercise with discounted continuation at each decision point. A holder chooses the larger value. A writer must fund that choice.

**Recover exercise nodes**  
On each tree date record the highest stock level where a positive put payoff beats continuation. Exercise is allowed on all tree dates.

**Vary dividend yield**  
At positive rates a non-dividend call supplies a control case. Higher continuous income can make earlier ownership attractive.

The steps in the boundary reflect lattice spacing. A practical exit comparison must also include the resale bid, settlement and discrete dividend dates. The parity bot accepts European contracts only.

### 06 · [Account for path and decision features](06_Exotics.ipynb)

**Chapter 6 · PDF 104–116 · print 193–216** · §§6.1–6.11

Classify a payoff by what the bot must remember. Compare terminal options, past fixings and future decisions on shared risk-neutral paths. Keep each decision adapted to the information available on its date.

**Terminal and monitored payoffs**  
Use 52 weekly observations excluding inception. The quantile is taken across time on each path. Barrier monitoring is discrete. A lookback references the lowest weekly price.

**Choice and compounding**  
At six months a chooser selects the higher valued call or put. A call on the call buys the remaining claim for 6 if valuable. Taking the maximum of future realized payoffs would leak future information.

**Add a basket**  
Hold constituent volatilities fixed and vary only dependence. The first simulated coordinate is reused across scenarios.

Keep the running average, barrier flag, minimum, chosen contract and fixing history as appropriate. A change to contractual monitoring dates changes the payoff even with the same model.

### 07 · [Distinguish implied, local and stochastic volatility](07_Volatility.ipynb)

**Chapter 7 · PDF 116–147 · print 217–278** · §§7.1–7.6

Fit the same vanilla surface in multiple ways. A single price implies one Black–Scholes volatility under the chosen assumptions. Dynamics, realized volatility and hedge performance require separate tests.

**Invert a mixture smile**  
Mix two lognormal laws with the same forward, then invert the mixture price at each strike. Compare the risk-neutral density obtained from curvature and Dupire local volatility from strike and tenor derivatives.

**Compare alternative diffusions**  
Run discounted stock or forward simulations with zero rates, initial spot 100 and initial absolute volatility 20. The shifted and CEV laws change state dependence. For SABR the volatility factor is lognormal. The Heston variant truncates negative variance inputs.

**Neutralize one volatility perturbation**  
For a short call buy another call so a common parallel volatility bump has zero first-order effect. Stress a twist in which the hedge volatility moves less.

Local volatility depends on noisy derivatives. Uncalibrated processes are sensitivity examples. Vega matching addresses only the chosen shock. Re-estimate delta and hedge costs after adding a second option.

### 08 · [Test a numeraire and an incomplete hedge](08_Measures.ipynb)

**Chapter 8 · PDF 147–163 · print 279–311** · §§8.1–8.2

A discounted tradable should be a martingale under its pricing measure when the required integrability conditions hold. Tradable risks span a subspace. Project a claim onto that subspace and test the remaining variance.

**Price in cash and stock units**  
Under cash pricing weights, the density for switching to the stock numeraire is discounted terminal stock divided by initial stock. Do not independently normalize sample weights in this identity.

**Find the missing risk**  
A basket pays on two lognormal assets. Fit a static hedge on the first half and score the second. Adding another traded exposure can reduce residual error but linear terminal claims cannot span every nonlinear payoff.

Static regression residuals do not prove continuous-time incompleteness. Dynamic completeness depends on whether the volatility matrix spans the driving risks. Costs and trading restrictions further limit replication.

### 09 · [Reconstruct a curve and change the pricing measure](09_Rates.ipynb)

**Chapter 9 · PDF 165–181 · print 315–346** · §§9.1–9.6

Build a single-curve example from annual par rates. Preserve discounting, accrual, payment date and settlement conventions. Then compare a forward measure price with a money-market expectation.

**Bootstrap the curve**  
At a par swap the fixed annuity times the quote equals one minus the last discount factor. Add one maturity and solve the new equation.

**Check a bond and an FRA**  
Compute the flat annual yield of a five-year 4% coupon bond. A forward rate agreement paid at the end of year three receives floating minus 3.6%.

**Account for random discount factors**  
For a separate three-state claim use normalized discounted probabilities. Distinguish settlement at expiry from daily variation margin.

Use contract-specific schedules and separate discount and projection curves when required. The state example isolates covariance with discount factors. It does not model Treasury delivery choices.

### 10 · [Test affine short-rate models](10_Short_Rates.ipynb)

**Chapter 10 · PDF 181–198 · print 347–380** · §§10.1–10.3

Under an affine model discount bonds take exponential-affine form. Compare Gaussian and square-root mean reversion, then use a shifted Gaussian model to match an initial discount curve.

**Compare Vasicek and CIR**  
Use the same initial rate, long-run level, speed and instantaneous diffusion at inception. Under CIR the diffusion scales with the square root of the rate.

**Fit a deterministic shift**  
A shifted short rate adds a deterministic integral to path discounting. Fit one shift per interval and reprice all input nodes.

**Check a CIR transition**  
Constant-coefficient CIR admits a scaled noncentral chi-square transition. Compare the one-year sample mean with exact mean reversion.

The fitted term structure determines initial values. It leaves future volatility and correlation uncertain. The two curves are close because initial diffusion and drift were deliberately matched.

### 11 · [Build a Gaussian forward-rate experiment](11_HJM.ipynb)

**Chapter 11 · PDF 198–223 · print 381–430** · §§11.1–11.7

Heath–Jarrow–Morton starts with the entire forward curve. Under money-market pricing, each forward drift is linked to its volatility and the integrated exposure of its maturity. A flat volatility kernel gives a Ho–Lee special case.

**Check the drift restriction**  
Take a flat initial forward rate and constant one-factor volatility. For a fixed maturity U, integrate the drift σ²(U−t) to time t, then use the same Brownian motion for every maturity.

**Discount the bond on the same path**  
In this Gaussian example the integrated Brownian motion conditional on its endpoint has mean tW/2 and variance t³/12. Reusing that dependence lets us test the discounted bond martingale.

**Cross-check a bond option**  
The forward bond volatility under this kernel is σ(U−t) until exercise. Price under the exercise-date bond numeraire and compare with path discounting.

A flat volatility kernel forces perfectly correlated parallel innovations. The martingale test checks the drift and discounting. It does not validate that restrictive factor structure against observed curve changes.

### 12 · [Price a cap and simulate two forwards](12_Market_Rates.ipynb)

**Chapter 12 · PDF 223–245 · print 431–474** · §§12.1–12.7

Each positive simple forward is modeled as lognormal under its own payment-date measure. Putting multiple rates under the same numeraire adds a covariance drift. This is a textbook single-curve LIBOR experiment with invented rates.

**Sum caplets and test parity**  
The option fixes at the beginning of an accrual and pays at the end. Multiply the undiscounted Black value by payment discount and accrual. Exclude the already fixed first payment.

**Combine adjacent forwards**  
Under the later bond measure the last forward has zero drift. The earlier lognormal rate needs a negative covariance correction. Evolve both until the first reset and compare the earlier caplet under two measures.

Do not apply a zero drift to all forwards under a shared simulation measure. For another reference rate the observation rule, compounding convention, volatility quotation and discount curve require explicit specification.

### 13 · [Change to the swap annuity numeraire](13_Swaps.ipynb)

**Chapter 13 · PDF 245–271 · print 475–526** · §§13.1–13.8

The forward swap rate is the floating-leg present value divided by the annuity. Pricing under that annuity converts a payer swaption into a call on a rate. A common date or tenor links the modeled rates through shared bond prices.

**Compare swap families**  
In an annual single-curve market compute co-terminal swaps with a common end, co-initial swaps with a common start and moving three-year swaps with a common tenor.

**Check swaption parity**  
Use a three-year expiry into a five-year swap and assume one lognormal volatility under the annuity measure. The payer minus receiver value matches a forward swap.

**Construct a rational bond family**  
Use a positive unit-mean martingale M and a state price density a(t)+b(t)M. Dividing the conditional future density by today’s density gives a bond price. The deflated bond must preserve its mean.

The rational example illustrates a consistent one-factor family. A full markov-functional calibration and Bermudan stopping model require more inputs. A swaption smile does not determine correlations between different swaps.

### 14 · [Value cross-currency exposures consistently](14_Cross_Currency.ipynb)

**Chapter 14 · PDF 271–289 · print 527–561** · §§14.1–14.4

Use a common reporting currency, matching numeraires and dated conversions. A deterministic two-curve special case makes unit mistakes easy to detect. The final experiment adds covariance to a foreign rate paid at fixed FX.

**Translate every payment**  
Value an existing receive-foreign, pay-domestic fixed swap with final principal exchanges and no remaining initial exchange. Compare converting the foreign PV today with converting future payments at forwards.

**Stress a quanto caplet**  
For deterministic log-volatilities under the relevant forward measures, use the product of rate and forward FX volatilities times correlation to adjust the foreign forward. Discount the fixed-conversion payout domestically.

The sign assumes domestic units per foreign unit and the specified FX volatility. A live cross-currency book requires collateral, basis, reset and principal conventions. The example omits those adjustments.

### 15 · [Check conditional expectation and stochastic calculus](15_Appendices.ipynb)

**Appendices A and B · PDF 291–299 · print 565–581** · A, B.1–B.4

These checks support backward induction, dynamic hedging and changes of measure. Each identity has a direct numerical diagnostic. They illustrate results under the stated processes and do not prove the general theorems.

**Condition twice**  
Partition four outcomes into two information sets. Conditional means respect probability weights and averaging them gives the original expectation.

**Itô isometry and Girsanov**  
Compute a left-endpoint integral. Its second moment should match the integrated second moment of the integrand. Tilt a standard normal endpoint by an exponential density to shift its mean.

**Local time and reflection**  
Estimate the Tanaka residual of absolute Brownian motion. Compare a discrete maximum with the continuous probability of crossing one, which follows from reflection.

Test density normalization and the numeraire identity separately. Finite grids miss some barrier crossings, even with exact Brownian values at the grid dates.

### 16 · [Replay a short-call delta hedge](16_Delta_Bot.ipynb)

**Applied trading** · Chapters 2, 3, 7 and 8

Write one European call per contract at the second observation’s bid and hedge it in fractional stock. This is a replication experiment. It deliberately sells every eligible contract to compare hedge rules without selecting winners.

**Inspect cash and position changes**  
At session zero queue the model delta. Execute one session later, crossing the stock spread and paying 2 bp per stock trade. The cash account accrues at the contract rate. At expiry sell the remaining shares and pay the call intrinsic value.

**Compare turnover and hedge loss**  
A band skips a stock trade when the target change is too small. The final close always liquidates. A stale intermediate observation cancels the queued order and no new decision is formed until the next fresh observation.

P&L is terminal cash per one-share contract. It includes premiums, settlement, interest and stock costs. There is no option commission or margin model. One-session lag, jumps and volatility error leave real exposure even if every hedge order fills.

### 17 · [Try to falsify the paper signals](17_Validation.ipynb)

**Implementation audit** · Chapters 1–3 and 8

Use a controlled test to separate parity violations, bad data and execution assumptions. A fair surface should give zero tickets. A first observation alone must never produce a fill.

**Remove planted dislocations**  
Reconstruct bid and ask prices with identical volatility and carry on both sides. For every expiry keep the synthetic stock path unchanged.

**Apply tighter constraints**  
Compare ticket count, total hypothetical terminal cash and response to increasing execution fees. A legitimate quote can fail the borrow, freshness or confirmation rules.

**Truncate the sample**  
Remove future sessions before checking signals and fill flags. Replaying a partially observed block leaves previous decisions intact. Settlement values require completed blocks and are excluded from the comparison.

Planted dislocations make a useful positive control. They cannot establish a market edge. Even a simultaneous quote snapshot does not guarantee that all three legs are available in size or that financing can be locked in.

### 18 · [Test continuous-state and hedge approximations](18_Extensions.ipynb)

**Supplement · Chapters 2, 4–7** · §§2.9, 4.4, 5.4–5.5, 6.11, 7.6

These experiments expand the finite state and volatility examples. Compare a continuous integral with a price formula, estimate an analytical exercise threshold and score a realized-variance hedge.

**Continuous-state pricing and foreign futures**  
Model future FX and a foreign equity as correlated lognormal variables under domestic pricing. With constant rates, the expected converted terminal stock must equal domestic financed spot. The foreign drift includes the quanto correction.

**Perpetual exercise as a benchmark**  
For a perpetual non-dividend American put, solve the stationary pricing equation with a decaying power above the threshold. Value matching and smooth pasting give the boundary. Compare to a long finite-maturity tree.

**A two-asset exchange claim**  
The holder takes one stock in exchange for another. With no dividends, the stock numeraire gives an effective relative volatility. Compare this with the basket in 06.

**Realized variance and log payoff**  
With continuous diffusion and no jumps, the expected annual realized variance equals twice the negative expected log return relative to the forward over one year. Discrete squared log returns introduce sampling error.

The perpetual put has no fixed expiry. It is a special analytical benchmark and cannot supply the finite exercise policy directly. The log identity requires different treatment for jumps and nonstandard monitoring.

### 19 · [Cross-check rates under alternative models](19_Rate_Extensions.ipynb)

**Supplement · Chapters 9–13** · §§9.3, 10.2, 11.5–11.6, 12.3, 12.7, 13.2, 13.6–13.7

Connect the term-structure approaches with small benchmarks. Compare futures convexity, multiple factor loadings, a bond PDE, Gaussian bond options and a distribution inferred from market prices.

**Price a rate future with a Gaussian short rate**  
Let the short rate equal 3% plus 1% times Brownian motion under the money-market measure. Integrating gives an analytic zero price. Compute the expected future simple rate and compare with the rate implied by current discount factors.

**Test the bond PDE**  
In this Gaussian model the bond solves a pricing PDE in remaining maturity and current short rate. Approximate its time derivative and curvature and compare with the discounting term.

**Decompose a payer swaption into bond puts**  
At expiry, paying fixed for floating is equivalent to a put on the fixed-coupon bond. All discount factors decline with the same short rate. Find the rate where the bond equals par, then use each discount factor at that rate as a put strike. A single-period version prices a caplet.

**Map a Gaussian factor to a swap rate**  
In a single-expiry annuity-measure model, the negative strike derivative of a normalized payer price is a digital probability. Invert the resulting CDF at Gaussian quantiles. Compare the swap-rate quote with a first-order frozen-weight approximation from forwards.

The two-factor loadings are a separate covariance illustration. The bond put decomposition assumes a single monotone factor. A one-expiry mapping cannot guarantee a consistent multi-date Markov-functional model. The differing volatility assumptions are sensitivity cases, not a joint calibration.

