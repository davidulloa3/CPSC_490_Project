from fastapi import FastAPI
from pathlib import Path
from fastapi import FastAPI, HTTPException
from backend.csv_loader import load_stock_data

app = FastAPI(
    title="Stock Signal Generator",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "Stock Signal Generator API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok"
    }


# Location of the sample stock data file
DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "sample_stock.csv"
)


@app.get("/api/stocks/{symbol}/candles")
def get_stock_candles(symbol: str):

    # Load and validate the CSV data
    try:
        candles = load_stock_data(DATA_FILE)
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="Stock dataset is unavailable"
        )

    # Find records matching the requested stock
    matching_candles = [
        candle for candle in candles
        if candle["symbol"].upper() == symbol.upper()
    ]

    # Return an error if the symbol is not found
    if not matching_candles:
        raise HTTPException(
            status_code=404,
            detail="No stock data found for this symbol"
        )

    return {
        "symbol": symbol.upper(),
        "count": len(matching_candles),
        "candles": matching_candles
    }
