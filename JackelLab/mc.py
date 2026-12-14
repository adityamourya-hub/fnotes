"""Local Monte Carlo risk controls. No network calls or live orders."""
import numpy as np
import pandas as pd
from scipy.stats import qmc, norm
from scipy.special import ndtr, ndtri
import paper


def normals(n,d,method='iid',seed=42):
    if method=='iid':
        return np.random.default_rng(seed).normal(size=(n,d))
    if method=='antithetic':
        if n%2:
            raise ValueError('Use even size')
        z=normals(n//2,d,seed=seed)
        return np.vstack([z,-z])
    if method=='sobol':
        if n & (n-1):
            raise ValueError('Use a power of two')
        u=qmc.Sobol(d,scramble=True,seed=seed).random_base2(int(np.log2(n)))
    elif method=='halton':
        u=qmc.Halton(d,scramble=True,seed=seed).random(n)
    elif method=='lhs':
        u=qmc.LatinHypercube(d,seed=seed).random(n)
    else:
        raise ValueError(method)
    return ndtri(np.clip(u,1e-15,1-1e-15))


def brownian(z,method='steps'):
    """Equally spaced Brownian observations on (0,1]."""
    n,d=z.shape
    if method=='steps':
        return z.cumsum(1)/np.sqrt(d)
    if method=='pca':
        t=np.arange(1,d+1)/d
        lam,v=np.linalg.eigh(np.minimum.outer(t,t))
        return z@(v[:,::-1]*np.sqrt(lam[::-1])).T
    if method!='bridge':
        raise ValueError(method)
    w=np.zeros((n,d+1))
    w[:,d]=z[:,0]
    todo=[(0,d)]
    j=1
    for a,b in todo:
        if b-a<2:
            continue
        m=(a+b)//2
        w[:,m]=((b-m)*w[:,a]+(m-a)*w[:,b])/(b-a)+np.sqrt((m-a)*(b-m)/(d*(b-a)))*z[:,j]
        todo.extend([(a,m),(m,b)])
        j+=1
    return w[:,1:]


def call(s=100,k=100,t=1,v=.2,r=.03):
    d=(np.log(np.asarray(s)/k)+(r+.5*v*v)*t)/(v*np.sqrt(t))
    return s*ndtr(d)-k*np.exp(-r*t)*ndtr(d-v*np.sqrt(t))


def risks(s,method='sobol',n=2048,seed=91,budget=.025,window=63,horizon=5):
    """Five-session loss tail under zero arithmetic drift or historical resampling."""
    if not (0<budget<1 and window>=2 and horizon>=1 and n>=100):
        raise ValueError('Invalid scenario controls')
    paper.validate(s.to_frame())
    hist=np.log(s).diff()
    daily=hist.rolling(window).std()
    signal=(s.rolling(15).mean()>s.rolling(60).mean()).astype(float)
    # Use a common shock grid across dates to limit simulation-induced churn.
    if method=='bootstrap':
        idx=np.random.default_rng(seed).integers(window,size=(n,horizon))
    else:
        shock=normals(n,horizon,method,seed).sum(1)
    values=np.full(len(s),np.nan)
    tail=int(np.ceil(.05*n))
    for j in range(window,len(s)):
        if method=='bootstrap':
            logmoves=hist.iloc[j-window+1:j+1].to_numpy()[idx].sum(1)
        else:
            sigma=daily.iloc[j]
            logmoves=sigma*shock-.5*sigma**2*horizon
        losses=-np.expm1(logmoves)
        values[j]=np.partition(losses,-tail)[-tail:].mean()
    es=pd.Series(values,index=s.index)
    cap=(budget/es.clip(lower=.001)).clip(upper=.8).fillna(0)
    return pd.DataFrame(dict(close=s,trend=signal,ES=es,limit=cap,target=signal*cap))


def replay(s,method='sobol',bps=5,**kwargs):
    decisions=risks(s,method,**kwargs).iloc[126:]
    if len(decisions)<2:
        raise ValueError('Insufficient observations')
    b=paper.run(decisions.close,decisions.target,bps=bps,halt=.20)
    return decisions.join(b)


def barrier(u,s=100.,k=100.,h=125.,vol=.2,r=.03):
    """Condition each observation below h and the final one above k."""
    n,d=u.shape
    if not 0<k<h or not 0<s<h:
        raise ValueError('Invalid contract')
    spot=np.full(n,s,dtype=float)
    weight=np.ones(n)
    a,b=(r-.5*vol**2)/d,vol/np.sqrt(d)
    for j in range(d):
        top=ndtr((np.log(h/spot)-a)/b)
        bottom=0 if j<d-1 else ndtr((np.log(k/spot)-a)/b)
        width=np.maximum(top-bottom,0)
        weight*=width
        spot*=np.exp(a+b*ndtri(np.clip(bottom+width*u[:,j],1e-15,1-1e-15)))
    return np.exp(-r)*weight*np.maximum(spot-k,0)

