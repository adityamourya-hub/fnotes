import unittest
import numpy as np
import pandas as pd
import technical_indicators as ti


def features(df):
    for f in (ti.moving_average, ti.exponential_moving_average, ti.momentum,
              ti.rate_of_change, ti.bollinger_bands, ti.relative_strength_index,
              ti.realized_volatility, ti.gjr_volatility, ti.expected_shortfall,
              ti.trend_target):
        df = df.pipe(f)
    return df.pipe(ti.call_greeks, 100, 63)


class Indicators(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({"Close": np.arange(100., 260.)},
                               index=pd.bdate_range("2020-01-01", periods=160))

    def test_prefix(self):
        orig = self.df.copy()
        out = features(self.df)
        pd.testing.assert_frame_equal(orig, self.df)
        pd.testing.assert_frame_equal(out.iloc[:130], features(self.df.iloc[:130]))
        self.assertEqual(out.Target.first_valid_index(), orig.index[99])
        self.assertTrue(out.Target.dropna().between(0, 1).all())

    def test_indicators(self):
        out = features(self.df)
        self.assertEqual(out.MA_20.iloc[19], 109.5)
        self.assertEqual(out.RSI_14.iloc[-1], 100)
        self.assertEqual(out.Momentum_10.iloc[10], 10)
        self.assertAlmostEqual(out.ROC_10.iloc[10], 0.1)
        self.assertGreater(out.ES95_5.iloc[-1], 0)
        flat = features(self.df.assign(Close=100))
        self.assertEqual(flat.RSI_14.iloc[-1], 50)
        self.assertEqual(flat.ES95_5.iloc[-1], 0)

    def test_options(self):
        out = ti.call_greeks(self.df, 100, 252)
        self.assertAlmostEqual(out.Call.iloc[0], 9.41340338, places=6)
        out["Put"] = out.Call - out.Close + 100*np.exp(-0.03)
        out["Put"] = out.Put.clip(lower=0)
        np.testing.assert_allclose(ti.parity_gap(out, 100, 252).ParityGap, 0, atol=1e-10)
        self.assertTrue(out.Delta.between(0, 1).all())

    def test_rejections(self):
        for bad in [self.df.iloc[::-1], self.df.assign(Close=0),
                    self.df.assign(Close=np.nan), self.df.assign(MA_20=0)]:
            with self.assertRaises(ValueError):
                ti.moving_average(bad)
        with self.assertRaises(ValueError):
            ti.gjr_volatility(self.df, beta=1)

    def test_negative_shock(self):
        vol = lambda sign: ti.gjr_volatility(pd.DataFrame(
            {"Close": [100., 100*np.exp(sign*.05)]})).GJR_vol.iloc[-1]
        self.assertGreater(vol(-1), vol(1))

    def test_obv(self):
        df = pd.DataFrame({"Close": [3, 5, 5, 4], "Volume": [9, 7, 6, 2]})
        self.assertEqual(ti.on_balance_volume(df).OBV.tolist(), [0, 7, 7, 5])
        self.assertNotIn("OBV", df)
        for bad in (-1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                ti.on_balance_volume(df.assign(Volume=bad))
