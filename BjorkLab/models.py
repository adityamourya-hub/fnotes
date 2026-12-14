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


def fd(m=120, n=240, theta=.5, american=False, side=-1, vol=.2, r=.03,
       k=100., t=1., s=100., dividend=0., bound=None):
    """Spot-grid theta scheme. Exercise by projection after each step.
    Optional midlife cash dividend. For explicit steps bound=(low, high, worst)
    selects volatility by the sign of gamma. No continuous yield.
    """
    dt = t/n
    grid = np.linspace(0,3*k,m+1)
    i = np.arange(1,m,dtype=float)
    payoff = np.maximum(side*(grid-k),0.)
    v = payoff.copy()
    if bound is not None and theta != 0:
        raise ValueError('Gamma switching requires explicit steps here')
    if not (0 <= theta <= 1 and 0 <= s <= grid[-1]):
        raise ValueError('Invalid scheme or interpolation spot')
    if theta < .5 and (1-theta)*dt*((bound[1] if bound else vol)**2*m*m+r)>1:
        raise ValueError('Increase time steps for explicit stability')
    for j in range(1,n+1):
        tau = j*dt
        sigma = vol
        if bound:
            low, high, worst = bound
            gamma = np.diff(v,2)
            sigma = np.where(gamma >= 0, low if worst else high, high if worst else low)
        a = .5*dt*((sigma*i)**2-r*i)
        b = -dt*((sigma*i)**2+r)
        c = .5*dt*((sigma*i)**2+r*i)
        left = (k if american else k*np.exp(-r*tau)) if side == -1 else 0.
        right = grid[-1]-k*np.exp(-r*tau) if side == 1 else 0.
        if side == 1 and dividend and j > n//2:
            right -= dividend*np.exp(-r*(tau-t/2))
        rhs = v[1:-1] + (1-theta)*(a*v[:-2]+b*v[1:-1]+c*v[2:])
        if theta:
            rhs[0] += theta*a[0]*left
            rhs[-1] += theta*c[-1]*right
            mat = np.array([np.r_[0.,-theta*c[:-1]],1-theta*b,np.r_[-theta*a[1:],0.]])
            rhs = solve_banded((1,1),mat,rhs)
        v = np.r_[left,rhs,right]
        if dividend and j == n//2:
            v = np.interp(np.maximum(grid-dividend,0),grid,v)
        if american:
            v = np.maximum(v,payoff)
    return float(np.interp(s,grid,v))


def lsm_put(train, test, k=100., t=1., r=.03):
    """Learn a Bermudan put stopping policy and evaluate on independent paths."""
    n = train.shape[1]-1
    if test.shape[1] != n+1:
        raise ValueError('Match exercise dates')
    df = np.exp(-r*t/n)
    def basis(x):
        z = x/k-1.
        return np.stack([np.ones_like(z), z, z*z],axis=1)
    pay = np.maximum(k-train[:,-1],0)
    policy = {}
    for j in range(n-1,0,-1):
        pay *= df
        x = train[:,j]
        itm = x<k
        if itm.sum()<10:
            continue
        features = basis(x[itm])
        beta = np.linalg.lstsq(features,pay[itm],rcond=None)[0]
        policy[j] = beta
        pay[itm] = np.where(k-x[itm] > features@beta, k-x[itm], pay[itm])
    if k-train[0,0] > df*pay.mean():
        return np.maximum(0., k-test[:,0])
    live = np.ones(len(test),dtype=bool)
    pv = np.maximum(k-test[:,-1],0)*df**n
    for j in sorted(policy):
        x = test[:,j]
        exercise = live & (x<k) & (k-x > basis(x)@policy[j])
        pv[exercise] = (k-x[exercise])*df**j
        live[exercise] = False
    return pv

