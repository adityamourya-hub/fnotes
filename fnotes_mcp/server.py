"""fnotes MCP server: indicators, falsification-first backtests, option pricing,
a simulated paper ledger, and search/fetch over the notebook library.

Works with Claude (stdio or remote) and ChatGPT (remote, developer mode; search and
fetch also satisfy deep research). Nothing here places a real order.
"""
from functools import wraps
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from . import backtest as bt
from . import catalog, options
from . import data as sources
from .engines import indicators as ti
from .ledger import default_ledger

INSTRUCTIONS = """Research tools from fnotes, a companion to five quantitative-finance textbooks.
Use fnotes_compute_indicators for features, fnotes_backtest for a rule with its look-ahead,
placebo, baseline and fee checks, fnotes_price_option / fnotes_implied_volatility for options,
and fnotes_paper_* for a simulated ledger. Use search and fetch to find the notebook that
explains a method. All prices default to a synthetic market; pass data.csv_text for real data.
Everything is simulated: no broker, exchange or live order. Report results with their caveats
and never present a backtest as investment advice."""

mcp = MCPServer("fnotes_mcp", title="fnotes quant research", instructions=INSTRUCTIONS,
                website_url="https://github.com/adityamourya-hub/fnotes", version="0.1.0")
ledger = default_ledger()

READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False)
DESTROY = ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False)



