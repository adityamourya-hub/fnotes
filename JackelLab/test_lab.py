import unittest
import numpy as np
import pandas as pd
import mc, paper


class Checks(unittest.TestCase):
    def test_covariance(self):
        for n in [7,16]:
            t=np.arange(1,n+1)/n
            for scheme in ['pca','steps','bridge']:
                B=mc.brownian(np.eye(n),scheme)
                np.testing.assert_allclose(B.T@B,np.minimum.outer(t,t),atol=1e-12)

    def test_draws(self):
        for name in ['sobol','iid','antithetic','lhs','halton']:
            z=mc.normals(2048,5,name)
            assert np.isfinite(z).all()
            np.testing.assert_array_equal(z,mc.normals(2048,5,name))
        with self.assertRaises(ValueError):
            mc.normals(513,5,'sobol')

    def test_barrier(self):
        u=np.random.default_rng(42).random((50000,12))
        z=mc.ndtri(u)
        s=100*np.exp(np.cumsum(.01/12+.2*z/np.sqrt(12),axis=1))
        raw=np.exp(-.03)*np.maximum(s[:,-1]-100,0)*(s.max(1)<125)
        adj=mc.barrier(u)
        self.assertLess(abs(raw.mean()-adj.mean()),.15)
        self.assertLess(adj.std(),raw.std())
        self.assertLess(adj.mean(),mc.call())

    def test_prefix(self):
        s=paper.sample(450).A
        for method in ['iid','antithetic','sobol','lhs','bootstrap','halton']:
            a=mc.replay(s,method,n=512)
            b=mc.replay(s[:-30],method,n=512)
            pd.testing.assert_frame_equal(a[:-30],b)
            np.testing.assert_allclose(a.cash+a.units_asset*a.close,a.nav)
            self.assertTrue(a.target.between(0,.8).all())

    def test_costs_and_delay(self):
        p=pd.Series([100.,200.,220.,220.],index=pd.bdate_range('2020-01-01',periods=4))
        w=pd.Series([.5,0.,0.,0.],index=p.index)
        b=paper.run(p,w,capital=1000,bps=10)
        np.testing.assert_allclose(b.nav,[1000,999.5,1048.95,1048.95])

    def test_csv(self):
        from pathlib import Path
        s=paper.prices(Path(__file__).with_name('synthetic.csv')).A
        np.testing.assert_allclose(s,paper.sample().A)
        with self.assertRaises(ValueError):
            mc.risks(s.iloc[::-1])

    def test_stop(self):
        p=pd.Series([100.,100.,70.,60.,120.],index=pd.bdate_range('2020-01-01',periods=5))
        b=paper.run(p,p*0+1,bps=0,capital=100)
        np.testing.assert_allclose(b.nav,[100,100,70,60,60])
        assert b.halted.iloc[-1]

if __name__=='__main__':
    unittest.main()
