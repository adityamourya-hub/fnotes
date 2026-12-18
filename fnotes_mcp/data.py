"""Price input shared by every data tool: inline CSV, a local file, or the synthetic fixture."""
from io import StringIO
import os
from pathlib import Path

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from .engines import paper

MAX_CSV_CHARS = 2_000_000
ALLOW_PATHS_ENV = "FNOTES_MCP_ALLOW_PATHS"


class PriceSource(BaseModel):
    """Where daily prices come from. Give at most one of csv_text and csv_path."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    csv_text: str | None = Field(
        default=None, max_length=MAX_CSV_CHARS,
        description="Daily CSV with a header row: Date (YYYY-MM-DD) and Close, optionally "
                    "Volume, High and Low. Oldest row first. Example: 'Date,Close\\n2024-01-02,101.5\\n...'")
    csv_path: str | None = Field(
        default=None,
        description="Path to the same CSV on the machine running the server. Only enabled when "
                    "the server runs locally over stdio.")
    synthetic_seed: int = Field(
        default=203, ge=0, le=2**31 - 1,
        description="Seed for the repository's synthetic market, used when no CSV is given.")
    synthetic_sessions: int = Field(default=1260, ge=60, le=10_000,
                                    description="Number of synthetic daily sessions.")


def load(source: PriceSource | None) -> tuple[pd.DataFrame, str]:
    """Return an oldest-first frame with a Close column (plus optional extras) and a label."""
    source = source or PriceSource()
    if source.csv_text and source.csv_path:
        raise ValueError("Give csv_text or csv_path, not both.")
    if source.csv_path:
        if os.environ.get(ALLOW_PATHS_ENV) != "1":
            raise ValueError("csv_path is disabled on this server (HTTP mode). Paste the file as csv_text.")
        path = Path(source.csv_path).expanduser()
        if not path.is_file():
            raise ValueError(f"No file at {path}. Check the path or paste the data as csv_text.")
        raw, label = pd.read_csv(path), f"file {path.name}"
    elif source.csv_text:
        raw, label = pd.read_csv(StringIO(source.csv_text)), "pasted CSV"
    else:
        px = paper.sample(source.synthetic_sessions, source.synthetic_seed)
        frame = px[["A"]].rename(columns={"A": "Close"})
        rng = np.random.default_rng(source.synthetic_seed)
        frame["Volume"] = rng.integers(50_000, 150_000, len(frame)).astype(float)
        return frame, f"synthetic market (seed {source.synthetic_seed})"
    return _clean(raw), label


def _clean(raw: pd.DataFrame) -> pd.DataFrame:
    raw.columns = [str(c).strip().title() for c in raw.columns]
    if not {"Date", "Close"} <= set(raw.columns):
        raise ValueError(f"CSV needs Date and Close columns; found {list(raw.columns)}.")
    try:
        index = pd.to_datetime(raw.pop("Date"), format="%Y-%m-%d")
    except (ValueError, TypeError) as err:
        raise ValueError(f"Dates must be YYYY-MM-DD ({err}).") from None
    keep = [c for c in ("Close", "Volume", "High", "Low") if c in raw]
    frame = raw[keep].apply(pd.to_numeric, errors="coerce").set_axis(index.rename("Date"))
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
        raise ValueError("Dates must be unique and sorted oldest first.")
    prices = frame[[c for c in ("Close", "High", "Low") if c in frame]]
    if not np.isfinite(prices.to_numpy()).all() or (prices.to_numpy() <= 0).any():
        raise ValueError("Prices must all be positive numbers with no gaps.")
    if len(frame) < 30:
        raise ValueError(f"Need at least 30 rows; got {len(frame)}.")
    return frame


def table(frame: pd.DataFrame, rows: int) -> list[dict]:
    """Last `rows` rows as JSON-friendly records with ISO dates and rounded floats."""
    tail = frame.tail(rows).round(6)
    out = tail.reset_index()
    out["Date"] = out["Date"].dt.strftime("%Y-%m-%d")
    return [{k: (None if isinstance(v, float) and not np.isfinite(v) else v)
             for k, v in rec.items()} for rec in out.to_dict("records")]
