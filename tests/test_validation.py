
import unittest

from backend.validation import validate_candle, remove_duplicates


class TestStockValidation(unittest.TestCase):

    def setUp(self):
        self.stock_data = {
            "symbol": "AAPL",
            "timestamp": "2026-11-18T14:30:00Z",
            "open": 150.00,
            "high": 155.00,
            "low": 148.00,
            "close": 153.00,
            "volume": 10000
        }

    # Test 1: Valid stock data
    def test_valid_data(self):
        errors = validate_candle(self.stock_data)
        self.assertEqual(errors, [])

    # Test 2: Missing values
    def test_missing_value(self):
        self.stock_data.pop("close")
        errors = validate_candle(self.stock_data)

        self.assertIn("Missing field: close", errors)

    # Test 3: Invalid highest price
    def test_invalid_high_price(self):
        self.stock_data["high"] = 145.00
        errors = validate_candle(self.stock_data)

        self.assertIn("High price is inconsistent", errors)

    # Test 4: Negative volume
    def test_negative_volume(self):
        self.stock_data["volume"] = -500
        errors = validate_candle(self.stock_data)

        self.assertIn("Invalid volume", errors)

    # Test 5: Invalid timestamp
    def test_invalid_timestamp(self):
        self.stock_data["timestamp"] = "invalid-date"
        errors = validate_candle(self.stock_data)

        self.assertIn("Invalid timestamp", errors)

    # Test 6: Missing timezone
    def test_missing_timezone(self):
        self.stock_data["timestamp"] = "2026-11-18T14:30:00"
        errors = validate_candle(self.stock_data)

        self.assertIn(
            "Timestamp must include a timezone", errors
        )

    # Test 7: Duplicate records
    def test_duplicate_records(self):
        records = [
            self.stock_data,
            self.stock_data.copy(),
            self.stock_data.copy()
        ]

        cleaned = remove_duplicates(records)

        self.assertEqual(len(cleaned), 1)

    # Test 8: Invalid stock symbol
    def test_invalid_symbol(self):
        self.stock_data["symbol"] = ""
        errors = validate_candle(self.stock_data)

        self.assertIn("Invalid stock symbol", errors)


if __name__ == "__main__":
    unittest.main()
