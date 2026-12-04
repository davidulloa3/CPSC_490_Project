
import csv

from backend.validation import (
    validate_candle,
    remove_duplicates,
    normalize_timestamp
)


def load_stock_data(filename):
    records = []
    rejected = []

    with open(filename, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):
            try:
                candle = {
                    "symbol": row["symbol"],
                    "timestamp": row["timestamp"],
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": int(row["volume"])
                }

                errors = validate_candle(candle)

                if errors:
                    rejected.append((row_number, errors))
                else:
                    candle["timestamp"] = normalize_timestamp( candle["timestamp"])
                    records.append(candle)

            except (ValueError, TypeError, KeyError) as error:
                rejected.append((row_number, [str(error)]))

    clean_records = remove_duplicates(records)

    print(f"Records loaded: {len(records)}")
    print(f"Unique valid records: {len(clean_records)}")
    print(f"Rejected records: {len(rejected)}")

    for row_number, errors in rejected:
        print(f"Row {row_number}: {errors}")

    return clean_records


if __name__ == "__main__":
    data = load_stock_data("data/sample_stock.csv")

    for candle in data:
        print(candle)
