"""Regression checks for the two paper desks and the pricing examples."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import pandas as pd
from models import bs, delta, tree, implied
import desk


class Checks(unittest.TestCase):
    def setUp(self):
        self.x=desk.read()

    def test_fixture(self):
        y=desk.read(Path(__file__).with_name('quotes.csv'))
        pd.testing.assert_frame_equal(self.x,y)
        pd.testing.assert_frame_equal(desk.replay(self.x)[1],desk.replay(y)[1])

    def test_invalid_tape(self):
        x=self.x
        with TemporaryDirectory() as root:
            f=Path(root)/'bad.csv'
            for bad in [x.assign(ask=0),x.iloc[:-1],x.iloc[::-1],x.drop(5),
                        x.assign(age_ms=-2),x.assign(rate=np.nan),x.assign(borrow_ok=2),
                        x.assign(strike=x.strike+x.day),x.drop(columns=['pb'])]:
                bad.to_csv(f,index=False)
                with self.assertRaises(ValueError):
                    desk.read(f)

    def test_cashflows(self):
        log,book=desk.replay(self.x)
        self.assertEqual(len(book),9)
        self.assertTrue(book.expiry.is_unique)
        self.assertTrue((book.fill==book.decision+1).all())
        self.assertTrue((book.net_pv>.04).all())
        row=log.iloc[4]
        expected=row.cb-row.pa-row.ask+row.strike*np.exp(-row.rate*16/252)-.03
        self.assertAlmostEqual(expected,book.net_pv.iloc[0])
        for s in [0,50,100,1000]:
            for k in self.x.strike.unique():
                self.assertAlmostEqual(s+max(k-s,0)-max(s-k,0)-k,0)

    def test_controls(self):
        self.assertTrue(desk.replay(self.x,fee=.5)[1].empty)
        self.assertTrue(desk.replay(self.x.assign(age_ms=999))[1].empty)
        self.assertEqual(len(desk.replay(self.x.assign(borrow_ok=0))[1]),6)
        self.assertTrue(desk.replay(self.x.iloc[42:63])[1].empty)
        x=self.x.copy()
        mid=(x.ask+x.bid)/2
        for a,b,d in [('cb','ca',1),('pb','pa',-1)]:
            x[a]=x[b]=bs(mid,x.strike,(x.expiry-x.day)/252,.21,x.rate,side=d)
        self.assertTrue(desk.replay(x)[1].empty)

    def test_prefix(self):
        old=desk.replay(self.x)[0]
        for j in [3,4,5,111,301]:
            changed=self.x.copy()
            changed.loc[j:,'cb']+=.75
            changed.loc[j:,'ca']+=.75
            new=desk.replay(changed)[0]
            pd.testing.assert_frame_equal(new.iloc[:j],old.iloc[:j])

    def test_hedge(self):
        for _,g in self.x.groupby('expiry'):
            h=desk.hedge_call(g)
            self.assertAlmostEqual(h.units.iloc[-1],0.)
            flows=h.option_flow+h.interest-h.price*h.order-h.fee
            np.testing.assert_allclose(h.cash,flows.cumsum(),atol=1e-10)
            self.assertAlmostEqual(h.option_flow.iloc[0],g.cb.iloc[1])
            self.assertAlmostEqual(h.option_flow.iloc[-1],-max(h.spot.iloc[-1]-g.strike.iloc[0],0))
            self.assertAlmostEqual(h.units.iloc[0],delta(0.5*(g.bid.iloc[0]+g.ask.iloc[0]),
                g.strike.iloc[0],20/252,.21,.03))

    def test_stale_hedge(self):
        g=self.x.iloc[:21].copy()
        g.loc[5,'age_ms']=300
        h=desk.hedge_call(g,band=0)
        self.assertEqual(h.loc[h.day==5,'order'].iloc[0],0)
        g.loc[20,'age_ms']=900
        with self.assertRaises(ValueError):
            desk.hedge_call(g)

    def test_parity_and_inversion(self):
        K=np.arange(70,140,5)
        c=bs(100,K,q=.01)
        p=bs(100,K,q=.01,side=-1)
        np.testing.assert_allclose(c-p,100*np.exp(-.01)-K*np.exp(-.03))
        for k,mark in zip(K,c):
            self.assertAlmostEqual(implied(mark,100,k,1,q=.01),.20)
        self.assertAlmostEqual(float(bs(100,r=.05)),10.450583572185565)

    def test_exercise(self):
        self.assertGreater(tree(american=True),tree())
        self.assertAlmostEqual(tree(american=True,side=1),tree(side=1))
        self.assertLess(abs(tree(n=600)-bs(100,side=-1)),.01)


if __name__=='__main__':
    unittest.main()
