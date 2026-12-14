"""Offline long/cash experiments. No network, orders, or remote weights."""
from dataclasses import dataclass
from pathlib import Path

import gymnasium as gym
import numpy as np
import pandas as pd
import torch
from torch import nn

import technical_indicators as ti

OHLCV = ["Open", "High", "Low", "Close", "Volume"]
PRICE = ("return", "gap")
CUSTOM = PRICE + ("low_gap", "volume", "sma_gap", "rsi", "obv_flow")


def bars(path=None):
    """Read one daily OHLCV file or augment the bundled synthetic closes."""
    if path is None:
        source = Path(__file__).parent / "LevyLab" / "sample.csv"
        frame = pd.read_csv(source, parse_dates=["Date"], index_col="Date")
        rng = np.random.default_rng(902)
        close = frame.Close
        previous = close.shift().fillna(close.iloc[0])
        frame["Open"] = previous * np.exp(rng.normal(0, .004, len(close)))
        spread = rng.exponential(.003, len(close))
        frame["High"] = np.maximum(frame.Open, close) * np.exp(spread)
        frame["Low"] = np.minimum(frame.Open, close) * np.exp(-spread)
        frame["Volume"] = rng.lognormal(13, .45, len(close)).round()
    else:
        frame = pd.read_csv(path, thousands=",")
        if not {"Date", *OHLCV}.issubset(frame.columns):
            raise ValueError("Expected Date, Open, High, Low, Close, Volume")
        frame.index = pd.to_datetime(frame.pop("Date"), errors="raise").dt.normalize()
        frame = frame.sort_index()
    data = frame[OHLCV].astype(float)
    if data.index.hasnans or not data.index.is_unique:
        raise ValueError("One dated bar per session required")
    if not np.isfinite(data.to_numpy()).all() or (data[OHLCV[:4]] <= 0).any().any():
        raise ValueError("Expected finite data and strictly positive prices")
    if ((data.Volume < 0).any() or (data.Low > data[["Open", "Close"]].min(axis=1)).any()
            or (data.High < data[["Open", "Close"]].max(axis=1)).any()):
        raise ValueError("Check volume and high/low bounds")
    return data


def features(data):
    """Use only the current closed bar and its past. No fitted global scaler."""
    x = (data.pipe(ti.moving_average, 12)
             .pipe(ti.relative_strength_index, 14)
             .pipe(ti.on_balance_volume))
    trailing = x.Volume.rolling(12)
    x["return"] = 100 * np.log(x.Close).diff()
    x["gap"] = 100 * np.log(x.Open / x.Close.shift())
    x["low_gap"] = 100 * np.log(x.Low / x.Close)
    x["volume"] = np.log1p(x.Volume) - np.log1p(trailing.mean())
    x["sma_gap"] = 100 * np.log(x.Close / x.MA_12)
    x["rsi"] = (x.RSI_14 - 50) / 50
    x["obv_flow"] = x.OBV.diff(12) / trailing.sum().clip(lower=1)
    return x.iloc[14:].copy()


@dataclass(frozen=True)
class Tape:
    frame: pd.DataFrame
    windows: np.ndarray

    @classmethod
    def build(cls, data, columns=CUSTOM, window=8):
        if not isinstance(window, int) or window < 1 or len(data) <= window:
            raise ValueError("Need a positive window and at least one subsequent bar")
        values = data[list(columns)].to_numpy(dtype=np.float32)
        if not np.isfinite(values).all():
            raise ValueError("Missing features. Check indicator warm-up")
        blocks = np.lib.stride_tricks.sliding_window_view(values.clip(-6, 6), window, axis=0)
        return cls(data.iloc[window-1:].copy(), blocks.swapaxes(1, 2).copy())

    def splits(self):
        """Bounds are the initial decision and final settlement indices."""
        n = len(self.frame) - 1
        a, b = 3*n//5, 4*n//5
        return {"train": (0, a), "validation": (a, b), "test": (b, n)}


