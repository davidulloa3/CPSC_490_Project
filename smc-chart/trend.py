"""Trend direction, one value per candle."""


def find_trend(num_candles, events):
    """The trend is the direction of the most recent BOS/CHOCH.

    Returns a list with one entry per candle:
        1  = bullish structure
        -1 = bearish structure
        0  = no break yet, so no trend known
    A break is only counted from the candle that closed through the swing.
    """
    trend_at = [0] * num_candles
    by_bar = {e["to"]: e for e in events}
    current = 0
    for t in range(num_candles):
        if t in by_bar:
            current = 1 if by_bar[t]["dir"] == "bull" else -1
        trend_at[t] = current
    return trend_at
