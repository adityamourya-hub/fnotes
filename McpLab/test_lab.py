"""Protocol-level tests for the fnotes MCP server. Skipped when the mcp package is absent."""
import asyncio
import importlib.util
import unittest

import numpy as np
import pandas as pd

HAVE_MCP = importlib.util.find_spec("mcp") is not None
if HAVE_MCP:
    from mcpview import ROOT, call, to_csv, tools
    from fnotes_mcp.engines import paper
    from fnotes_mcp import server


def run(coro):
    return asyncio.run(coro)


@unittest.skipUnless(HAVE_MCP, "install mcp>=2 to test the MCP server")
class ServerTests(unittest.TestCase):
    def test_tool_list_and_annotations(self):
        listed = {t.name: t for t in run(tools())}
        self.assertIn("search", listed)
        self.assertIn("fetch", listed)
        for name, t in listed.items():
            self.assertIsNotNone(t.annotations, name)
            if not t.annotations.read_only_hint:
                self.assertTrue(name.startswith("fnotes_paper_"), name)
            self.assertFalse(t.annotations.open_world_hint, name)

    def test_search_and_fetch_follow_chatgpt_shape(self):
        hits = run(call("search", query="look-ahead fill timing validation"))["results"]
        self.assertTrue(hits)
        self.assertTrue({"id", "title", "url"} <= set(hits[0]))
        doc = run(call("fetch", id=hits[0]["id"]))
        self.assertTrue({"id", "title", "text", "url", "metadata"} <= set(doc))
        self.assertTrue((ROOT / (doc["id"] + ".ipynb")).is_file())

    def test_indicators_ignore_future_rows(self):
        px = paper.sample(400)[["A"]].rename(columns={"A": "Close"})
        full = run(call("fnotes_compute_indicators", indicators=["relative_strength_index", "realized_volatility"],
                        rows=500, data={"csv_text": to_csv(px)}))["latest"]
        part = run(call("fnotes_compute_indicators", indicators=["relative_strength_index", "realized_volatility"],
                        rows=500, data={"csv_text": to_csv(px.iloc[:300])}))["latest"]
        self.assertEqual(full[:300], part)

    def test_backtest_matches_lab_engine(self):
        result = run(call("fnotes_backtest", rule="vote", fee_bps=5))
        close = paper.sample().A.rename("asset")
        signal = paper.indicators(close)["vote"]
        expected = paper.report(paper.run(close, signal, bps=5))["net %"]
        self.assertAlmostEqual(result["strategy"]["net %"], round(expected, 4), places=4)
        self.assertTrue(result["lookahead_check"]["passed"])
        self.assertEqual(len(result["fee_sweep"]), 4)

    def test_option_identities(self):
        call_ = run(call("fnotes_price_option", spot=100, strike=100, years=1, vol=0.2))
        self.assertAlmostEqual(call_["price"], 9.413403, places=5)
        self.assertLess(abs(call_["cross_check"]["difference"]), 0.01)
        iv = run(call("fnotes_implied_volatility", premium=call_["price"], spot=100, strike=100, years=1))
        self.assertAlmostEqual(iv["implied_vol"], 0.2, places=6)
        put = run(call("fnotes_price_option", spot=100, strike=100, years=1, vol=0.2, kind="put", style="american"))
        self.assertGreater(put["early_exercise_premium"], 0)
        self.assertLess(abs(put["cross_check"]["difference"]), 0.01)

    def test_errors_explain_the_fix(self):
        with self.assertRaisesRegex(RuntimeError, "Choose one of"):
            run(call("fnotes_backtest", rule="astrology"))
        with self.assertRaisesRegex(RuntimeError, "worth between"):
            run(call("fnotes_implied_volatility", premium=500, spot=100, strike=100, years=1))

    def test_paper_ledger_reconciles(self):
        server.ledger.accounts.pop("unit", None)
        run(call("fnotes_paper_create_account", account="unit", starting_cash=1000, fee_bps=10))
        run(call("fnotes_paper_submit_order", account="unit", symbol="abc", side="buy", quantity=5, price=100))
        state = run(call("fnotes_paper_submit_order", account="unit", symbol="ABC", side="sell", quantity=2, price=110))
        self.assertAlmostEqual(state["cash"], 1000 - 500.5 + 220 - 0.22, places=2)
        self.assertEqual(state["pnl"]["realized"], 20.0)
        self.assertTrue(state["reconciliation"]["passed"])
        with self.assertRaisesRegex(RuntimeError, "only 3.0 held"):
            run(call("fnotes_paper_submit_order", account="unit", symbol="ABC", side="sell", quantity=4, price=110))
        with self.assertRaisesRegex(RuntimeError, "costs"):
            run(call("fnotes_paper_submit_order", account="unit", symbol="ABC", side="buy", quantity=100, price=110))
        run(call("fnotes_paper_delete_account", account="unit"))


if __name__ == "__main__":
    unittest.main()
