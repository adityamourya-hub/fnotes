import unittest
import numpy as np
import pandas as pd
from paper import prices
from risk import signals, variance, replay

class RiskTests(unittest.TestCase):
    def test_leverage(self):
        np.testing.assert_allclose(variance([-1,1],[.1,.1,.5,.2],1),[.9,.65])

    def test_causality(self):
        s=prices().A
        pd.testing.assert_frame_equal(signals(s)[0].loc[:s.index[499]],signals(s.iloc[:500])[0])

    def test_stop(self):
        b=replay(prices().A)['GJR']
        self.assertTrue(b.halted.any())
        self.assertTrue((b.loc[b.halted.shift(fill_value=False),'units_asset']==0).all())
        self.assertTrue((b.gross<1+1e-9).all())
