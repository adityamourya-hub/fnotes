import unittest
import numpy as np
from paper import prices
from models import bs,delta
from desk import cycle

class DeskTests(unittest.TestCase):
    def setUp(self):
        self.s=prices().A.iloc[:43]

    def test_expiry(self):
        s=self.s
        z=cycle(s,'bare',option_bps=0)
        expected=bs(s.iloc[0],s.iloc[0],42/252,.22)*np.exp(.03*42/252)-max(s.iloc[-1]-s.iloc[0],0)
        self.assertAlmostEqual(z.pnl.iloc[-1],expected)

    def test_lag(self):
        z=cycle(self.s,'delta')
        self.assertEqual(z.shares.iloc[0],0)
        self.assertAlmostEqual(z.shares.iloc[1],delta(self.s.iloc[0],self.s.iloc[0],42/252,.22))

    def test_cash(self):
        z=cycle(self.s)
        gains=(z.shares.shift()*z.spot.diff()+z.calls.shift()*z.hedge_mark.diff()
               -z.liability_mark.diff()+z.cash.shift()*np.expm1(.03/252)-z.fee)
        np.testing.assert_allclose(gains.iloc[1:],z.pnl.diff().iloc[1:],atol=1e-10)
        self.assertEqual(z.pnl.iloc[-1],z.cash.iloc[-1])
