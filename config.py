"""
Configuration settings for E-Commerce Product Dashboard.
"""

import os

# ─── Base Paths ──────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "products.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
LOG_DIR = os.path.join(BASE_DIR, "logs")

# ─── API Endpoints ───────────────────────────────────────────
FAKESTORE_API = "https://fakestoreapi.com"
DUMMYJSON_API = "https://dummyjson.com"
BOOKS_TOSCRAPE_URL = "https://books.toscrape.com"

# ─── Request Settings ────────────────────────────────────────
REQUEST_DELAY = 1.0  # seconds between requests
MAX_RETRIES = 3
TIMEOUT = 15  # seconds
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Edge/120.0.0.0",
]

# ─── Flask Settings ──────────────────────────────────────────
FLASK_HOST = "127.0.0.1"
FLASK_PORT = 5000
FLASK_DEBUG = True

# ─── Source Identifiers ──────────────────────────────────────
SOURCES = {
    "fakestore": {"name": "FakeStore", "color": "#6366f1"},
    "dummyjson": {"name": "DummyJSON", "color": "#f59e0b"},
    "books": {"name": "Books to Scrape", "color": "#10b981"},
}
