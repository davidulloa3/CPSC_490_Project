
import unittest

from backend.validation import validate_candle, remove_duplicates, find_missing_intervals, normalize_timestamp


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


from backend.validation import normalize_timestamp


class TestTimestampNormalization(unittest.TestCase):

    # Test 9: Convert Eastern time to UTC
    def test_timezone_conversion(self):
        timestamp = "2026-11-18T09:30:00-05:00"

        result = normalize_timestamp(timestamp)

        self.assertEqual(
            result,
            "2026-11-18T14:30:00Z"
        )

    # Test 10: Equivalent timestamps
    def test_equivalent_timestamps(self):
        first = "2026-11-18T14:30:00Z"
        second = "2026-11-18T09:30:00-05:00"

        self.assertEqual(
            normalize_timestamp(first),
            normalize_timestamp(second)
        )

    # Test 11: Reject timestamps without timezone
    def test_missing_timezone_normalization(self):
        timestamp = "2026-11-18T09:30:00"

        with self.assertRaises(ValueError):
            normalize_timestamp(timestamp)


class TestMissingIntervals(unittest.TestCase):

    # Test 16: Detect missing 5-minute bar
    def test_missing_interval(self):
        candles = [
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-18T14:30:00Z"
            },
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-18T14:40:00Z"
            }
        ]

        gaps = find_missing_intervals(candles)

        self.assertEqual(len(gaps), 1)
        self.assertEqual(
            gaps[0]["missing_timestamps"],
            ["2026-11-18T14:35:00Z"]
        )

    # Test 17: Dataset without gaps
    def test_no_missing_intervals(self):
        candles = [
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-18T14:30:00Z"
            },
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-18T14:35:00Z"
            }
        ]

        gaps = find_missing_intervals(candles)

        self.assertEqual(gaps, [])

    # Test 18: Do not flag overnight market closure
    def test_overnight_gap(self):
        candles = [
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-18T20:55:00Z"
            },
            {
                "symbol": "AAPL",
                "timestamp": "2026-11-19T14:30:00Z"
            }
        ]

        gaps = find_missing_intervals(candles)

        self.assertEqual(gaps, [])


class TestDuplicateConflicts(unittest.TestCase):

    def setUp(self):
        self.candle = {
            "symbol": "AAPL",
            "timestamp": "2026-11-18T14:30:00Z",
            "open": 150.0,
            "high": 155.0,
            "low": 148.0,
            "close": 153.0,
            "volume": 10000
        }

    # Test 19: Detect conflicting duplicates
    def test_conflicting_duplicate(self):
        second = self.candle.copy()
        second["close"] = 154.0

        with self.assertRaises(ValueError):
            remove_duplicates([
                self.candle, second
            ])

    # Test 20: Detect duplicate timestamps
    # representing the same moment
    def test_equivalent_timestamp_duplicate(self):
        second = self.candle.copy()
        second["timestamp"] = (
            "2026-11-18T09:30:00-05:00"
        )

        cleaned = remove_duplicates([
            self.candle, second
        ])

        self.assertEqual(len(cleaned), 1)





if __name__ == "__main__":
    unittest.main()