def tool(name, annotations):
    """Register a tool; validation errors from the research code reach the model verbatim."""
    def register(fn):
        @wraps(fn)
        def run(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except (ValueError, ArithmeticError) as err:
                raise ToolError(str(err)) from err
        return mcp.tool(name=name, annotations=annotations)(run)
    return register


Data = Annotated[sources.PriceSource | None, Field(
    default=None, description="Price data. Omit to use the synthetic market; set csv_text to paste "
                              "your own Date,Close[,Volume,High,Low] CSV.")]

INDICATORS = {
    "moving_average": (ti.moving_average, "n", 20, "Arithmetic mean of the last n closes → MA_n"),
    "exponential_moving_average": (ti.exponential_moving_average, "n", 20, "Adjusted EMA → EMA_n"),
    "momentum": (ti.momentum, "n", 10, "Close minus close n sessions ago → Momentum_n"),
    "rate_of_change": (ti.rate_of_change, "n", 10, "Fractional change over n sessions → ROC_n"),
    "bollinger_bands": (ti.bollinger_bands, "n", 20, "Mean ± 2 population SD → Upper_n, Lower_n"),
    "relative_strength_index": (ti.relative_strength_index, "n", 14, "Wilder RSI → RSI_n"),
    "on_balance_volume": (ti.on_balance_volume, None, None, "Cumulative signed volume → OBV (needs Volume)"),
    "realized_volatility": (ti.realized_volatility, "n", 21, "Annualized SD of daily log returns → RV_n"),
    "gjr_volatility": (ti.gjr_volatility, None, None, "Next-day GJR-GARCH vol, fixed parameters → GJR_vol"),
    "expected_shortfall": (ti.expected_shortfall, "n", 63, "Mean loss in worst 5% of 5-day Sobol scenarios → ES95_5"),
}


# ---------------------------------------------------------------- library: search / fetch
@tool("search", READ)
def search(query: Annotated[str, Field(description="Words describing a quant-finance method or "
                                                   "experiment, e.g. 'delta hedge transaction costs'.",
                                       min_length=1, max_length=300)]) -> dict:
    """Search the fnotes notebook library (81 executed notebooks on option pricing, Monte Carlo,
    volatility, hedging, rates and backtest validation). Returns notebook ids for fetch. Use this
    only to find explanatory notebooks, not to run calculations."""
    return {"results": catalog.search(query)}


@tool("fetch", READ)
def fetch(id: Annotated[str, Field(description="A notebook id returned by search, e.g. "
                                               "'WilmottLab/19_Validation'.")]) -> dict:
    """Return the full text of one fnotes notebook: its explanations, code and saved outputs."""
    return catalog.fetch(id)


# ---------------------------------------------------------------- indicators
@tool("fnotes_list_indicators", READ)
def list_indicators() -> dict:
    """List the indicators fnotes_compute_indicators can add, with default windows and output columns."""
    return {"indicators": [{"name": k, "default_window": d, "description": desc}
                           for k, (_, _, d, desc) in INDICATORS.items()]}


@tool("fnotes_compute_indicators", READ)
def compute_indicators(
        indicators: Annotated[list[str], Field(min_length=1, max_length=10,
                                               description="Names from fnotes_list_indicators.")],
        window: Annotated[int | None, Field(default=None, ge=2, le=1000,
                                            description="Override the lookback for every windowed indicator.")] = None,
        rows: Annotated[int, Field(ge=1, le=500, description="How many most-recent rows to return.")] = 10,
        data: Data = None) -> dict:
    """Compute technical indicators on daily closes. Every value uses only data up to its own
    date (no centered windows). Returns the latest rows plus the data range used."""
    frame, label = sources.load(data)
    out = frame
    for name in indicators:
        if name not in INDICATORS:
            raise ValueError(f"Unknown indicator '{name}'. Call fnotes_list_indicators for names.")
        fn, arg, _, _ = INDICATORS[name]
        if name == "on_balance_volume" and "Volume" not in out:
            raise ValueError("on_balance_volume needs a Volume column in the CSV.")
        out = fn(out, **({arg: window} if arg and window else {}))
    return {"source": label, "rows_total": len(out),
            "first_date": out.index[0].strftime("%Y-%m-%d"), "last_date": out.index[-1].strftime("%Y-%m-%d"),
            "columns": list(out.columns), "latest": sources.table(out, rows)}



# ---------------------------------------------------------------- backtests
@tool("fnotes_list_rules", READ)
def list_rules() -> dict:
    """List the long-or-cash rules and sizing modes fnotes_backtest accepts."""
    return {"rules": bt.RULES, "sizing": bt.SIZING}


@tool("fnotes_backtest", READ)
def backtest(
        rule: Annotated[str, Field(description="Rule name from fnotes_list_rules, e.g. 'vote', 'breakout'.")] = "vote",
        sizing: Annotated[Literal["full", "risk_scaled"], Field(description="Position sizing mode.")] = "full",
        fee_bps: Annotated[float, Field(ge=0, le=500, description="One-way cost in basis points of traded value.")] = 5.0,
        drawdown_halt: Annotated[float, Field(gt=0, le=1, description="Drawdown that stops trading for good, e.g. 0.2.")] = 0.20,
        data: Data = None) -> dict:
    """Backtest a long-or-cash rule with next-close fills, fees and a drawdown halt, and report
    the checks that could prove it wrong: buy-and-hold and constant-exposure baselines, a
    look-ahead truncation test, shifted-date placebos and a fee sweep. Needs 300+ closes."""
    frame, label = sources.load(data)
    return {"source": label, **bt.run(frame["Close"], rule, sizing, fee_bps, drawdown_halt)}


# ---------------------------------------------------------------- options
Kind = Annotated[Literal["call", "put"], Field(description="Option type.")]
Spot = Annotated[float, Field(gt=0, description="Current underlying price.")]
Strike = Annotated[float, Field(gt=0, description="Strike price.")]
Years = Annotated[float, Field(gt=0, le=50, description="Time to expiry in years, e.g. 0.25 for three months.")]
Rate = Annotated[float, Field(ge=-0.1, le=0.5, description="Continuously compounded risk-free rate, decimal.")]
Yield = Annotated[float, Field(ge=0, le=0.5, description="Continuous dividend yield, decimal.")]


@tool("fnotes_price_option", READ)
def price_option(spot: Spot, strike: Strike, years: Years,
                 vol: Annotated[float, Field(gt=0, le=5, description="Annual volatility, decimal (0.2 = 20%).")],
                 kind: Kind = "call",
                 style: Annotated[Literal["european", "american"], Field(description="Exercise style.")] = "european",
                 rate: Rate = 0.03, dividend_yield: Yield = 0.0) -> dict:
    """Price a vanilla option with Greeks. European uses Black-Scholes and is cross-checked on a
    binomial tree, with the put-call parity residual; American uses a 500-step tree and reports
    the early-exercise premium (puts with no yield are also checked on a finite-difference grid)."""
    return options.price(spot, strike, years, vol, rate, dividend_yield, kind, style)


@tool("fnotes_implied_volatility", READ)
def implied_volatility(premium: Annotated[float, Field(gt=0, description="Option price to invert.")],
                       spot: Spot, strike: Strike, years: Years, kind: Kind = "call",
                       rate: Rate = 0.03, dividend_yield: Yield = 0.0) -> dict:
    """Find the Black-Scholes volatility that reproduces a European option premium, and reprice
    it as a check. Explains the valid price range when no volatility fits."""
    return options.implied_vol(premium, spot, strike, years, rate, dividend_yield, kind)


# ---------------------------------------------------------------- paper ledger
Account = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[\w\- ]+$",
                               description="Paper account name, e.g. 'test-1'.")]


