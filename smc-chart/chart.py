"""The chart: a small local web server that serves chart.html and the analysed data.

It does no detection itself. main.py hands it a function that turns candles into
detections, and chart.py sends the result to the page.
"""
import json
import os
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import config
import data

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BARS = 20000


def run(file_name, base_candles, analyze, port=None, open_browser=True):
    """Start the chart.

    file_name     shown in the page header
    base_candles  the candles loaded from the data file
    analyze       function(candles, swing_len, min_gap, fvg_max_bars) -> dict of detections
    """
    port = port or config.PORT
    base_tf = data.base_minutes(base_candles)
    cache = {}

    def build(tf, last, swing_len, gap, fvg_len):
        tf = max(tf, base_tf)
        key = (tf, last, swing_len, gap, fvg_len)
        if key not in cache:
            candles = base_candles if tf == base_tf else data.resample(base_candles, tf)
            candles = candles[-last:]
            result = analyze(candles, swing_len, gap, fvg_len)
            if len(cache) > 12:
                cache.clear()
            cache[key] = {
                "file": file_name, "tf": tf, "base_tf": base_tf,
                "total_base_bars": len(base_candles),
                "candles": [[k.t, k.o, k.h, k.l, k.c, k.v] for k in candles],
                **result,
            }
        return cache[key]

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path in ("/", "/chart.html"):
                with open(os.path.join(HERE, "chart.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            if url.path == "/api/config":
                body = json.dumps({"swing": config.SWING_LEN, "gap": config.FVG_MIN_GAP,
                                   "fvglen": config.FVG_MAX_BARS, "last": config.BARS_TO_ANALYZE}).encode()
                return self._send(200, body, "application/json")
            if url.path == "/api/analyze":
                q = parse_qs(url.query)

                def num(name, default, cast=int):
                    try:
                        return cast(q.get(name, [default])[0])
                    except ValueError:
                        return default

                tf = num("tf", base_tf)
                last = min(max(num("last", config.BARS_TO_ANALYZE), 50), MAX_BARS)
                swing_len = min(max(num("swing", config.SWING_LEN), 1), 20)
                gap = min(max(num("gap", config.FVG_MIN_GAP, float), 0.0), 5.0)
                fvg_len = min(max(num("fvglen", config.FVG_MAX_BARS), 3), 500)
                body = json.dumps(build(tf, last, swing_len, gap, fvg_len), separators=(",", ":")).encode()
                return self._send(200, body, "application/json")
            self._send(404, b"not found", "text/plain")

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Chart running at {url}  (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
