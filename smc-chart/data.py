"""Where candles come from: finds the data file named in config.py, loads it, resamples it.

Plain Python (csv module only), so nothing to install.
"""
import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone

import config

ROOT = os.path.dirname(os.path.abspath(__file__))


@dataclass(slots=True)
class Candle:
    t: int  # open time, unix seconds (UTC)
    o: float
    h: float
    l: float
    c: float
    v: float


def resolve_path(name=None):
    """Turn config.DATA_FILE (or a name you pass in) into a real path."""
    name = name or config.DATA_FILE
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for folder in ("", "data", "sample_data"):
        p = os.path.join(ROOT, folder, name)
        if os.path.exists(p):
            return p
    if os.path.exists(name):  # relative to where you ran the command
        return os.path.abspath(name)
    raise FileNotFoundError(
        f"Could not find '{name}'. Set DATA_FILE in config.py to a CSV in this folder, "
        f"in data/, or in sample_data/.")


def _to_seconds(value):
    """Binance files use seconds, milliseconds or (newer spot files) microseconds."""
    try:
        x = int(float(value))
    except ValueError:
        dt = datetime.fromisoformat(value.strip())
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    if x > 10**14:
        return x // 10**6
    if x > 10**11:
        return x // 10**3
    return x


def load_csv(path):
    """Read a kline CSV into a sorted list of Candle.

    Works with the raw data.binance.vision format (no header; columns are
    open_time, open, high, low, close, volume, ...) and with files that have a
    header row containing open/high/low/close names.
    """
    idx = {"t": 0, "o": 1, "h": 2, "l": 3, "c": 4, "v": 5}
    candles = []
    with open(path, newline="") as f:
        rows = csv.reader(f)
        first = next(rows, None)
        if first is None:
            raise ValueError(f"{path} is empty")
        pending = []
        try:
            float(first[0])
            pending.append(first)  # no header row
        except ValueError:
            names = [h.strip().lower() for h in first]
            time_names = ("open_time", "open time", "timestamp", "time", "date", "datetime")
            for key, options in (("t", time_names), ("o", ("open",)), ("h", ("high",)),
                                 ("l", ("low",)), ("c", ("close",)), ("v", ("volume",))):
                for name in options:
                    if name in names:
                        idx[key] = names.index(name)
                        break
        for row in [*pending, *rows]:
            if not row or len(row) <= max(idx.values()):
                continue
            candles.append(Candle(
                _to_seconds(row[idx["t"]]),
                float(row[idx["o"]]), float(row[idx["h"]]),
                float(row[idx["l"]]), float(row[idx["c"]]),
                float(row[idx["v"]]),
            ))
    candles.sort(key=lambda k: k.t)
    deduped = []
    for k in candles:
        if not deduped or k.t != deduped[-1].t:
            deduped.append(k)
    return deduped


def load_data(name=None):
    """Load the file named in config.DATA_FILE. Returns (path, candles)."""
    path = resolve_path(name)
    return path, load_csv(path)


def base_minutes(candles):
    """Timeframe of the file in minutes (most common gap between candles)."""
    if len(candles) < 2:
        return 1
    gaps = {}
    for a, b in zip(candles[:2000], candles[1:2001]):
        gaps[b.t - a.t] = gaps.get(b.t - a.t, 0) + 1
    return max(1, max(gaps, key=gaps.get) // 60)


def resample(candles, minutes):
    """Aggregate candles into buckets of `minutes` minutes."""
    size = minutes * 60
    out = []
    bucket = None
    for k in candles:
        b = k.t - (k.t % size)
        if out and bucket == b:
            cur = out[-1]
            cur.h = max(cur.h, k.h)
            cur.l = min(cur.l, k.l)
            cur.c = k.c
            cur.v += k.v
        else:
            out.append(Candle(b, k.o, k.h, k.l, k.c, k.v))
            bucket = b
    return out
