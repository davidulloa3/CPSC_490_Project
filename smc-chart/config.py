"""Settings you are likely to change. Everything else reads from here.

DATA_FILE is the only place the data file name lives. Change it, run `python main.py`,
and the chart uses the new file. A bare file name is looked for in the project folder,
then in data/ and sample_data/.
"""

# --- where the candles come from -------------------------------------------------
DATA_FILE = "sample_data/BTCUSDT-1m-synthetic.csv"

# --- detection defaults (also adjustable from the chart header) -------------------
SWING_LEN = 3         # bars on each side needed to confirm a swing high/low
FVG_MIN_GAP = 0.65    # smallest FVG to keep, as a multiple of the average candle range
FVG_MAX_BARS = 25     # how many bars a gap is drawn for; shorter = easier to read

# --- chart ------------------------------------------------------------------------
BARS_TO_ANALYZE = 2000   # most recent bars loaded into the chart
PORT = 8000
