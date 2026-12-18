[Home](../README.md) / Investigations · [Notebook index](index.md) · [Python guide](developer.md)

# Six questions for a backtest

I keep the losing runs. A clean equity curve leaves too many explanations alive.

These are six ways to narrow them down. Each starts with a result from a synthetic market. Before changing a line of code, write down what you expect to stay the same.

## 1. Why did paying fees leave more money?

[Volatility sizing notebook](../LevyLab/09_Volatility_sizing_bot.ipynb) · [Comparison script](../LevyLab/fee_sweep.py) · [Regression test](../LevyLab/test_fee_sweep.py)

The GJR volatility forecast sets the size of a long position when the fast moving average is above the slow one. Start with 100,000. At a 20% drawdown from peak account value, the simulator schedules an exit for the next close and stays in cash thereafter.

| One-way cost | Halt triggered | Exit due | Final value with halt | Final value without halt |
| ---: | --- | --- | ---: | ---: |
| 0 bp | 8 Nov 2022 | 9 Nov | 80,131 | 72,338 |
| 5 bp | 28 Oct 2022 | 31 Oct | 81,397 | 71,688 |
| 20 bp | 26 Oct 2022 | 27 Oct | 79,507 | 69,774 |

Dates label synthetic sessions. One basis point (bp) is 0.01% of traded value. Account values are rounded to the nearest unit.

The five-basis-point account paid about 482 in fees and finished 1,266 ahead of the free account. Costs changed the drawdown path. That changed the date on which the account stopped taking risk. Remove the halt and the free account finishes about 650 ahead.

**Try it.** From the repository root, run `python LevyLab/fee_sweep.py` after [setup](developer.md#setup). Both columns use the same prices and the same target weights before the halt. Find the first row where the two accounts disagree about whether to continue. In [the ledger](../LevyLab/paper.py), compare `halted`, `next_asset` and `units_asset`. On 28 October the five-basis-point account wants zero units and still holds about 519.

A fee comparison can quietly become a comparison of two different periods in the market.

## 2. What did the strategy avoid?

[Daily portfolio](../WilmottLab/00_Paper_Bot.ipynb) · [Validation](../WilmottLab/19_Validation.ipynb) · [Ledger tests](../WilmottLab/test_lab.py)

The voting strategy lost 5.93% while buy-and-hold lost 44.50%. Annualized volatility was 4.75% for the strategy and 21.43% for buy-and-hold. I would want to know how much of the gap a smaller, constant holding could explain.

**Try it.** Take the exact evaluation dates and price series from the notebook. Run a constant 25% target through `desk.run` with the same fees, delay and halt. Record time invested, average gross exposure, turnover, return and worst drawdown for each account. Daily rebalancing can itself generate fees. In this notebook the simulator is imported as `desk`. Add the following after the portfolio comparison.

```python
quarter = desk.run(live, pd.Series(0.25, index=live.index),
                   bps=ONE_WAY_BPS, capital=CAPITAL, halt=MAX_DRAWDOWN)
for label, account in [("vote", book), ("quarter", quarter)]:
    print(label, account.gross.mean(), (account.gross > 0).sum())
    print(desk.report(account))
```

The quarter allocation lost 12.25%. It held stock on 1,009 of 1,010 closing observations. The vote held stock on 244 and averaged just 11.06% gross exposure. Even the smaller comparison portfolio took more than twice the average exposure.

**Code check.** Truncate the history and recompute the vote. All earlier decisions should agree. The test called `test_prefix_invariance` applies this idea to indicators, risk limits and portfolio weights.

## 3. Can the random numbers change the exit?

[Position sizing](../JackelLab/00_Paper_Bot.ipynb) · [Stress tests](../JackelLab/15_Validation.ipynb) · [Scenario code](../JackelLab/mc.py)

Each day the model estimates the average loss in the worst 103 of 2,048 five-session scenarios. A larger estimate reduces the allowed position. On one synthetic history, the antithetic and Halton runs hit the halt. The Sobol run reached a 19.90% drawdown and kept trading.

**Try it.** Keep the 15/60 trend rule, cost and shock distribution fixed. Compare `mc.replay(s, method="sobol")` with `mc.replay(s, method="halton")`. Find the first disagreement in `halted` and read back through `drawdown`, `target`, `limit` and `ES`. Repeat with twice as many scenarios and several seeds.

**Code check.** Compare the simulated loss estimates before comparing final balances. Switching to the historical bootstrap also changes the distribution of shocks, so give it a separate comparison.

## 4. Which leg of the trade was unavailable?

[Parity scanner](../MusielaLab/00_Parity_Bot.ipynb) · [Negative controls](../MusielaLab/17_Validation.ipynb) · [Execution logic](../MusielaLab/desk.py)

The data generator plants discrepancies between puts, calls and stock. Nine trades survive the default checks. Remove stock borrowing and six survive. Mark all quotes stale and none survive. Rebuild the option quotes without the planted discrepancies and the count is also zero.

**Try it.** Pick a positive conversion signal. Price a stock purchase at the ask, a put purchase at the ask and a call sale at the bid. Compare the package cost plus the fee with the discounted strike. Check the following observation before recording a fill.

**Code check.** Trace `signal` → `queued` → `filled` within a single expiry. A one-observation discrepancy cannot pass the confirmation rule. A second observation still says nothing about the size available on all three legs.

## 5. What did the second hedge buy?

[Short-call experiment](../BjorkLab/10_Hedging_bot.ipynb) · [Hedge accounting](../BjorkLab/desk.py) · [Cash reconciliation](../BjorkLab/test_lab.py)

Each cycle begins with a written call. One hedge trades stock to offset sensitivity to spot. The other adds a second call to offset curvature, then adjusts the stock. Both wait one close to fill. The first interval is exposed.

| Hedge | Mean P&L | Standard deviation | Worst cycle |
| --- | ---: | ---: | ---: |
| Stock | −2 | 188 | −587 |
| Stock and second call | −11 | 80 | −182 |

Figures are basis points of starting spot across 29 cycles, rounded. The option marks use fixed 22% volatility.

**Try it.** Set the option half-spread to zero and keep the stock cost unchanged. Mean P&L is still lower with the second call, roughly −8 versus −1. Option costs explain only part of the difference on these paths.

**Code check.** In `test_cash`, yesterday's shares and calls earn today's change in marks. Add funding, subtract the liability change and fees, then reconcile the result to the change in P&L. At expiry only cash should remain.

## 6. Did the agent pick good dates?

[Recurrent A2C notebook](../Trading_Bot.ipynb) · [Environment](../trading_bot.py) · [Training tests](../test_trading_bot.py)

The saved custom policy lost 6.67% on the test segment. Buy-and-hold lost 10.18%. Cash returned zero. The agent was long between open and close on just 11 of 248 sessions.

**Try it.** Read the final timing experiment. Rotate the observed targets through the same price history, retaining the number of invested sessions and matching the number of fills. The 239 matching rotations had a median return of −0.55%. The agent lost more than the median shifted schedule.

The rotations use the complete test sequence. They are a retrospective way to question the timing claim. They cannot choose tomorrow's position.

**Code check.** Compare `test_future_cannot_change_training` with `test_next_open_and_exit`. One changes future bars and checks the fitted model. The other checks who owned the overnight move. Either error can survive a plausible-looking equity chart.

---

When you finish a run, save one short note with the claim, the comparison, the first row where the two runs diverged and the observation that would change your mind.

[Browse all notebooks](index.md) · [Run the code](developer.md)
