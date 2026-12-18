"""Regression checks for the worked comparison on the bundled synthetic path."""
import unittest

from fee_sweep import compare
from paper import prices


class FeeSweepTests(unittest.TestCase):
    def test_exit_timing_reverses_the_ranking(self):
        table = compare(prices().A)
        stopped = table.loc["20%"]
        ongoing = table.loc["off"]
        self.assertTrue(ongoing.trigger.isna().all())
        self.assertTrue(ongoing.exit_due.isna().all())
        self.assertTrue((stopped.exit_due > stopped.trigger).all())
        self.assertLess(stopped.loc[5, "exit_due"], stopped.loc[0, "exit_due"])
        self.assertEqual(stopped.loc[0, "fees"], 0)
        self.assertGreater(stopped.loc[5, "fees"], 0)
        self.assertGreater(stopped.loc[5, "final_nav"], stopped.loc[0, "final_nav"])
        self.assertLess(ongoing.loc[5, "final_nav"], ongoing.loc[0, "final_nav"])
