"""
Lightweight server for the Emirates Pass Offers viewer.
Uses only Python stdlib — no extra dependencies.

Usage:  python3 serve.py
Then open http://localhost:8000
"""

import http.server
import json
import os
import glob

PORT = 8000
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(PROJECT_DIR, "offers_output")


def latest_json():
    """Return the path to the most recent offers JSON file."""
    files = sorted(glob.glob(os.path.join(OUTPUT_DIR, "emirates_pass_offers_*.json")))
    return files[-1] if files else None


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PROJECT_DIR, **kwargs)

    def do_GET(self):
        if self.path == "/api/offers":
            self.serve_offers_json()
        elif self.path == "/" or self.path == "/index.html":
            self.path = "/index.html"
            super().do_GET()
        else:
            super().do_GET()

    def serve_offers_json(self):
        path = latest_json()
        if not path:
            self.send_error(404, "No offers JSON found. Run scrape.py first.")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        with open(path, "rb") as f:
            self.wfile.write(f.read())


if __name__ == "__main__":
    jf = latest_json()
    if jf:
        with open(jf) as f:
            count = len(json.load(f))
        print(f"Serving {count} offers from {os.path.basename(jf)}")
    else:
        print("⚠ No offers JSON found — run scrape.py first")

    print(f"\n  → http://localhost:{PORT}\n")
    with http.server.HTTPServer(("", PORT), Handler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")
