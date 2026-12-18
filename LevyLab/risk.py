"""One-step conditional variance in squared percentage points."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.stats import t
from paper import run

def variance(x,p,h0):
    w,a,b,g=p
    x=np.asarray(x)
    return lfilter([1],[1,-b],w+(a+g*(x<0))*x*x,zi=[b*h0])[0]

def loss(p,x,df=None):
    h=np.r_[np.mean(x*x),variance(x,p,np.mean(x*x))[:-1]]
    if df is None:
        return .5*np.mean(np.log(2*np.pi*h)+x*x/h)
    scale=np.sqrt(h*(df-2)/df)
    return np.mean(np.log(scale)-t.logpdf(x/scale,df))

def fit(x,df=None,symmetric=False):
    x = np.asarray(x)
    leverage = 0 if symmetric else .08
    persistence = .06 + .85 + leverage / 2
    # Keep the original start. If it fails on a small factor, match the
    # starting unconditional variance to that factor's mean squared return.
    for omega in (.04, max(1e-7, (1 - persistence) * np.mean(x*x))):
        res = minimize(loss, [omega, .06, .85, leverage], args=(x, df),
            method='SLSQP', bounds=[(1e-7,None),(0,.999),(0,.999),(0,0 if symmetric else 1.99)],
            constraints=dict(type='ineq',fun=lambda p:.999-p[1]-p[2]-.5*p[3]),
            options={'ftol':1e-10,'maxiter':500})
        if res.success:
            return res.x
    raise RuntimeError(res.message)

def signals(s,warm=320):
    x=100*np.log(s).diff().dropna()
    tr=x.iloc[:warm-1].values
    p=fit(tr,7)
    h=pd.Series(variance(x,p,np.mean(tr**2)),index=x.index)
    sigma=np.sqrt(252*h)/100
    ew=np.sqrt(252*x.pow(2).ewm(alpha=.06,adjust=False).mean())/100
    on=(s.rolling(25).mean()>s.rolling(100).mean()).astype(float)
    out=pd.DataFrame({'hold':1.,'trend':on,'EWMA':on*(.12/ew).clip(upper=1),
                      'GJR':on*(.12/sigma).clip(upper=1)})
    return out.iloc[warm-1:],sigma.iloc[warm-2:],p

def replay(s,bps=5):
    weights,vol,p=signals(s)
    return {k:run(s.loc[w.index],w,bps=bps) for k,w in weights.items()}
