"""Run this file.  python main.py

Loads the data file named in config.py, runs every detector, and opens the chart.
You can also pass a different file for one run:  python main.py BTCUSDT-1m-2025-01.csv
"""
import argparse
import os

import bos_choch
import chart
import config
import data
import fvg
import swings
import trend


def analyze(candles, swing_len=config.SWING_LEN, min_gap=config.FVG_MIN_GAP,
            fvg_max_bars=config.FVG_MAX_BARS):
    """Run each detector on the candles and combine the results.

    Swap any line here for your own detector as long as it returns the same shape.
    """
    found_swings = swings.find_swings(candles, swing_len)
    events = bos_choch.find_bos_choch(candles, found_swings)
    return {
        "swings": found_swings,
        "events": events,
        "trend_at": trend.find_trend(len(candles), events),
        "fvgs": fvg.find_fvgs(candles, min_gap, fvg_max_bars),
    }


def main():
    ap = argparse.ArgumentParser(description="Chart SMC detections on a Binance kline CSV.")
    ap.add_argument("file", nargs="?", help="data file (default: DATA_FILE in config.py)")
    ap.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = ap.parse_args()

    print("Loading data ...")
    path, candles = data.load_data(args.file)
    if not candles:
        raise SystemExit(f"No candles found in {path}")
    print(f"{os.path.basename(path)}: {len(candles):,} candles, {data.base_minutes(candles)}m timeframe")
    chart.run(os.path.basename(path), candles, analyze, open_browser=not args.no_browser)


if __name__ == "__main__":
    main()
