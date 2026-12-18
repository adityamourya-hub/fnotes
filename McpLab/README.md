# MCP lab · research tools for AI assistants

[fnotes](../README.md) · [All notebooks by subject](../docs/index.md) · [Server guide](../fnotes_mcp/README.md)

**Can an assistant report a backtest without its caveats?** Not through this server. [`fnotes_backtest`](02_Backtest_checks.ipynb) returns the constant-exposure baseline, a look-ahead test, shifted-date placebos and a fee sweep in the same response as the headline return.

These five notebooks call the [fnotes MCP server](../fnotes_mcp/README.md) through the MCP protocol, the same way Claude or ChatGPT do, and check every answer against the lab engines or a hand calculation. All inputs are synthetic by default. The paper ledger is simulated and no broker is involved.

## Default run

On the default synthetic history, the `vote`, `breakout` and `trend` rules lost 4.90%, 16.06% and 15.48% against a 25.75% loss for buy-and-hold. Each lost more than a constant holding at the same average exposure, which lost between 1.44% and 1.97%. Sitting mostly in cash explains the gap to buy-and-hold, not timing. The vote beat 68% of its shifted-date placebos and the other two about 10–12%. The look-ahead test passed for all three.

## Run locally

From this folder with Python 3.11+:

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest
python3 -m jupyterlab
```

To re-execute and overwrite the saved outputs, run `python3 verify.py`.

## Experiments

| # | Notebook | What it checks |
| --- | --- | --- |
| 00 | [Connect an assistant to the research tools](00_Connect.ipynb) | Tool list and annotations; search and fetch over the library |
| 01 | [Compute features through the protocol](01_Indicators.ipynb) | Indicator values are unchanged when future rows are removed |
| 02 | [Backtest a rule with its checks attached](02_Backtest_checks.ipynb) | Baselines, placebos and fee sweep; the tool matches `WilmottLab/paper.py` |
| 03 | [Price and invert options with cross-checks](03_Options.ipynb) | Tree and grid cross-checks, implied-volatility round trip, early-exercise premium |
| 04 | [Keep a simulated ledger that reconciles](04_Paper_ledger.ipynb) | Rejections, and cash and equity rebuilt by hand from the fills |

`mcpview.py` opens an in-memory MCP client for each call. `test_lab.py` covers the tool list, ChatGPT's search and fetch shape, prefix invariance, engine agreement, option identities, error messages and ledger reconciliation.
