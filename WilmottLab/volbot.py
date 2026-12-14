"""One-unit long straddle experiments. All quotes are model-generated."""
import numpy as np
import pandas as pd
from models import bs, delta
from paper import prices, validate, DAYS


def inputs(file=None):
    """Optional IV is an annual decimal close mark for a one-month tenor."""
    s = prices(file).A
    if file is None:
        # Smoothed prior realized volatility as a synthetic market quote.
        rv = np.log(s).diff().rolling(84).std()*np.sqrt(DAYS)
        iv = (.12 + .45*rv).fillna(.22)
    else:
        raw = pd.read_csv(file)
        if 'IV' not in raw:
            raise ValueError('Supply IV as annual decimals alongside Date and Close')
        iv = pd.Series(raw.IV.to_numpy(dtype=float),index=s.index)
    frame = pd.DataFrame({'spot':s,'iv':iv})
    validate(frame)
    return frame


def cycles(data, tenor=21, threshold=.025, band=.10, option_bps=100.,
           stock_bps=5., rate=.03, borrow=.03, hedged=True):
    """Decide on t, open at t+1, settle at t+1+tenor. One share per leg.

    Strike is fixed on decision day. Same-day decisions use the observed IV,
    applied flat across all strikes and remaining maturities. Stock orders use
    the previous close's target. P&L includes financing for premium and stock.
    """
    validate(data)
    if (not isinstance(tenor,int) or tenor<1 or len(data)<86+tenor or
            not np.isfinite([threshold,band,option_bps,stock_bps,rate,borrow]).all()
            or min(band,option_bps,stock_bps,borrow)<0):
        raise ValueError('Check tenor, data length and costs')
    s = data.spot.to_numpy()
    iv = data.iv.to_numpy()
    forecast = np.log(data.spot).diff().rolling(21).std().to_numpy()*np.sqrt(DAYS)
    summaries, ledger = [], []
    for d in range(84,len(s)-tenor-1,tenor+1):
        start, end, k = d+1, d+1+tenor, s[d]
        signal = forecast[d]-iv[d]
        day = data.index[d]
        if signal <= threshold:
            summaries.append([day,data.index[end],k,forecast[d],iv[d],False,0,0,0,0,0,0,0])
            continue
        def mark(j):
            t = (end-j)/DAYS
            return float(sum(bs(s[j],k,t,iv[j],rate,side=side) for side in (1,-1)))
        def target(j):
            return float(1.-2*delta(s[j],k,(end-j)/DAYS,iv[j],rate)) if hedged else 0.
        premium = mark(start)
        option_cost = premium*option_bps/10000
        cash = -premium-option_cost
        units = stock_cost = carry = 0.
        queued = target(d)
        for j in range(start,end+1):
            if j>start:
                funding = cash*np.expm1(rate/DAYS)-max(-units,0)*s[j-1]*borrow/DAYS
                cash += funding
                carry += funding
            trade = (0. if j==end else queued)-units
            fee = abs(trade)*s[j]*stock_bps/10000
            cash -= trade*s[j]+fee
            stock_cost += fee
            units += trade
            mtm = mark(j)
            if j==end:
                cash += mtm
                mtm = 0.
            else:
                desired = target(j)
                queued = desired if abs(desired-units)>band else units
            ledger.append([day,data.index[j],s[j],iv[j],trade,units,fee,cash,mtm,
                           cash+units*s[j]+mtm])
        payoff = abs(s[end]-k)
        stock_pnl = cash-(payoff-premium)-carry+stock_cost+option_cost
        summaries.append([day,data.index[end],k,forecast[d],iv[d],True,premium,
                          payoff,stock_pnl,carry,option_cost,stock_cost,cash])
    summary = pd.DataFrame(summaries,columns=['decision','expiry','strike','forecast',
        'IV','entered','premium','payoff','stock_pnl','carry','option_cost',
        'stock_cost','pnl']).set_index('decision')
    trades = pd.DataFrame(ledger,columns=['decision','date','spot','iv','trade','units',
                                         'fee','cash','option_mark','net_value'])
    return summary, trades

