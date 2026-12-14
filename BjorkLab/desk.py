"""One-unit short call. Each experiment starts at zero net wealth."""
import numpy as np
import pandas as pd
from models import bs, delta
from scipy.stats import norm

def gamma(s,k,t,v,r):
    d=(np.log(s/k)+(r+.5*v*v)*t)/(v*np.sqrt(t))
    return norm.pdf(d)/(s*v*np.sqrt(t))

def cycle(series,mode='gamma',vol=.22,r=.03,bps=3,option_bps=30,cap=2):
    if mode not in ('gamma','delta','bare') or min(bps,option_bps,cap)<0 or vol<=0:
        raise ValueError('Invalid hedge settings')
    s=series.to_numpy(float)
    n=len(s)-1
    if n<2 or not np.isfinite(s).all() or min(s)<=0: raise ValueError('Invalid prices')
    k,h=s[0],1.025*s[0]
    t=np.arange(n,-1,-1)/252
    c=bs(s,k,t,vol,r)
    o=bs(s,h,t,vol,r)
    a,b=s[:-1],t[:-1]
    option=np.zeros(n)
    if mode=='gamma':
        option=np.minimum(cap,gamma(a,k,b,vol,r)/np.maximum(gamma(a,h,b,vol,r),1e-9))
    stock=delta(a,k,b,vol,r)-option*delta(a,h,b,vol,r)
    if mode=='bare': stock[:]=0
    cash=c[0]
    x=y=0.
    records=[]
    for j,spot in enumerate(s):
        if j: cash*=np.exp(r/252)
        u,v=(stock[j-1],option[j-1]) if 0<j<n else (0.,0.)
        fee=(abs(u-x)*spot*bps+(abs(v-y)*o[j]*option_bps if j<n else 0)
             +(c[0]*option_bps if j==0 else 0))/10000
        cash-=(u-x)*spot+(v-y)*o[j]+fee
        if j==n: cash-=c[j]
        x,y=u,v
        nav=cash+x*spot+y*o[j]-(c[j] if j<n else 0)
        records.append([spot,c[j],o[j],x,y,cash,fee,nav])
    return pd.DataFrame(records,index=series.index,columns='spot liability_mark hedge_mark shares calls cash fee pnl'.split())

def study(s,days=42,**kwargs):
    if days<2 or len(s)<=days: raise ValueError('Need a complete cycle')
    rows=[]
    for start in range(0,len(s)-days,days):
        window=s.iloc[start:start+days+1]
        for m in ('bare','delta','gamma'):
            z=cycle(window,m,**kwargs)
            rows.append([window.index[-1],m,1e4*z.pnl.iloc[-1]/window.iloc[0],z.fee.sum()])
    return pd.DataFrame(rows,columns=['expiry','mode','bp','fees'])
