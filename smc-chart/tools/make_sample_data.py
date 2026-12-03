"""Write a SYNTHETIC 1m file in Binance kline format so the chart runs without a download.

This is random data shaped like BTCUSDT, not real market data. For real data, download
monthly files from https://data.binance.vision (spot > klines > BTCUSDT > 1m).

    python tools/make_sample_data.py sample_data/BTCUSDT-1m-synthetic.csv
"""
import math
import os
import random
import sys


def main(out_path, days=7, seed=7):
    rnd = random.Random(seed)
    price = 90000.0
    t_ms = 1_735_689_600_000  # 2025-01-01 00:00:00 UTC
    trend = 0.0
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as f:
        for i in range(days * 24 * 60):
            if i % 180 == 0:  # new drift regime every 3 hours
                trend = rnd.gauss(0, 14)
            vol = 28 + 22 * abs(math.sin(i / 400))
            o = price
            body = trend + rnd.gauss(0, vol)
            if rnd.random() < 0.05:
                body *= 3.2  # displacement candle
            c = o + body
            h = max(o, c) + abs(rnd.gauss(0, vol * 0.5))
            l = min(o, c) - abs(rnd.gauss(0, vol * 0.5))
            v = abs(rnd.gauss(12, 6)) + abs(body) / 25
            close_ms = t_ms + 59_999
            f.write(f"{t_ms},{o:.2f},{h:.2f},{l:.2f},{c:.2f},{v:.5f},{close_ms},0,0,0,0,0\n")
            price = c
            t_ms += 60_000
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample_data/BTCUSDT-1m-synthetic.csv")
