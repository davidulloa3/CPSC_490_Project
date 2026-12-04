
import time
import httpx


class MarketDataError(Exception):
    pass


def fetch_market_data(url, client=None, attempts=3, pause=time.sleep):

    if attempts < 1:
        raise ValueError("Attempts must be at least 1")

    # Create a client if one was not provided
    owns_client = client is None

    if owns_client:
        client = httpx.Client(timeout=10.0)

    try:
        for attempt in range(1, attempts + 1):

            try:
                response = client.get(url)

            # Handle connection and timeout errors
            except (httpx.TimeoutException, httpx.NetworkError) as error:
                if attempt == attempts:
                    raise MarketDataError(
                        "Market data API unavailable after retries"
                    ) from error

            else:
                status = response.status_code

                # Temporary server errors or rate limits
                if status in (429, 500, 502, 503, 504):
                    if attempt == attempts:
                        raise MarketDataError(
                            f"Market data API unavailable ({status})"
                        )

                # Authentication errors
                elif status in (401, 403):
                    raise MarketDataError(
                        "Market data API authentication failed"
                    )

                # Other unsuccessful HTTP responses
                elif not 200 <= status < 300:
                    raise MarketDataError(
                        f"Market data API request failed ({status})"
                    )

                else:
                    try:
                        return response.json()
                    except ValueError as error:
                        raise MarketDataError(
                            "Invalid JSON from market data API"
                        ) from error

            # Wait before another attempt
            pause(min(2 ** (attempt - 1), 4))

    finally:
        if owns_client:
            client.close()
