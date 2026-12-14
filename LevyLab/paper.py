"""Offline daily-close simulations. Never submits an order."""
from pathlib import Path
import numpy as np
import pandas as pd

DAYS = 252


def sample(n=1260, seed=203):
    """Synthetic total-return indices. The second series is paired by construction."""
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    noise = rng.standard_t(6, size=(n, 3)) / np.sqrt(1.5)
    vol = np.where((t // 145) % 3 == 1, .31, .14)
    drift = np.where((t // 200) % 2 == 0, .12, -.05)
    r = drift / DAYS + vol * noise[:, 0] / np.sqrt(DAYS)
    r[(t % 537) == 401] -= .105
    a = np.cumsum(r)
    spread = np.zeros(n)
    for j in range(1, n):
        spread[j] = .94 * spread[j - 1] + .009 * noise[j, 1]
    c = np.cumsum(.02 / DAYS + .004 * noise[:, 2] - .08 * r)
    return pd.DataFrame({'A': 100*np.exp(a), 'B': 70*np.exp(a+spread),
                         'C': 90*np.exp(c)}, index=pd.bdate_range(
                             '2020-01-02', periods=n, name='Date'))


def prices(path=None, minimum=320):
    """Read Date,Close[,Peer,Defensive] with a common daily calendar."""
    if path is None:
        frame = sample()
    else:
        raw = pd.read_csv(Path(path))
        if not {'Date', 'Close'} <= set(raw.columns):
            raise ValueError('Required columns are Date and Close')
        raw.index = pd.to_datetime(raw.pop('Date'), format='%Y-%m-%d', errors='raise')
        names = {'Close': 'A', 'Peer': 'B', 'Defensive': 'C'}
        frame = raw[[key for key in names if key in raw]].rename(columns=names)
    if len(frame) < minimum:
        raise ValueError(f'Need at least {minimum} observations')
    validate(frame)
    return frame.astype(float)


def validate(frame):
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.index.hasnans:
        raise ValueError('Expected valid session dates')
    if (frame.empty or not frame.index.is_unique or not frame.index.is_monotonic_increasing
            or not frame.columns.is_unique):
        raise ValueError('Use unique columns and strictly increasing, unique dates')
    arr = frame.to_numpy(dtype=float)
    if not np.isfinite(arr).all() or (arr <= 0).any():
        raise ValueError('Prices must all be positive and finite')


def latch(enter, leave):
    """A signal remains active until the exit condition is observed."""
    return pd.Series(np.select([leave, enter], [0., 1.], default=np.nan),
                     index=enter.index).ffill().fillna(0.)


def indicators(s):
    """Close-only variants of Chapter 20 plus a sign persistence experiment."""
    x = s.diff()
    window = s.rolling(20)
    mid, width = window.mean(), 2*window.std(ddof=0)
    up = (x > 0).astype(float).where(x.notna()).rolling(14).mean()
    lo, hi = s.rolling(14).min(), s.rolling(14).max()
    osc = ((s-lo)/(hi-lo).replace(0, np.nan)).rolling(3).mean()
    sign = np.sign(x)
    persistence = sign.rolling(63).corr(sign.shift()).clip(-1, 1)
    # A trailing least-squares trend is an objective proxy for a drawn line.
    slope = np.log(s).rolling(40).apply(
        lambda y: (y @ (np.arange(40)-19.5)) / 5330, raw=True)
    signals = pd.DataFrame({
        'moving_average': (s.rolling(10).mean() > s.rolling(250).mean()).astype(float),
        'ema': (s.ewm(span=12).mean() > s.ewm(span=48, min_periods=48).mean()).astype(float),
        'breakout': latch(s > window.max().shift(), s < window.min().shift()),
        'trend': (slope > 0).astype(float),
        'up_fraction': latch(up < .30, up > .70),
        'oscillator': latch(osc < .30, osc > .70),
        'bands': latch(s < mid-width, s >= mid),
        'sign_memory': (sign * persistence > .10).astype(float)
    }, index=s.index)
    signals['vote'] = (signals[['moving_average','breakout','bands']].sum(axis=1) >= 2).astype(float)
    return signals


def risk_scale(s, target_vol=.12, loss_budget=.018, crash=.30, crash_budget=.15):
    """Smaller of volatility, historical tail and one-gap limits. No leverage."""
    if min(target_vol, loss_budget, crash, crash_budget) <= 0:
        raise ValueError('Positive budgets and stress size required')
    r = s.pct_change(fill_method=None)
    vol = r.rolling(42).std()*np.sqrt(DAYS)
    q = -r.rolling(126).quantile(.05)
    caps = pd.DataFrame({'volatility': target_vol/vol.clip(lower=.01),
                         'historical': loss_budget/q.clip(lower=.001),
                         'gap': crash_budget/crash}, index=s.index)
    return caps.min(axis=1, skipna=False).clip(0, 1).fillna(0.)


def run(px, targets, bps=5., capital=100000., halt=.20, borrow=.03, allow_short=False,
        every=1):
    """Rebalance at the close following each decision. Last row is marked, not liquidated.

    Targets are fractions of equity just before fees, uniformly reduced if needed
    so post-fee gross cannot exceed equity. Default is long-only. A drawdown halt
    posts a zero target for the next close and remains latched for the entire run.
    """
    if isinstance(px, pd.Series):
        px = px.to_frame('asset')
    if isinstance(targets, pd.Series):
        targets = targets.to_frame(px.columns[0])
    validate(px)
    if not targets.index.equals(px.index) or not targets.columns.equals(px.columns):
        raise ValueError('Align decision rows and columns exactly to prices')
    w, p = targets.to_numpy(dtype=float), px.to_numpy(dtype=float)
    if (not np.isfinite(w).all() or (np.abs(w).sum(axis=1) > 1+1e-10).any()
            or (not allow_short and (w < 0).any())):
        raise ValueError('Invalid exposure, gross cap 1.0. Shorts require explicit opt-in')
    if not (0 <= bps < 1000 and 0 <= borrow < 1 and 0 < capital < np.inf
            and 0 < halt <= 1 and isinstance(every, int) and every > 0):
        raise ValueError('Invalid execution settings')
    fee = bps/10000
    cash = peak = capital
    qty = pending = np.zeros(len(px.columns))
    stopped = False
    records = []
    for i, price in enumerate(p):
        carry = 0 if not i else np.maximum(-qty*p[i-1], 0).sum()*borrow/DAYS
        cash -= carry
        value = qty*price
        before = cash + value.sum()
        if before <= 0:
            raise ArithmeticError('Insolvent book, simulation stopped')
        execute = i > 0 and (stopped or (i-1) % every == 0)
        desired = value
        if execute:
            desired = pending*before
            # Shrink only if trading fees would break the gross constraint.
            proposed_fee = fee*np.abs(desired-value).sum()
            gross = np.abs(desired).sum()
            if gross + proposed_fee > before:
                shrink = (gross+proposed_fee-before)/(1-fee)
                desired *= max(0., 1-shrink/gross) if gross else 0.
        trade = desired - value
        amount = np.abs(trade).sum()
        cost = amount*fee
        cash -= trade.sum()+cost
        qty = desired/price
        nav = cash+desired.sum()
        if nav <= 0:
            raise ArithmeticError('Execution costs exhausted equity')
        peak = max(peak, nav)
        dd = nav/peak-1
        stopped = stopped or dd <= -halt
        pending = np.zeros_like(qty) if stopped else w[i]
        due = stopped or i % every == 0
        records.append([nav, cash, dd, amount/before, cost, carry,
                        np.abs(desired).sum()/nav, stopped, due,
                        *qty, *trade, *pending])
    fields = ['nav','cash','drawdown','turnover','fee','borrow','gross','halted','due']
    for prefix in ['units_', 'trade_', 'next_']:
        fields.extend(prefix+str(col) for col in px.columns)
    ledger = pd.DataFrame(records, columns=fields, index=px.index)
    ledger['net'] = ledger.nav.pct_change(fill_method=None).fillna(0.)
    return ledger


def report(book):
    r = book.net.iloc[1:]
    if r.empty:
        raise ValueError('Need multiple sessions')
    capital = book.nav.iloc[0]
    return pd.Series({
        'net %': 100*(book.nav.iloc[-1]/capital-1),
        'CAGR %': 100*((book.nav.iloc[-1]/capital)**(DAYS/len(r))-1),
        'vol %': 100*r.std()*np.sqrt(DAYS),
        'Sharpe (rf=0)': np.sqrt(DAYS)*r.mean()/r.std() if r.std()>0 else np.nan,
        'min DD %': 100*book.drawdown.min(), 'turnover x': book.turnover.sum(),
        'costs': (book.fee+book.borrow).sum(),
        'trade days': int((book.turnover>1e-10).sum()), 'halt': int(book.halted.any())})


def portfolio_targets(px, window=126):
    """Three-asset long minimum-variance weights and two-leg spread signals."""
    from scipy.optimize import minimize
    if list(px.columns) != ['A', 'B', 'C']:
        raise ValueError('Need A, B and C')
    ret = px.pct_change(fill_method=None)
    w = pd.DataFrame(0., index=px.index, columns=px.columns)
    for i in range(window, len(px), 21):
        cov = ret.iloc[i-window+1:i+1].cov().to_numpy()*DAYS
        cov = .8*cov + .2*np.diag(np.diag(cov))
        res = minimize(lambda x: x@cov@x, np.ones(3)/3,
                       bounds=[(0, .70)]*3, method='SLSQP', tol=1e-10,
                       constraints={'type':'eq', 'fun':lambda x:x.sum()-1})
        if not res.success:
            raise ValueError(res.message)
        w.iloc[i:i+21] = res.x
    spread = np.log(px.B/px.A)
    hist = spread.shift().rolling(window)
    z = (spread-hist.mean())/hist.std().replace(0,np.nan)
    pos = latch(z>1.5, z<=0) - latch(z< -1.5, z>=0)
    pair = pd.DataFrame({'A':pos*.45,'B':-pos*.45,'C':0.},index=px.index)
    return w, pair, z

