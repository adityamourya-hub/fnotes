"""Pandas features for offline research. Inputs are ordered oldest first."""
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import qmc, norm


def _close(df):
    if not isinstance(df, pd.DataFrame) or "Close" not in df:
        raise ValueError("Expected a DataFrame with Close")
    if not df.columns.is_unique or not df.index.is_unique or not df.index.is_monotonic_increasing:
        raise ValueError("Use unique columns and an increasing unique index")
    s = df["Close"].astype(float)
    if not np.isfinite(s).all() or (s <= 0).any():
        raise ValueError("Close must be finite and positive")
    return s


def _period(n):
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("Expected a positive integer")
    return int(n)


def _append(df, **columns):
    if set(columns).intersection(df.columns):
        raise ValueError("Output column already exists")
    return df.assign(**columns)


def moving_average(df, n=20):
    """Append the arithmetic mean of the last n closes."""
    return _append(df, **{f"MA_{n}": _close(df).rolling(_period(n)).mean()})


def exponential_moving_average(df, n=20):
    """Append an adjusted exponential average after n observations."""
    value = _close(df).ewm(span=_period(n), min_periods=n, adjust=True).mean()
    return _append(df, **{f"EMA_{n}": value})


def momentum(df, n=10):
    """Append the absolute price change over n intervals."""
    return _append(df, **{f"Momentum_{n}": _close(df).diff(_period(n))})


def rate_of_change(df, n=10):
    """Append the fractional change over n intervals."""
    value = _close(df).pct_change(_period(n), fill_method=None)
    return _append(df, **{f"ROC_{n}": value})


def bollinger_bands(df, n=20, width=2.0):
    """Append upper and lower bands using population standard deviation."""
    if not np.isfinite(width) or width <= 0:
        raise ValueError("Expected a positive width")
    window = _close(df).rolling(_period(n))
    gap = window.std(ddof=0) * width
    return _append(df, **{f"Upper_{n}": window.mean() + gap,
                          f"Lower_{n}": window.mean() - gap})


def relative_strength_index(df, n=14):
    """RSI with arithmetic seed, Wilder smoothing, and 50 for a flat window."""
    changes = _close(df).diff()
    n = _period(n)

    def smooth(x):
        y = x.copy()
        if len(y) > n:
            y.iloc[n] = x.iloc[1:n+1].mean()
        y.iloc[:n] = np.nan
        return y.ewm(alpha=1/n, adjust=False).mean()

    up = smooth(changes.clip(lower=0))
    down = smooth((-changes).clip(lower=0))
    total = up + down
    return _append(df, **{f"RSI_{n}": (100*up/total).mask(total == 0, 50)})


def on_balance_volume(df):
    """Append cumulative signed Volume. Start at zero and ignore flat closes."""
    s = _close(df)
    if "Volume" not in df:
        raise ValueError("Expected a Volume column")
    volume = df["Volume"].astype(float)
    if not np.isfinite(volume).all() or (volume < 0).any():
        raise ValueError("Volume must be finite and nonnegative")
    signed = np.sign(s.diff()).fillna(0) * volume
    return _append(df, OBV=signed.cumsum())


def realized_volatility(df, n=21):
    """Annualized sample standard deviation of daily log changes."""
    if _period(n) < 2:
        raise ValueError("Need at least two returns")
    vol = np.log(_close(df)).diff().rolling(n).std() * np.sqrt(252)
    return _append(df, **{f"RV_{n}": vol})


def gjr_volatility(df, omega=0.000002, alpha=0.05, beta=0.88, leverage=0.08):
    """Annualized next-day GJR forecast with fixed parameters in decimal units."""
    s = _close(df)
    persistence = alpha + beta + leverage/2
    if (not np.isfinite([omega, alpha, beta, leverage]).all() or omega <= 0
            or min(alpha, beta, leverage) < 0 or persistence >= 1):
        raise ValueError("Require positive intercept and stable nonnegative coefficients")
    h = omega / (1 - persistence)
    forecast = np.full(len(s), np.nan)
    for i, x in enumerate(np.diff(np.log(s.to_numpy())), 1):
        h = omega + (alpha + leverage*(x < 0))*x*x + beta*h
        forecast[i] = np.sqrt(252*h)
    return _append(df, GJR_vol=forecast)


def expected_shortfall(df, n=63, horizon=5, power=10, seed=42):
    """Mean loss among the worst 5% of scrambled Sobol lognormal scenarios."""
    if _period(n) < 2 or not 6 <= _period(power) <= 16:
        raise ValueError("Require n >= 2 and power between 6 and 16")
    sigma = np.log(_close(df)).diff().rolling(n).std() * np.sqrt(_period(horizon))
    u = qmc.Sobol(1, scramble=True, seed=seed).random_base2(power).ravel()
    count = int(np.ceil(len(u)*0.05))
    tail = norm.ppf(np.sort(u)[:count].clip(1e-15, 1-1e-15))
    es = sigma.map(lambda v: -np.expm1(v*tail - 0.5*v*v).mean(), na_action="ignore")
    return _append(df, **{f"ES95_{horizon}": es})


def _discount(strike, days, rate):
    if not np.isfinite([strike, rate]).all() or strike <= 0:
        raise ValueError("Use a positive strike and finite rate")
    return strike*np.exp(-rate*_period(days)/252)


def call_greeks(df, strike, days, vol=0.2, rate=0.03):
    """European constant-tenor call, no dividends, annual decimal inputs."""
    s = _close(df)
    k = _discount(strike, days, rate)
    if not np.isfinite(vol) or vol <= 0:
        raise ValueError("Expected positive volatility")
    a = vol*np.sqrt(days/252)
    d = np.log(s/k)/a + a/2
    return _append(df, Call=s*ndtr(d)-k*ndtr(d-a), Delta=ndtr(d),
                   Gamma=norm.pdf(d)/(s*a))


def parity_gap(df, strike, days, rate=0.03):
    """Signed call minus put residual using matched constant-tenor mid prices."""
    s = _close(df)
    quotes = df[["Call", "Put"]].astype(float)
    if not np.isfinite(quotes.values).all() or (quotes.values < 0).any():
        raise ValueError("Expected nonnegative finite option marks")
    return _append(df, ParityGap=quotes.Call-quotes.Put-s+_discount(strike, days, rate))


def trend_target(df, fast=25, slow=100, budget=0.12):
    """Long-only decision weight before fees. Requires a GJR_vol column."""
    s = _close(df)
    if _period(fast) >= _period(slow) or not 0 < budget <= 1:
        raise ValueError("Require fast < slow and a budget in (0, 1]")
    average = s.rolling(slow).mean()
    vol = df["GJR_vol"].astype(float)
    if ((vol <= 0) | np.isinf(vol)).any():
        raise ValueError("Expected positive forecasts")
    weight = (budget/vol).clip(upper=1) * (s.rolling(fast).mean() > average)
    return _append(df, Target=weight.where(average.notna()))