def _rate(bps):
    if not 0 <= bps < 10000:
        raise ValueError("Invalid one-way fee")
    return bps / 10000


def settle(previous, opening, closing, held, action, fee, final):
    """Return wealth multiple and fees relative to previous wealth, scalar or batch."""
    at_open = 1 + held * (opening / previous - 1)
    # A buyer must pay both principal and commission from the opening cash.
    open_fee = at_open * abs(action - held) * fee / (1 + fee * action)
    at_close = (at_open - open_fee) * (1 + action * (closing / opening - 1))
    exit_fee = final * action * at_close * fee
    return at_close - exit_fee, open_fee + exit_fee


class TradingEnv(gym.Env):
    """Observe through close i. Rebalance at open i+1. Mark at close i+1."""

    def __init__(self, tape, bounds, bps=5):
        super().__init__()
        self.tape = tape
        self.start, self.stop = bounds
        if not 0 <= self.start < self.stop < len(tape.frame):
            raise ValueError("Invalid episode interval")
        self.fee = _rate(bps)
        self.action_space = gym.spaces.Discrete(2)
        self.observation_space = gym.spaces.Dict({
            "history": gym.spaces.Box(-6., 6., tape.windows.shape[1:], dtype=np.float32),
            "held": gym.spaces.Discrete(2),
        })
        self.opens = tape.frame.Open.to_numpy()
        self.closes = tape.frame.Close.to_numpy()

    def _state(self):
        return {"history": self.tape.windows[self.i].copy(), "held": self.held}

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.i, self.held, self.nav = self.start, 0, 1.
        return self._state(), {}

    def step(self, action):
        if self.i >= self.stop:
            raise RuntimeError("Episode finished. Call reset()")
        if not self.action_space.contains(action):
            raise ValueError("Action must be 0 (cash) or 1 (long)")
        action = int(action)
        i = self.i
        self.i += 1
        done = self.i == self.stop
        growth, fees = settle(self.closes[i], self.opens[i+1], self.closes[i+1],
                              self.held, action, self.fee, done)
        info = dict(date=self.tape.frame.index[i+1], decision=self.tape.frame.index[i],
                    open=self.opens[i+1], close=self.closes[i+1], target=action,
                    trade=action-self.held, liquidation=int(done and action),
                    fees=self.nav*fees, equity=self.nav*growth)
        self.held = 0 if done else action
        self.nav = info["equity"]
        return self._state(), float(np.log(growth)), done, False, info


class ActorCritic(nn.Module):
    """One LSTM per rolling window. Separate policy and value outputs for cash/long."""

    def __init__(self, inputs):
        super().__init__()
        self.encoder = nn.LSTM(inputs, 16, batch_first=True)
        self.actor = nn.Linear(16, 2)
        self.critic = nn.Linear(16, 2)

    def forward(self, windows):
        _, (hidden, _) = self.encoder(windows)
        return self.actor(hidden[0]), self.critic(hidden[0])


def _rollout(tape, idx, probability, rng, fee):
    """Parallel on-policy episodes, using the same cash flows as TradingEnv."""
    opening, close = tape.frame.Open.to_numpy(), tape.frame.Close.to_numpy()
    slots = np.arange(len(idx))
    held = np.zeros_like(idx)
    actions = np.zeros_like(idx)
    rewards = np.zeros(idx.shape, dtype=np.float32)
    coins = rng.random(idx.shape)
    for t, day in enumerate(idx.T):
        actions[:, t] = coins[:, t] < probability[slots, t, held[:, t]]
        final = t == idx.shape[1]-1
        growth, _ = settle(close[day], opening[day+1], close[day+1], held[:, t],
                           actions[:, t], fee, final)
        rewards[:, t] = 100 * np.log(growth)
        if not final:
            held[:, t+1] = actions[:, t]
    return held, actions, rewards


