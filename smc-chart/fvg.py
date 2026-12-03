"""Fair value gaps (three-candle imbalances) and whether price has come back to fill them."""


def find_fvgs(candles, min_gap_ratio=0.65, max_bars=25):
    """A bullish FVG is a gap between the HIGH of candle 1 and the LOW of candle 3;
    a bearish FVG is a gap between the LOW of candle 1 and the HIGH of candle 3.
    Gaps smaller than `min_gap_ratio` times the average candle range are ignored.

    A gap is mitigated the first time a later candle trades back into it.
    `max_bars` only limits how far the chart draws the box (so it stays readable);
    it does not change whether a gap counts as mitigated.

    Returns a list of dicts:
        {"dir": "bull"/"bear", "top": price, "bottom": price,
         "start": index of candle 1, "born": index of candle 3,
         "mit": index of first mitigation or None while still open,
         "end": last bar the box is drawn to}
    """
    if len(candles) < 3:
        return []
    avg_range = sum(k.h - k.l for k in candles) / len(candles)
    min_gap = avg_range * min_gap_ratio
    last_bar = len(candles) - 1

    fvgs = []
    for i in range(1, len(candles) - 1):
        first, third = candles[i - 1], candles[i + 1]
        if third.l - first.h >= min_gap:
            z = {"dir": "bull", "top": third.l, "bottom": first.h}
        elif first.l - third.h >= min_gap:
            z = {"dir": "bear", "top": first.l, "bottom": third.h}
        else:
            continue
        z["start"] = i - 1
        z["born"] = i + 1
        z["mit"] = None
        for k in range(i + 2, len(candles)):
            touched = candles[k].l <= z["top"] if z["dir"] == "bull" else candles[k].h >= z["bottom"]
            if touched:
                z["mit"] = k
                break
        end = z["start"] + max_bars
        if z["mit"] is not None:
            end = min(end, z["mit"])
        z["end"] = min(end, last_bar)
        fvgs.append(z)
    return fvgs
