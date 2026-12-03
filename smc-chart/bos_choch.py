"""Break of structure (BOS) and change of character (CHOCH)."""


def find_bos_choch(candles, swings):
    """Walk forward one candle at a time. A candle CLOSE beyond the latest unbroken
    swing is a break. If it goes the same way as the previous break it is a BOS
    (trend continues); if it goes the other way it is a CHOCH (trend flips).
    The very first break only sets the direction and is labelled BOS.

    Returns a list of dicts:
        {"type": "BOS"/"CHOCH", "dir": "bull"/"bear", "level": price,
         "from": index of the broken swing, "to": index of the closing candle}
    """
    by_conf = {}  # swings grouped by the bar on which they became known
    for s in swings:
        by_conf.setdefault(s["conf"], []).append(s)

    events = []
    last_high = last_low = None
    direction = None  # direction of the previous break
    for t, k in enumerate(candles):
        for s in by_conf.get(t, ()):
            if s["type"] == "H":
                last_high = {"i": s["i"], "p": s["p"], "broken": False}
            else:
                last_low = {"i": s["i"], "p": s["p"], "broken": False}

        if last_high and not last_high["broken"] and k.c > last_high["p"]:
            kind = "CHOCH" if direction == "bear" else "BOS"
            events.append({"type": kind, "dir": "bull", "level": last_high["p"],
                           "from": last_high["i"], "to": t})
            last_high["broken"] = True
            direction = "bull"
        elif last_low and not last_low["broken"] and k.c < last_low["p"]:
            kind = "CHOCH" if direction == "bull" else "BOS"
            events.append({"type": kind, "dir": "bear", "level": last_low["p"],
                           "from": last_low["i"], "to": t})
            last_low["broken"] = True
            direction = "bear"
    return events
