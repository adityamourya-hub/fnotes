# fnotes MCP server

[fnotes](../README.md) · [MCP lab notebooks](../McpLab/README.md) · [All notebooks by subject](../docs/index.md)

An [MCP](https://modelcontextprotocol.io) server that gives Claude, ChatGPT and other assistants the fnotes research tools: indicators, backtests that report the checks that could prove them wrong, option pricing with cross-checks, and a simulated paper-trading ledger. It reuses the repository's own code (`technical_indicators.py`, `WilmottLab/models.py`, `WilmottLab/paper.py`), so every number matches the notebooks.

**Nothing here trades.** There is no broker, exchange or market-data connection. Paper orders fill at the price the caller supplies. Results are research diagnostics, not investment advice.

## Tools

| Tool | What it does | Changes state |
| --- | --- | --- |
| `search`, `fetch` | Find and read any of the 86 notebooks (the shape ChatGPT deep research expects) | No |
| `fnotes_list_indicators`, `fnotes_compute_indicators` | RSI, moving averages, Bollinger bands, OBV, realized and GJR volatility, expected shortfall | No |
| `fnotes_list_rules`, `fnotes_backtest` | Long-or-cash rule with next-close fills, fees and a drawdown halt, plus buy-and-hold and constant-exposure baselines, a look-ahead truncation test, shifted-date placebos and a fee sweep | No |
| `fnotes_price_option` | European (Black–Scholes, tree cross-check, parity residual) or American (500-step tree, early-exercise premium, finite-difference check) with Greeks | No |
| `fnotes_implied_volatility` | Invert a European premium and reprice it; explains the valid range when nothing fits | No |
| `fnotes_paper_create_account`, `…_submit_order`, `…_get_account`, `…_list_orders`, `…_list_accounts` | Simulated long-only ledger with fees, rejections and a replay-based reconciliation | Paper ledger only |
| `fnotes_paper_reset_account`, `fnotes_paper_delete_account` | Clear or remove a paper account | Paper ledger only (marked destructive) |

Every tool carries MCP annotations (`readOnlyHint`, `destructiveHint`, …) so clients can decide which calls need confirmation.

**Price data.** Each data tool takes an optional `data` object. Leave it out to use the repository's synthetic market, or set `data.csv_text` to a `Date,Close[,Volume,High,Low]` CSV (YYYY-MM-DD, oldest first). Over stdio, `data.csv_path` can also point at a local file; it is disabled over HTTP.

## Install

From a clone of this repository, with Python 3.11+:

```sh
python -m venv .venv && source .venv/bin/activate
python -m pip install -r fnotes_mcp/requirements.txt
```

## Connect Claude

**Claude Desktop.** Add this to `claude_desktop_config.json` (Settings → Developer → Edit Config), using absolute paths, then restart Claude:

```json
{
  "mcpServers": {
    "fnotes": {
      "command": "/path/to/fnotes/.venv/bin/python",
      "args": ["-m", "fnotes_mcp"],
      "cwd": "/path/to/fnotes"
    }
  }
}
```

**Claude Code.** From the repository root:

```sh
claude mcp add fnotes -- "$PWD/.venv/bin/python" -m fnotes_mcp
```

**Claude on the web, or a team.** Run the HTTP server below and add its `https://…/mcp` URL as a custom connector.

## Connect ChatGPT

ChatGPT connects to remote servers only, so run the HTTP transport and put it behind HTTPS:

```sh
python -m fnotes_mcp --http --host 0.0.0.0 --port 8000 --allowed-host your-host.example.com
```

For a quick test, a tunnel such as `ngrok http 8000` gives you a public HTTPS URL. Pass its hostname to `--allowed-host`.

1. In ChatGPT, turn on **Settings → Apps → Advanced settings → Developer mode**. It is needed for the backtest, pricing and paper tools, and plan availability varies.
2. Choose **Create app** and enter `https://your-host.example.com/mcp`.
3. In a chat, add the app from the composer's Developer mode menu.

Deep research and company knowledge use only `search` and `fetch`, which this server provides.

The HTTP server is stateless JSON over streamable HTTP and has **no authentication**. Anyone who can reach the URL can call the tools and see or edit the shared paper accounts. Put it behind your own authentication or a private network before sharing it.

## Configuration

| Setting | Default | Meaning |
| --- | --- | --- |
| `--http` | off | Serve streamable HTTP at `/mcp` instead of stdio |
| `--host`, `--port` | `127.0.0.1`, `8000` (or `$PORT`) | HTTP bind address |
| `--allowed-host` | none | Public hostname to accept behind a proxy or tunnel (repeatable) |
| `FNOTES_PAPER_FILE` | unset | JSON file that keeps paper accounts across restarts; otherwise they live in memory |

## Check it

```sh
cd McpLab && python -m unittest        # protocol-level tests
npx @modelcontextprotocol/inspector python -m fnotes_mcp   # browse the tools interactively
```

The [MCP lab](../McpLab/README.md) calls every tool through the protocol and checks the results against the lab engines and hand calculations.
