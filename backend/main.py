
from pathlib import Path

from fastapi import FastAPI, HTTPException

from backend.csv_loader import load_stock_data


# Create the FastAPI application
app = FastAPI(
    title="Stock Signal Generator API",
    version="0.1.0",
    description="Backend API for our CPSC 490 project"
)


# Sample CSV file location
DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "sample_stock.csv"
)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Stock Signal Generator API",
        "status": "running"
    }


# Health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "message": "Backend is working"
    }


# Stock market data endpoint
@app.get("/api/stocks/{symbol}/candles")
def get_stock_candles(symbol: str):

    # Read and validate stock data
    try:
        candles = load_stock_data(DATA_FILE)

    except (FileNotFoundError, OSError):
        raise HTTPException(
            status_code=503,
            detail="Stock dataset is unavailable"
        )
    
    except ValueError:
        raise HTTPException(
        status_code=503,
        detail="Stock dataset failed validation"
    )

    # Filter data by stock symbol
    matching_candles = [
        candle for candle in candles
        if candle["symbol"].upper() == symbol.upper()
    ]

    # Check if the stock exists
    if not matching_candles:
        raise HTTPException(
            status_code=404,
            detail="No stock data found for this symbol"
        )

    # Return validated stock data
    return {
        "symbol": symbol.upper(),
        "count": len(matching_candles),
        "candles": matching_candles
    }
