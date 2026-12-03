
from datetime import datetime
from math import isfinite
from datetime import datetime, timezone


REQUIRED_FIELDS = [
    "symbol",
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume"
]


def validate_candle(candle):
    errors = []

    # Check for missing fields
    for field in REQUIRED_FIELDS:
        if field not in candle or candle[field] is None:
            errors.append(f"Missing field: {field}")

    if errors:
        return errors

    # Check stock symbol
    if not isinstance(candle["symbol"], str) or not candle["symbol"].strip():
        errors.append("Invalid stock symbol")

    # Check timestamp
    try:
        timestamp = datetime.fromisoformat(
            candle["timestamp"].replace("Z", "+00:00")
        )
        if timestamp.tzinfo is None:
            errors.append("Timestamp must include a timezone")
    except (ValueError, TypeError, AttributeError):
        errors.append("Invalid timestamp")

    # Check OHLC prices
    prices = {}

    for field in ["open", "high", "low", "close"]:
        value = candle[field]

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            or value <= 0
        ):
            errors.append(f"Invalid {field} price")
        else:
            prices[field] = value

    # Check price relationships
    if len(prices) == 4:
        if prices["high"] < max(
            prices["open"], prices["low"], prices["close"]
        ):
            errors.append("High price is inconsistent")

        if prices["low"] > min(
            prices["open"], prices["high"], prices["close"]
        ):
            errors.append("Low price is inconsistent")

    # Check volume
    volume = candle["volume"]

    if (
        isinstance(volume, bool)
        or not isinstance(volume, int)
        or volume < 0
    ):
        errors.append("Invalid volume")

    return errors

def remove_duplicates(candles):
    unique_candles = []
    seen = set()

    for candle in candles:
        key = (
            candle["symbol"],
            candle["timestamp"]
        )

        if key in seen:
            print(f"Duplicate found: {key}")
            continue

        seen.add(key)
        unique_candles.append(candle)

    return unique_candles


def normalize_timestamp(timestamp):
    # Convert timestamp string into a datetime object
    date = datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )

    # Make sure the timestamp includes a timezone
    if date.tzinfo is None or date.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone")

    # Convert timestamp to UTC
    utc_date = date.astimezone(timezone.utc)

    # Return standardized ISO 8601 timestamp
    return utc_date.isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")



if __name__ == "__main__":

    stock_data = {
        "symbol": "AAPL",
        "timestamp": "2026-11-18T14:30:00Z",
        "open": 150.00,
        "high": 145.00,
        "low": 148.00,
        "close": 153.00,
        "volume": 10000
    }

    errors = validate_candle(stock_data)

    if not errors:
        print("Stock data is valid!")
    else:
        print("Validation errors:")
        for error in errors:
            print(error)


    # Test duplicate detection
    stock_data["high"] = 155.00

    stock_data_list = [
        stock_data,
        stock_data.copy(),
        stock_data.copy()
    ]

    cleaned_data = remove_duplicates(stock_data_list)

    print(f"Original records: {len(stock_data_list)}")
    print(f"Unique records: {len(cleaned_data)}")
