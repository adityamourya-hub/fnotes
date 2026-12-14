"""Single underlying, European options, no dividends. Paper trading only."""
import numpy as np
import pandas as pd
from models import bs, delta

FIELDS=['day','expiry','strike','rate','bid','ask','cb','ca','pb','pa','age_ms','borrow_ok']
DAYS=252

def sample(seed=307):
    g=np.random.default_rng(seed)
    s=100.
    rows=[]
    for m in range(24):
        k=float(round(s))
        for j in range(21):
            day=21*m+j
            t=(20-j)/DAYS
            if j or m:
                s*=np.exp(.02/DAYS+.22*g.normal()/np.sqrt(DAYS))
            c,p=[float(bs(s,k,t,.21,.03,side=side)) for side in (1,-1)]
            # Artificial dislocations, including a transient and an unavailable borrow.
            if m%4==0 and j in (3,4): c+=.35
            if m%4==1 and j in (10,11): p+=.45
            if m%4==2 and j==7: c+=.45
            stale=500 if m%4==3 and j==8 else 5
            rows.append([day,21*m+20,k,.03,s-.015,s+.015,max(c-.025,0),c+.025,
                         max(p-.025,0),p+.025,stale,int(m%8!=1)])
    return pd.DataFrame(rows,columns=FIELDS)


def read(file=None):
    x=sample() if file is None else pd.read_csv(file)
    if not set(FIELDS)<=set(x):
        raise ValueError('Required fields '+', '.join(FIELDS))
    x=x[FIELDS].apply(pd.to_numeric,errors='raise').reset_index(drop=True)
    if x.empty or not np.isfinite(x.to_numpy()).all():
        raise ValueError('Missing or nonfinite quote')
    if (x[['bid','strike']]<=0).any().any() or (x[['cb','pb','age_ms','day']]<0).any().any():
        raise ValueError('Bad quote')
    if ((x.bid>x.ask)|(x.cb>x.ca)|(x.pb>x.pa)).any() or not x.borrow_ok.isin([0,1]).all():
        raise ValueError('Crossed book or invalid borrow flag')
    if (x[['day','expiry']]%1!=0).any().any() or not x.day.is_monotonic_increasing or not x.day.is_unique:
        raise ValueError('Need a single ordered series of integer sessions')
    for expiry,g in x.groupby('expiry',sort=False):
        if (len(g)<3 or g.day.iloc[-1]!=expiry or (g.day.diff().dropna()!=1).any()
                or g.strike.nunique()!=1 or g.rate.nunique()!=1):
            raise ValueError('Need complete consecutive blocks with fixed terms and expiry row')
    return x


def signals(x,fee=.03,borrow=.015,buffer=.04,max_age=100):
    if not np.isfinite([fee,borrow,buffer,max_age]).all() or min(fee,borrow,buffer,max_age)<0:
        raise ValueError('Invalid cost or threshold')
    t=(x.expiry-x.day)/DAYS
    bond=x.strike*np.exp(-x.rate*t)
    # Conversion buys stock and put and sells a call. Reverse requires borrow.
    conv=x.cb-x.pa-x.ask+bond-fee
    rev=x.bid+x.pb-x.ca-bond-fee-x.ask*borrow*t
    ok=(x.age_ms<=max_age)&(t>0)
    action=np.select([ok&(conv>buffer),ok&(rev>buffer)&(x.borrow_ok==1)],[1,-1],default=0)
    return pd.DataFrame(dict(conversion=conv,reversal=rev,signal=action),index=x.index)


def replay(x,**settings):
    """Queue a side, require next-session confirmation and book at most one unit per expiry."""
    log=x.join(signals(x,**settings))
    log['queued']=log.groupby('expiry').signal.shift().fillna(0).astype(int)
    agreed=(log.signal!=0)&(log.queued==log.signal)
    log['filled']=agreed & (agreed.groupby(log.expiry).cumsum()==1)
    tickets=[]
    for exp,g in log.groupby('expiry',sort=False):
        if not g.filled.any():
            continue
        row=g[g.filled].iloc[0]
        side=int(row.signal)
        end=(g.iloc[-1].bid+g.iloc[-1].ask)/2
        k=row.strike
        residual=side*(end+max(k-end,0)-max(end-k,0)-k)
        pv=row.conversion if side==1 else row.reversal
        value=pv*np.exp(row.rate*(exp-row.day)/DAYS)+residual
        tickets.append([row.day-1,row.day,exp,side,-side,side,pv,residual,value])
    return log,pd.DataFrame(tickets,columns=['decision','fill','expiry','stock','call','put','net_pv','residual','terminal_profit'])


def hedge_call(g,vol=.21,band=.05,stock_bps=2,max_age=100):
    """One short call. Submit at first observation, execute at second, flatten at expiry."""
    if not (np.isfinite([vol,band,stock_bps]).all() and vol>0 and band>=0 and stock_bps>=0):
        raise ValueError('Invalid hedge settings')
    if g.expiry.nunique()!=1 or (g.age_ms.iloc[:2]>max_age).any():
        raise ValueError('One contract with fresh initial quotes required')
    start=g.iloc[0]
    r,k=start.rate,start.strike
    def ratio(row):
        return float(delta((row.bid+row.ask)/2,k,(row.expiry-row.day)/DAYS,vol,r))
    queued=ratio(start)
    units=cash=0.
    records=[]
    for i,row in enumerate(g.iloc[1:].itertuples()):
        mid=(row.bid+row.ask)/2
        final=row.day==row.expiry
        if final and row.age_ms>max_age:
            raise ValueError('Missing settlement')
        interest=cash*np.expm1(r/DAYS)
        option_flow=row.cb if i==0 else (-max(mid-k,0) if final else 0.)
        order=-units if final else (queued-units if row.age_ms<=max_age else 0.)
        price=row.ask if order>0 else row.bid
        fee=abs(order)*price*stock_bps/10000
        cash+=interest+option_flow-order*price-fee
        units+=order
        if not final and row.age_ms<=max_age:
            d=ratio(row)
            queued=d if abs(d-units)>band else units
        else:
            queued=units
        records.append([row.day,mid,option_flow,interest,order,price,fee,units,cash])
    return pd.DataFrame(records,columns=['day','spot','option_flow','interest','order','price','fee','units','cash'])