def advantages(rewards, values, gamma=.99, decay=.95):
    """GAE with zero bootstrap after each episode's mandatory exit."""
    out = torch.empty_like(rewards)
    running = next_value = 0.
    for t in reversed(range(rewards.shape[1])):
        residual = rewards[:, t] + gamma * next_value - values[:, t]
        running = residual + gamma * decay * running
        out[:, t] = running
        next_value = values[:, t]
    return out


def fit(tape, seed=7, bps=5, updates=100, batch=6, length=48):
    """Synchronous advantage actor–critic, CPU. Only sample training transitions."""
    fee = _rate(bps)
    _, end = tape.splits()["train"]
    if min(updates, batch, length) < 1 or length > end:
        raise ValueError("Need positive settings and a full training episode")
    rng = np.random.default_rng(seed)
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        model = ActorCritic(tape.windows.shape[-1])
    optimizer = torch.optim.Adam(model.parameters(), lr=.003)
    history = []
    for step in range(updates):
        starts = rng.integers(0, end-length+1, (batch, 1))
        idx = starts + np.arange(length)
        windows = torch.from_numpy(tape.windows[idx]).flatten(0, 1)
        logits, values = model(windows)
        prob = logits.detach().sigmoid().numpy().reshape(batch, length, 2)
        held, actions, rewards = _rollout(tape, idx, prob, rng, fee)
        row = torch.arange(idx.size)
        state = torch.from_numpy(held.ravel()).long()
        policy = torch.distributions.Bernoulli(logits=logits[row, state].reshape(idx.shape))
        value = values[row, state].reshape(idx.shape)
        adv = advantages(torch.from_numpy(rewards), value.detach())
        target = value.detach() + adv
        actor = -(policy.log_prob(torch.from_numpy(actions).float()) * adv).mean()
        critic = (target - value).square().mean()
        entropy = policy.entropy().mean()
        loss = actor + .5*critic - .01*entropy
        optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        optimizer.step()
        history.append((step+1, actor.item(), critic.item(), entropy.item(),
                        rewards.sum(axis=1).mean()))
    log = pd.DataFrame(history, columns=["update", "actor", "critic", "entropy", "log_pct"])
    return model.eval(), log.set_index("update")


@torch.no_grad()
def probabilities(models, tape):
    """Average each model's long probability conditional on previous inventory."""
    x = torch.from_numpy(tape.windows)
    return torch.stack([m(x)[0].sigmoid() for m in models]).mean(0).numpy()


def replay(tape, bounds, strategy, bps=5, seed=37):
    """Run a named control or a (date, held) array of long probabilities."""
    env = TradingEnv(tape, bounds, bps)
    state, _ = env.reset(seed=seed)
    rng = np.random.default_rng(seed)
    if isinstance(strategy, str):
        if strategy not in ("cash", "hold", "random", "sma"):
            raise ValueError("Unknown control")
    elif (strategy.shape != (len(tape.frame), 2) or not np.isfinite(strategy).all()
          or strategy.min() < 0 or strategy.max() > 1):
        raise ValueError("Expected probabilities for every date and position")
    rows = []
    while True:
        i = env.i
        if isinstance(strategy, str):
            if strategy == "random":
                action = int(rng.integers(2))
            elif strategy == "sma":
                action = int(env.closes[i] > tape.frame.MA_12.iat[i])
            else:
                action = int(strategy == "hold")
        else:
            action = int(strategy[i, state["held"]] >= .5)
        state, reward, done, _, info = env.step(action)
        rows.append(dict(**info, log_return=reward))
        if done:
            return pd.DataFrame(rows).set_index("date")


def metrics(ledger):
    """Returns, drawdown and fees are fractions. Equity starts at one."""
    equity = ledger.equity
    return pd.Series({
        "net": equity.iloc[-1] - 1,
        "drawdown": (equity / equity.cummax().clip(lower=1) - 1).min(),
        "fees": ledger.fees.sum(),
        "exposure": ledger.target.mean(),
        "fills": int(ledger.trade.abs().sum() + ledger.liquidation.sum()),
    })
