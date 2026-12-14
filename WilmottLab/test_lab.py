"""Regression tests for timing, accounting, model identities and source coverage."""
import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

import paper
import volbot
from models import bs, implied, delta, tree, fd, hedge, paths, lsm_put

ROOT = Path(__file__).resolve().parent


class PaperTests(unittest.TestCase):
    def setUp(self):
        self.s = paper.sample(550).A

    def test_prefix_invariance(self):
        s = self.s
        prefix = s.iloc[:400]
        pd.testing.assert_frame_equal(paper.indicators(s).iloc[:400],paper.indicators(prefix))
        pd.testing.assert_series_equal(paper.risk_scale(s).iloc[:400],paper.risk_scale(prefix))
        full = paper.portfolio_targets(paper.sample(550))
        # Truncate the exact same history for the optimizer.
        sub = paper.portfolio_targets(paper.sample(550).iloc[:400])
        for a,b in zip(full,sub):
            np.testing.assert_allclose(a.iloc[:400], b,equal_nan=True,atol=1e-10)

    def test_first_return_and_last_decision(self):
        s = pd.Series([100.,125.,150.,120.],index=self.s.index[:4])
        w = pd.Series([1.,0.,0.,1.],index=s.index)
        b = paper.run(s,w,capital=100,bps=0)
        np.testing.assert_allclose(b.nav,[100,100,120,120])
        self.assertEqual(b.next_asset.iloc[-1],1)
        self.assertEqual(b.units_asset.iloc[-1],0)

    def test_halt_is_delayed_and_latched(self):
        s = pd.Series([100.,100.,70.,60.,120.,120.],index=self.s.index[:6])
        b = paper.run(s,s*0+1,capital=100,bps=0,halt=.2)
        np.testing.assert_allclose(b.nav,[100,100,70,60,60,60])
        self.assertTrue(b.halted.iloc[2:].all())
        self.assertEqual(b.gross.iloc[2],1)
        self.assertEqual(b.gross.iloc[3],0)

    def test_round_trip_fees(self):
        s = self.s.iloc[:4]*0+100
        w = pd.Series([.5,0.,0.,0.],index=s.index)
        b = paper.run(s,w,bps=10,capital=1000)
        self.assertAlmostEqual(b.nav.iloc[-1],999)
        self.assertAlmostEqual(b.fee.sum(),1)
        full = paper.run(s,w*2,bps=10,capital=1000)
        self.assertGreaterEqual(full.cash.min(),-1e-10)
        self.assertLessEqual(full.gross.max(),1+1e-10)

    def test_book_reconciles(self):
        px = paper.sample(620)
        _,positions,_ = paper.portfolio_targets(px)
        b = paper.run(px,positions,allow_short=True,bps=9)
        qty = b[['units_A','units_B','units_C']].to_numpy()
        np.testing.assert_allclose(b.cash+(qty*px.to_numpy()).sum(1),b.nav)
        profit = (qty[:-1]*np.diff(px.to_numpy(),axis=0)).sum(1)
        np.testing.assert_allclose(np.diff(b.nav),profit-b.fee.iloc[1:]-b.borrow.iloc[1:],atol=1e-8)
        self.assertGreater(b.borrow.sum(),0)

    def test_reject_bad_targets(self):
        for x in [np.inf,np.nan,-.01,1.01]:
            with self.assertRaises(ValueError):
                paper.run(self.s,pd.Series(x,index=self.s.index))
        with self.assertRaises(ValueError):
            paper.run(self.s,self.s.iloc[::-1]*0)

    def test_data_adapter(self):
        with TemporaryDirectory() as d:
            path = Path(d)/'bars.csv'
            frame = self.s.to_frame('Close')
            frame.to_csv(path)
            np.testing.assert_allclose(paper.prices(path).A,self.s)
            for bad in [frame.iloc[::-1],frame.iloc[:20],pd.concat([frame,frame.tail(1)]),
                        frame.assign(Close=np.nan),frame.assign(Close=-1)]:
                bad.to_csv(path)
                with self.assertRaises(ValueError):
                    paper.prices(path)

    def test_csv_fixture(self):
        px = paper.prices(ROOT/'synthetic.csv')
        np.testing.assert_allclose(px,paper.sample())
        marks = volbot.inputs(ROOT/'synthetic.csv')
        np.testing.assert_allclose(marks,volbot.inputs())