@tool("fnotes_paper_create_account", WRITE)
def paper_create(account: Account,
                 starting_cash: Annotated[float, Field(gt=0, le=1e12, description="Simulated starting cash.")] = 100_000.0,
                 fee_bps: Annotated[float, Field(ge=0, le=500, description="Fee per fill, basis points of notional.")] = 5.0) -> dict:
    """Create a simulated paper-trading account. No real money or broker is involved."""
    return ledger.create(account, starting_cash, fee_bps)


@tool("fnotes_paper_submit_order", WRITE)
def paper_submit(account: Account,
                 symbol: Annotated[str, Field(min_length=1, max_length=20, pattern=r"^[A-Za-z0-9.\-_/]+$",
                                              description="Instrument label, e.g. 'SPY'. Not validated against any market.")],
                 side: Annotated[Literal["buy", "sell"], Field(description="Buy or sell (long-only; no shorting).")],
                 quantity: Annotated[float, Field(gt=0, le=1e9, description="Units; fractions allowed.")],
                 price: Annotated[float, Field(gt=0, description="Fill price to record. The server has no market feed, so the caller supplies it.")],
                 note: Annotated[str, Field(max_length=200, description="Optional reason for the trade.")] = "") -> dict:
    """Record a simulated fill in a paper account at the given price plus the account fee.
    Rejects buys beyond available cash and sells beyond the position. Sends nothing anywhere."""
    return ledger.submit(account, symbol.upper(), side, quantity, price, note)


@tool("fnotes_paper_get_account", READ)
def paper_get(account: Account,
              marks: Annotated[dict[str, float] | None, Field(default=None, description="Optional current prices by symbol "
                                                                                    "for marking positions, e.g. {'SPY': 512.3}.")] = None) -> dict:
    """Show a paper account's cash, positions, equity and P&L, with a reconciliation check that
    replays every order. Positions are marked at supplied prices, else at their last fill."""
    return ledger.status(account, {k.upper(): v for k, v in (marks or {}).items()})


@tool("fnotes_paper_list_orders", READ)
def paper_orders(account: Account,
                 limit: Annotated[int, Field(ge=1, le=1000, description="Most recent orders to return.")] = 50) -> dict:
    """List the simulated orders recorded in a paper account, newest last."""
    return ledger.history(account, limit)


@tool("fnotes_paper_list_accounts", READ)
def paper_accounts() -> dict:
    """List paper account names on this server."""
    return {"accounts": sorted(ledger.accounts)}


@tool("fnotes_paper_reset_account", DESTROY)
def paper_reset(account: Account) -> dict:
    """Erase every order in a paper account and restore its starting cash."""
    return ledger.reset(account)


@tool("fnotes_paper_delete_account", DESTROY)
def paper_delete(account: Account) -> dict:
    """Delete a paper account and its order history."""
    return ledger.delete(account)
