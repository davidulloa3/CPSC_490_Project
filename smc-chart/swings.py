"""Swing highs and lows. BOS/CHOCH and trend are built on these."""


def find_swings(candles, swing_len=3):
    """A swing high (or low) is a candle whose high (or low) is beyond `swing_len`
    candles on each side. It can only be known `swing_len` bars after it forms,
    so `conf` records the bar where it became known.

    Returns a list of dicts sorted by position:
        {"i": index, "p": price, "type": "H" or "L", "tag": "HH"/"LH"/"HL"/"LL", "conf": index}
    """
    n = swing_len
    swings = []
    for i in range(n, len(candles) - n):
        is_high = is_low = True
        for j in range(1, n + 1):
            if not (candles[i].h > candles[i - j].h and candles[i].h >= candles[i + j].h):
                is_high = False
            if not (candles[i].l < candles[i - j].l and candles[i].l <= candles[i + j].l):
                is_low = False
        if is_high:
            swings.append({"i": i, "p": candles[i].h, "type": "H", "conf": i + n})
        if is_low:
            swings.append({"i": i, "p": candles[i].l, "type": "L", "conf": i + n})
    swings.sort(key=lambda s: s["i"])

    prev_high = prev_low = None  # tag each swing against the previous one of its kind
    for s in swings:
        if s["type"] == "H":
            s["tag"] = "H" if prev_high is None else ("HH" if s["p"] > prev_high else "LH")
            prev_high = s["p"]
        else:
            s["tag"] = "L" if prev_low is None else ("HL" if s["p"] > prev_low else "LL")
            prev_low = s["p"]
    return swings
