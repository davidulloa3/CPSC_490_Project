
import unittest
import httpx

from backend.market_data_client import (
    fetch_market_data,
    MarketDataError
)


TEST_URL = "https://example.test/market-data"


class TestMarketDataClient(unittest.TestCase):

    def fetch_with_handler(self, handler):
        transport = httpx.MockTransport(handler)

        with httpx.Client(transport=transport) as client:
            return fetch_market_data(
                TEST_URL,
                client=client,
                pause=lambda seconds: None
            )

    # Test 21: Successful API response
    def test_successful_request(self):
        def handler(request):
            return httpx.Response(
                200, json={"bars": []}
            )

        result = self.fetch_with_handler(handler)
        self.assertEqual(result, {"bars": []})

    # Test 22: Retry temporary server failure
    def test_server_retry(self):
        calls = []

        def handler(request):
            calls.append(1)

            if len(calls) < 3:
                return httpx.Response(503)

            return httpx.Response(200, json={"ok": True})

        result = self.fetch_with_handler(handler)

        self.assertEqual(result, {"ok": True})
        self.assertEqual(len(calls), 3)

    # Test 23: Rate limit failure
    def test_rate_limit(self):
        calls = []

        def handler(request):
            calls.append(1)
            return httpx.Response(429)

        with self.assertRaises(MarketDataError):
            self.fetch_with_handler(handler)

        self.assertEqual(len(calls), 3)

    # Test 24: Invalid API credentials
    def test_authentication_failure(self):
        calls = []

        def handler(request):
            calls.append(1)
            return httpx.Response(401)

        with self.assertRaises(MarketDataError):
            self.fetch_with_handler(handler)

        self.assertEqual(len(calls), 1)

    # Test 25: Connection timeout
    def test_timeout(self):
        def handler(request):
            raise httpx.ReadTimeout(
                "Connection timed out",
                request=request
            )

        with self.assertRaises(MarketDataError):
            self.fetch_with_handler(handler)

    # Test 26: Invalid JSON response
    def test_invalid_json(self):
        def handler(request):
            return httpx.Response(
                200, text="not valid JSON"
            )

        with self.assertRaises(MarketDataError):
            self.fetch_with_handler(handler)


if __name__ == "__main__":
    unittest.main()
