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

    def test_factor_forecast(self):
        # Notebook 08 includes a low-variance factor near the optimizer boundary.
        from risk import fit
        r = 100 * np.log(prices().iloc[:320]).diff().dropna()
        _, rotation = np.linalg.eigh(r.cov())
        factors = (r - r.mean()).to_numpy() @ rotation
        forecasts = []
        for x in factors.T:
            params = fit(x)
            self.assertLess(params[1] + params[2] + params[3] / 2, 1)
            forecasts.append(variance(x, params, np.mean(x*x))[-1])
        covariance = (rotation * forecasts) @ rotation.T
        self.assertTrue(np.isfinite(covariance).all())
        self.assertTrue((np.linalg.eigvalsh(covariance) > 0).all())
