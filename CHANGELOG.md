# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added

- `fnotes_mcp`, an MCP server for Claude, ChatGPT and other assistants over stdio or streamable HTTP. It provides indicators, backtests with baselines, look-ahead, placebo and fee checks, option pricing with cross-checks, a simulated paper ledger, and `search`/`fetch` over the notebooks.
- `McpLab`, five executed notebooks and protocol-level tests that call every tool and check the results.

## [0.1.0] — first public release

### Added

- Five book labs with 80 executed notebooks: Wilmott (24), Jäckel (17), Musiela–Rutkowski (20), Levy (9) and Björk (10), each with a guide, chapter map, offline reader and unit tests.
- A recurrent actor–critic (A2C) trading experiment with next-open fills and a shifted-date timing test.
- `technical_indicators`, an installable module with 13 pandas indicators.
- Subject index, parameter reference, six worked investigations and a Python guide in `docs/`.
- `check.py`, which runs every unit test and audits the saved execution state of all 81 notebooks, run in CI on every push.
- MIT license, code of conduct, security policy, citation metadata, and issue and pull-request templates.
