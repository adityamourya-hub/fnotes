"""Reusable pricing experiments. Rates and volatilities are annual decimals."""
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.optimize import brentq
from scipy.linalg import solve_banded


def bs(s, k=100., t=1., vol=.2, r=.03, q=0., side=1):
    """European option, side +1 call, -1 put. Vectorized, includes expiry."""
    s, k, t, vol = np.broadcast_arrays(*[np.asarray(x,float) for x in (s,k,t,vol)])
    if (side not in (-1, 1) or (s<=0).any() or (k<=0).any() or (vol<0).any()
            or (t<0).any() or not all(np.isfinite(x).all() for x in (s,k,t,vol,r,q))):
        raise ValueError('Invalid pricing inputs')
    a, b = s*np.exp(-q*t), k*np.exp(-r*t)
    v = vol*np.sqrt(t)
    d = np.log(a/b)/np.where(v>0, v, 1)+.5*v
    val = side*(a*ndtr(side*d) - b*ndtr(side*(d-v)))
    return np.where(v>0, val, np.maximum(side*(a-b),0.))


def delta(s, k=100., t=1., vol=.2, r=.03, q=0., side=1):
    if np.any(np.asarray(t)<=0) or np.any(np.asarray(vol)<=0) or side not in (-1, 1):
        raise ValueError('Positive tenor and volatility required')
    d = (np.log(np.asarray(s)/k)+(r-q+.5*vol**2)*t)/(vol*np.sqrt(t))
    return side*np.exp(-q*t)*ndtr(side*d)


def implied(premium, s, k, t, r=.03, q=0., side=1):
    """Bracketed inversion for a scalar price with finite positive IV."""
    f = lambda v: float(bs(s,k,t,v,r,q,side))-premium
    if t <= 0 or not f(0) < 0 < f(8):
        raise ValueError('Outside supported price interval or expired')
    return brentq(f, 0, 8, xtol=1e-12)


def tree(s=100., k=100., t=1., vol=.2, r=.03, q=0., n=250, side=-1, american=False):
    dt = t/n
    u = np.exp(vol*np.sqrt(dt))
    p = (np.exp((r-q)*dt)-1/u)/(u-1/u)
    if not 0 < p < 1:
        raise ValueError('Invalid tree probability. Refine the grid.')
    def payoff(j):
        return np.maximum(side*(s*u**(2*np.arange(j+1)-j)-k), 0.)
    v = payoff(n)
    for j in reversed(range(n)):
        v = np.exp(-r*dt)*((1-p)*v[:-1]+p*v[1:])
        if american:
            v = np.maximum(payoff(j), v)
    return float(v[0])


def paths(count=6000, steps=52, t=1., s=100., mu=.03, vol=.2, seed=7):
    """Lognormal paths including column zero. Supply the intended drift explicitly."""
    z = np.random.default_rng(seed).normal(size=(count, steps))
    dt = t/steps
    logret = (mu-vol**2/2)*dt + vol*np.sqrt(dt)*z
    return s*np.exp(np.c_[np.zeros(count), np.cumsum(logret, axis=1)])


def hedge(paths_, k=100., premium_vol=.2, hedge_vol=.2, t=1., r=.03,
          every=1, band=0., bps=0., side=1):
    """Seller of one European option with self-financing stock and cash.
    Model marks and trades occur together at discrete hedge times. No dividends.
    """
    steps = paths_.shape[1]-1
    dt = t/steps
    cash = bs(paths_[:,0], k,t,premium_vol,r,side=side)
    units = np.zeros_like(cash)
    volume = np.zeros_like(cash)
    for j, spot in enumerate(paths_.T):
        if j:
            cash *= np.exp(r*dt)
        if j == steps:
            desired = 0.
        elif j % every == 0:
            target = delta(spot,k,(steps-j)*dt,hedge_vol,r,side=side)
            desired = np.where(abs(target-units)>band, target, units)
        else:
            continue
        flow = (desired-units)*spot
        volume += abs(flow)
        cash -= flow + abs(flow)*bps/10000
        units = desired
    pnl = cash - np.maximum(side*(spot-k),0)
    return pd.DataFrame({'seller_pnl':pnl,'notional':volume,'fees':volume*bps/10000})