class ModelTests(unittest.TestCase):
    def test_bs_limits_and_greeks(self):
        self.assertAlmostEqual(float(bs(100,r=.05)),10.450583572185565)
        self.assertAlmostEqual(float(bs(100,t=0,k=98)),2)
        self.assertEqual(float(bs(90,vol=0)),0)
        for sign in [-1,1]:
            self.assertAlmostEqual(delta(100,side=sign),float((bs(100.001,side=sign)-bs(99.999,side=sign))/.002),places=7)
        self.assertAlmostEqual(float(bs(100,q=.02)-bs(100,q=.02,side=-1)),
                               100*np.exp(-.02)-100*np.exp(-.03))

    def test_quote_roundtrip(self):
        for k in [80,100,125]:
            for side in [-1,1]:
                self.assertAlmostEqual(implied(float(bs(100,k,vol=.27,side=side)),100,k,1,side=side),.27)
        for invalid in [0,100,np.nan]:
            with self.assertRaises(ValueError):
                implied(invalid,100,100,1)

    def test_solver_agreement(self):
        p = float(bs(100,side=-1))
        self.assertLess(abs(tree()-p),.02)
        for theta in [0,.5,1.]:
            self.assertLess(abs(fd(n=800,theta=theta)-p),.04)
        self.assertLess(abs(fd(american=True)-tree(american=True)),.04)
        self.assertGreater(tree(american=True),tree())
        with self.assertRaises(ValueError):
            fd(n=5,theta=0)

    def test_settlement_with_cost(self):
        x = paths(300,21)
        free = hedge(x,r=0)
        charged = hedge(x,r=0,bps=5)
        np.testing.assert_allclose(free.seller_pnl-charged.seller_pnl,charged.fees,atol=1e-10)
        self.assertLess(abs(lsm_put(paths(8000,12),paths(8000,12,seed=8)).mean()-tree(american=True)),.4)

    def test_options_ledger_and_no_trade(self):
        data = volbot.inputs()
        summary, t = volbot.cycles(data)
        self.assertGreater(summary.entered.sum(),0)
        stock = (t.groupby('decision').units.shift()*t.groupby('decision').spot.diff()).groupby(t.decision).sum()
        executed = summary[summary.entered]
        np.testing.assert_allclose(stock,executed.stock_pnl,atol=1e-9)
        np.testing.assert_allclose(t.groupby('decision').last().net_value,executed.pnl)
        self.assertTrue((t.groupby('decision').last().units==0).all())
        empty,tape = volbot.cycles(data,threshold=100.)
        self.assertTrue(tape.empty and empty.pnl.sum()==0)

    def test_no_future_option_decisions(self):
        data = volbot.inputs()
        a,t = volbot.cycles(data,threshold=-1)
        later = data.copy()
        later.iloc[85,0] *= 1.3
        b,u = volbot.cycles(later,threshold=-1)
        self.assertEqual(t.units.iloc[0],u.units.iloc[0])
        self.assertEqual(a.strike.iloc[0],b.strike.iloc[0])
        self.assertNotEqual(a.premium.iloc[0],b.premium.iloc[0])
        sub,_ = volbot.cycles(data.iloc[:540],threshold=-1)
        pd.testing.assert_frame_equal(a.iloc[:len(sub)],sub)

    def test_index(self):
        rows = list(csv.DictReader((ROOT/'chapters.csv').read_text().splitlines()))
        self.assertEqual([int(r['chapter']) for r in rows],list(range(1,84)))
        self.assertTrue(all((ROOT/r['notebook']).exists() for r in rows))
        self.assertEqual(len(list(ROOT.glob('*.ipynb'))),24)


if __name__=='__main__':
    unittest.main()
