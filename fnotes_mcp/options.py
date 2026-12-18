"""Option values and Greeks from WilmottLab/models.py. Annual decimal inputs."""
import numpy as np

from .engines import models

TREE_STEPS = 500


def _value(style, side, s, k, t, vol, r, q):
    if style == "european":
        return float(models.bs(s, k, t, vol, r, q, side))
    return models.tree(s, k, t, vol, r, q, n=TREE_STEPS, side=side, american=True)


def price(spot, strike, years, vol, rate=0.03, dividend_yield=0.0, kind="call", style="european"):
    side = 1 if kind == "call" else -1
    args = (spot, strike, years, vol, rate, dividend_yield)
    if years <= 0 or vol <= 0:
        raise ValueError("Use a positive time to expiry and volatility.")
    value = _value(style, side, *args)
    f = lambda **bump: _value(style, side, *[bump.get(n, v) for n, v in zip(
        ("s", "k", "t", "vol", "r", "q"), args)])
    h = spot * 1e-3 if style == "european" else spot * 1e-2
    up, down = f(s=spot + h), f(s=spot - h)
    greeks = {
        "delta": (up - down) / (2 * h),
        "gamma": (up - 2 * value + down) / h**2,
        "vega_per_vol_point": (f(vol=vol + 1e-3) - f(vol=max(vol - 1e-3, 1e-6))) / 2e-3 / 100,
        "theta_per_calendar_day": (f(t=max(years - 1 / 365, 1e-6)) - value),
        "rho_per_rate_point": (f(r=rate + 1e-4) - f(r=rate - 1e-4)) / 2e-4 / 100,
    }
    out = {"price": round(value, 6), "greeks": {k: round(float(v), 6) for k, v in greeks.items()},
           "inputs": {"spot": spot, "strike": strike, "years": years, "vol": vol, "rate": rate,
                      "dividend_yield": dividend_yield, "kind": kind, "style": style}}
    european = float(models.bs(spot, strike, years, vol, rate, dividend_yield, side))
    if style == "european":
        out["method"] = "Black-Scholes closed form; Greeks by central differences"
        out["analytic_delta"] = round(float(models.delta(spot, strike, years, vol, rate,
                                                         dividend_yield, side)), 6)
        tree_check = models.tree(spot, strike, years, vol, rate, dividend_yield,
                                 n=TREE_STEPS, side=side, american=False)
        out["cross_check"] = {"binomial_tree": round(tree_check, 6),
                              "difference": round(tree_check - value, 6)}
        out["put_call_parity_residual"] = round(float(
            models.bs(spot, strike, years, vol, rate, dividend_yield, 1)
            - models.bs(spot, strike, years, vol, rate, dividend_yield, -1)
            - (spot * np.exp(-dividend_yield * years) - strike * np.exp(-rate * years))), 10)
    else:
        out["method"] = f"Cox-Ross-Rubinstein tree, {TREE_STEPS} steps; Greeks by central differences"
        out["european_value"] = round(european, 6)
        out["early_exercise_premium"] = round(value - european, 6)
        if side == -1 and dividend_yield == 0:
            grid = models.fd(m=300, n=600, american=True, side=-1, vol=vol, r=rate,
                             k=strike, t=years, s=spot)
            out["cross_check"] = {"finite_difference": round(grid, 6),
                                  "difference": round(grid - value, 6)}
    return out


def implied_vol(premium, spot, strike, years, rate=0.03, dividend_yield=0.0, kind="call"):
    side = 1 if kind == "call" else -1
    try:
        vol = models.implied(premium, spot, strike, years, rate, dividend_yield, side)
    except ValueError:
        lo = float(models.bs(spot, strike, years, 1e-9, rate, dividend_yield, side))
        hi = float(models.bs(spot, strike, years, 8.0, rate, dividend_yield, side))
        raise ValueError(f"No volatility in (0, 800%) gives {premium}. A European {kind} with these "
                         f"inputs is worth between {lo:.4f} and {hi:.4f}.") from None
    back = float(models.bs(spot, strike, years, vol, rate, dividend_yield, side))
    return {"implied_vol": round(vol, 8), "repriced": round(back, 8),
            "vega_per_vol_point": round(price(spot, strike, years, vol, rate, dividend_yield,
                                              kind)["greeks"]["vega_per_vol_point"], 6),
            "note": "European Black-Scholes inversion. Near expiry or far from the strike a "
                    "one-tick change in premium can move this a lot; compare with vega."}
