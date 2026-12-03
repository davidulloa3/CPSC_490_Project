# SMC Chart

A small local charting tool that loads a Binance kline CSV (for example BTCUSDT 1m) and draws Smart Money Concepts on the candles: swings, BOS, CHOCH, trend and fair value gaps.

Pure Python 3.10+ standard library for the backend and plain HTML canvas for the chart. Nothing to install.

![SMC Chart](docs/screenshot.png)

## Run it

```bash
python main.py
```

Your browser opens at http://127.0.0.1:8000.

## Changing the data file

Open `config.py` and edit one line:

```python
DATA_FILE = "sample_data/BTCUSDT-1m-synthetic.csv"
```

Put your own file in the project folder (or in `data/`), set `DATA_FILE = "BTCUSDT-1m-2025-01.csv"`, and run `python main.py` again. A bare file name is searched for in the project folder, then `data/`, then `sample_data/`. To try a file once without editing the config, run `python main.py other-file.csv`.

The bundled sample is **synthetic** (random data shaped like BTCUSDT). For real data, download monthly kline files from https://data.binance.vision (spot, klines, BTCUSDT, 1m) and unzip them. Files with or without a header row work, and timestamps in seconds, milliseconds or microseconds are all handled.

## Files

| File | Job |
| --- | --- |
| `config.py` | Data file name and detection defaults. The one place you edit settings |
| `data.py` | Finds the data file, loads the CSV, resamples timeframes |
| `swings.py` | Swing highs and lows (HH / HL / LH / LL) |
| `bos_choch.py` | Break of structure and change of character |
| `trend.py` | Trend direction for every candle |
| `fvg.py` | Fair value gaps and whether they have been mitigated |
| `main.py` | Combines all the detectors and starts the chart |
| `chart.py` | Local server that sends the data to the page |
| `chart.html` | The chart itself |
| `tools/make_sample_data.py` | Creates the synthetic sample file |
| `tests/` | Unit tests |

To use your own detector for any concept, change the matching line in `analyze()` in `main.py`. It only needs to return the same shape as the file it replaces (each file's docstring describes it).

## Using the chart

| Control | What it does |
| --- | --- |
| Timeframe | Resamples the file to 3m, 5m, 15m, 30m, 1h, 4h or 1d |
| Bars | How many of the most recent bars to load (up to 20,000) |
| Swing | Bars on each side needed to confirm a swing. Higher means fewer, bigger swings |
| Min FVG | Smallest gap to show, as a multiple of the average candle range |
| FVG length | How many bars each gap box is drawn for. Shorter is easier to read |
| Layer chips | Turn BOS/CHOCH, FVG, mitigated FVGs, trend and swings on or off |

Drag to pan, scroll to zoom, double-click to jump back to the latest bars. Click an entry in the structure log to jump to that break. The defaults for Swing, Min FVG, FVG length and Bars come from `config.py`.

## How detection works

Everything only looks at information that existed at the time.

1. **Swings**: a high (or low) beyond `Swing` candles on each side, confirmed `Swing` bars after it forms.
2. **BOS / CHOCH**: walking forward, a candle close through the latest unbroken swing is a BOS if it continues the previous break's direction and a CHOCH if it reverses it. The first break only sets the direction.
3. **Trend**: the direction of the most recent BOS or CHOCH.
4. **FVG**: a three-candle imbalance where candle 1 and candle 3 do not overlap, at least `Min FVG` times the average range. A gap is mitigated the first time a later candle trades back into it. `FVG length` only limits how far the box is drawn.

## Tests

```bash
python -m unittest discover -s tests -v
```
