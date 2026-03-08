"""
Base Scraper — Abstract base class for all scrapers.
Provides common functionality: session management, retries, rate limiting, stats.
"""

import time
import random
import logging
from abc import ABC, abstractmethod

import requests

from config import USER_AGENTS, REQUEST_DELAY, MAX_RETRIES, TIMEOUT


logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for all data source scrapers."""

    def __init__(self, source_name: str):
        self.source_name = source_name
        self.session = requests.Session()
        self.stats = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "products_scraped": 0,
        }

    def _get_headers(self) -> dict:
        """Return headers with a random User-Agent."""
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "application/json, text/html, */*",
            "Accept-Language": "en-US,en;q=0.9",
        }

    def _make_request(self, url: str, params: dict = None) -> requests.Response | None:
        """Make an HTTP request with retries and rate limiting."""
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                self.stats["total_requests"] += 1
                logger.info(f"[{self.source_name}] Request #{self.stats['total_requests']}: {url}")

                response = self.session.get(
                    url,
                    headers=self._get_headers(),
                    params=params,
                    timeout=TIMEOUT,
                )
                response.raise_for_status()
                self.stats["successful_requests"] += 1

                # Rate limiting
                time.sleep(REQUEST_DELAY)
                return response

            except requests.RequestException as e:
                logger.warning(
                    f"[{self.source_name}] Attempt {attempt}/{MAX_RETRIES} failed: {e}"
                )
                if attempt < MAX_RETRIES:
                    wait = 2 ** attempt
                    logger.info(f"[{self.source_name}] Retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    self.stats["failed_requests"] += 1
                    logger.error(f"[{self.source_name}] All retries failed for {url}")
                    return None

    def get_stats(self) -> dict:
        """Return scraping statistics."""
        total = self.stats["total_requests"]
        success = self.stats["successful_requests"]
        rate = f"{(success / total * 100):.1f}%" if total > 0 else "N/A"
        return {
            **self.stats,
            "success_rate": rate,
        }

    @abstractmethod
    def scrape(self) -> list[dict]:
        """Scrape products from the data source. Returns list of product dicts."""
        pass

    @staticmethod
    def normalize_product(
        title: str,
        price: float,
        category: str,
        source: str,
        rating: float = 0.0,
        image: str = "",
        description: str = "",
        in_stock: bool = True,
        extra: dict = None,
    ) -> dict:
        """Create a normalized product dictionary."""
        product = {
            "title": title.strip() if title else "Unknown",
            "price": round(float(price), 2),
            "category": category.strip() if category else "Uncategorized",
            "source": source,
            "rating": round(float(rating), 1),
            "image": image,
            "description": (description[:500] if description else ""),
            "in_stock": in_stock,
        }
        if extra:
            product.update(extra)
        return product
