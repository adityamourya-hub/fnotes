"""A simulated paper-trading ledger. It never contacts a broker or exchange.

Orders fill at the price the caller supplies, plus a fee in basis points of notional.
Every account can be replayed from its order history, and that replay is the
reconciliation check reported with each balance.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

STATE_ENV = "FNOTES_PAPER_FILE"
_lock = Lock()


class Ledger:
    def __init__(self, path: str | None = None):
        self.path = Path(path).expanduser() if path else None
        self.accounts: dict[str, dict] = {}
        if self.path and self.path.is_file():
            self.accounts = json.loads(self.path.read_text())

    def _save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.accounts, indent=1))

    def _get(self, name):
        if name not in self.accounts:
            known = ", ".join(sorted(self.accounts)) or "none yet"
            raise ValueError(f"No paper account '{name}'. Existing accounts: {known}. "
                             "Create one with fnotes_paper_create_account.")
        return self.accounts[name]

    def create(self, name, cash, fee_bps):
        with _lock:
            if name in self.accounts:
                raise ValueError(f"Paper account '{name}' already exists. Pick another name or reset it.")
            self.accounts[name] = {"starting_cash": cash, "fee_bps": fee_bps, "orders": []}
            self._save()
        return self.status(name)

    def submit(self, name, symbol, side, quantity, price, note=""):
        with _lock:
            acct = self._get(name)
            state = _replay(acct)
            notional = quantity * price
            fee = notional * acct["fee_bps"] / 10_000
            held = state["positions"].get(symbol, {}).get("quantity", 0.0)
            if side == "buy" and notional + fee > state["cash"] + 1e-9:
                raise ValueError(f"Rejected: buying {quantity} {symbol} at {price} costs "
                                 f"{notional + fee:,.2f} with fees; cash is {state['cash']:,.2f}.")
            if side == "sell" and quantity > held + 1e-12:
                raise ValueError(f"Rejected: selling {quantity} {symbol} but only {held} held. "
                                 "Short selling is not supported in paper accounts.")
            acct["orders"].append({
                "id": len(acct["orders"]) + 1, "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "symbol": symbol, "side": side, "quantity": quantity, "price": price,
                "fee": round(fee, 10), "note": note})
            self._save()
        return {"filled": acct["orders"][-1], **self.status(name)}

    def status(self, name, marks: dict[str, float] | None = None):
        acct = self._get(name)
        state = _replay(acct)
        marks = marks or {}
        positions, value, unrealized = [], 0.0, 0.0
        for sym, pos in sorted(state["positions"].items()):
            if abs(pos["quantity"]) < 1e-12:
                continue
            mark = marks.get(sym, pos["last_price"])
            mv = pos["quantity"] * mark
            value += mv
            unrealized += mv - pos["quantity"] * pos["average_cost"]
            positions.append({"symbol": sym, "quantity": round(pos["quantity"], 8),
                              "average_cost": round(pos["average_cost"], 6), "mark": mark,
                              "mark_source": "supplied" if sym in marks else "last fill",
                              "market_value": round(mv, 2)})
        equity = state["cash"] + value
        start = acct["starting_cash"]
        realized = state["realized"]
        return {
            "account": name, "simulated": True, "cash": round(state["cash"], 2),
            "positions": positions, "equity": round(equity, 2),
            "pnl": {"realized": round(realized, 2), "unrealized": round(unrealized, 2),
                    "fees": round(state["fees"], 2), "total": round(equity - start, 2)},
            "orders": len(acct["orders"]),
            "reconciliation": {
                "check": "starting cash + realized + unrealized - fees = equity",
                "difference": round(start + realized + unrealized - state["fees"] - equity, 8),
                "passed": abs(start + realized + unrealized - state["fees"] - equity) < 1e-6},
        }

    def history(self, name, limit):
        return {"account": name, "orders": self._get(name)["orders"][-limit:]}

    def reset(self, name):
        with _lock:
            self._get(name)["orders"] = []
            self._save()
        return self.status(name)

    def delete(self, name):
        with _lock:
            self._get(name)
            del self.accounts[name]
            self._save()
        return {"deleted": name, "remaining": sorted(self.accounts)}


def _replay(acct):
    cash, fees, realized, positions = acct["starting_cash"], 0.0, 0.0, {}
    for o in acct["orders"]:
        pos = positions.setdefault(o["symbol"], {"quantity": 0.0, "average_cost": 0.0, "last_price": o["price"]})
        notional = o["quantity"] * o["price"]
        if o["side"] == "buy":
            total = pos["quantity"] + o["quantity"]
            pos["average_cost"] = (pos["quantity"] * pos["average_cost"] + notional) / total
            pos["quantity"] = total
            cash -= notional + o["fee"]
        else:
            realized += o["quantity"] * (o["price"] - pos["average_cost"])
            pos["quantity"] -= o["quantity"]
            cash += notional - o["fee"]
        pos["last_price"] = o["price"]
        fees += o["fee"]
    return {"cash": cash, "fees": fees, "realized": realized, "positions": positions}


def default_ledger():
    return Ledger(os.environ.get(STATE_ENV))
