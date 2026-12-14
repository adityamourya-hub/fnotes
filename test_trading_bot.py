"""Accounting, time boundaries and independent reproduction of training steps."""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import pandas as pd

if find_spec("torch") is None or find_spec("gymnasium") is None:
    raise unittest.SkipTest("RL tests require requirements-rl.txt")

from gymnasium.utils.env_checker import check_env
import torch
import trading_bot as bot


class TradingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.threads = torch.get_num_threads()
        torch.set_num_threads(1)
        cls.raw = bot.bars().iloc[:220]
        cls.tape = bot.Tape.build(bot.features(cls.raw))

    @classmethod
    def tearDownClass(cls):
        torch.set_num_threads(cls.threads)

    def test_env(self):
        env = bot.TradingEnv(self.tape, (0, 5))
        check_env(env, skip_render_check=True)
        env.reset()
        with self.assertRaises(ValueError):
            env.step(2)
        for _ in range(5):
            env.step(1)
        with self.assertRaises(RuntimeError):
            env.step(1)

    def test_next_open_and_exit(self):
        # 100 -> 200 occurs before entry and earns nothing. Sell at the
        # following open of 240, ignoring the subsequent close of 60.
        f = pd.DataFrame({"Open": [100., 200., 240.], "Close": [100., 220., 60.]})
        tape = bot.Tape(f, np.zeros((3, 1, 1), dtype=np.float32))
        exit_early = bot.replay(tape, (0, 2), np.array([[1, 1], [0, 0], [0, 0]]), bps=100)
        self.assertAlmostEqual(exit_early.equity.iloc[-1], 240*.99/(200*1.01))
        self.assertEqual(exit_early.trade.tolist(), [1, -1])
        hold = bot.replay(tape, (0, 2), "hold", bps=100)
        self.assertAlmostEqual(hold.equity.iloc[-1], 60*.99/(200*1.01))
        self.assertAlmostEqual(hold.fees.sum(), .01/1.01 + 60*.01/(200*1.01))
        self.assertEqual(hold.liquidation.sum(), 1)
        self.assertAlmostEqual(np.exp(hold.log_return.sum()), hold.equity.iloc[-1])

    def test_flat_and_round_trip(self):
        test = self.tape.splits()["test"]
        flat = bot.replay(self.tape, test, "cash")
        self.assertTrue((flat.equity == 1).all())
        same_day = bot.replay(self.tape, (5, 6), "hold", bps=0)
        self.assertEqual(bot.metrics(same_day).fills, 2)
        self.assertAlmostEqual(same_day.equity.iloc[0],
                               self.tape.frame.Close.iloc[6]/self.tape.frame.Open.iloc[6])

    def test_no_overlap(self):
        indexes = []
        for a, b in self.tape.splits().values():
            indexes.extend(range(a+1, b+1))
        self.assertEqual(indexes, list(range(1, len(self.tape.frame))))

    def test_future_cannot_change_training(self):
        end = self.tape.splits()["train"][1]
        changed = self.raw.copy()
        changed.loc[changed.index > self.tape.frame.index[end], :] *= 3
        other = bot.Tape.build(bot.features(changed))
        np.testing.assert_array_equal(self.tape.windows[:end+1], other.windows[:end+1])
        self.assertFalse(np.array_equal(self.tape.windows, other.windows))
        a, ha = bot.fit(self.tape, updates=3)
        b, hb = bot.fit(other, updates=3)
        pd.testing.assert_frame_equal(ha, hb)
        for x, y in zip(a.parameters(), b.parameters()):
            torch.testing.assert_close(x, y, rtol=0, atol=0)

    def test_rollout_matches_gym(self):
        days = np.arange(24).reshape(3, 8)
        held, chosen, reward = bot._rollout(
            self.tape, days, np.full((3, 8, 2), .5), np.random.default_rng(13), .001)
        for i, row in enumerate(days):
            env = bot.TradingEnv(self.tape, (row[0], row[-1]+1), bps=10)
            state, _ = env.reset()
            for j, action in enumerate(chosen[i]):
                self.assertEqual(held[i, j], state["held"])
                state, r, *_ = env.step(action)
                self.assertAlmostEqual(100*r, reward[i, j], places=5)

    def test_gae_terminal(self):
        r = torch.tensor([[1., 3.]])
        v = torch.tensor([[.5, 2.]])
        torch.testing.assert_close(bot.advantages(r, v, gamma=.5, decay=1),
                                   torch.tensor([[2., 1.]]))

    def test_csv(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "bars.csv"
            self.raw.iloc[::-1].to_csv(path)
            pd.testing.assert_frame_equal(bot.bars(path), self.raw)
            for invalid in [self.raw.assign(High=0), self.raw.assign(Volume=-1),
                            pd.concat([self.raw, self.raw.iloc[:1]])]:
                invalid.to_csv(path)
                with self.assertRaises(ValueError):
                    bot.bars(path)
