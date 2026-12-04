
import unittest

from fastapi.testclient import TestClient
from backend.main import app


client = TestClient(app)


class TestStockAPI(unittest.TestCase):

    # Test 1: Home endpoint
    def test_home(self):
        response = client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"], "running"
        )

    # Test 2: Health check
    def test_health(self):
        response = client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["status"], "ok"
        )

    # Test 3: Valid stock symbol
    def test_valid_stock(self):
        response = client.get(
            "/api/stocks/AAPL/candles"
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data["symbol"], "AAPL")
        self.assertEqual(data["count"], 4)
        self.assertEqual(len(data["candles"]), 4)

    # Test 4: Stock symbol not found
    def test_invalid_stock(self):
        response = client.get(
            "/api/stocks/MSFT/candles"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "No stock data found for this symbol"
        )


if __name__ == "__main__":
    unittest.main()
