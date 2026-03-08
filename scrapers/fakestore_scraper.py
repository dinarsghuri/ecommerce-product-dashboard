"""
FakeStore API Scraper — Scrapes products from fakestoreapi.com.
Demonstrates REST API integration skills.
"""

import logging

from config import FAKESTORE_API
from scrapers.base_scraper import BaseScraper


logger = logging.getLogger(__name__)


class FakeStoreScraper(BaseScraper):
    """Scraper for FakeStore API (https://fakestoreapi.com)."""

    def __init__(self):
        super().__init__("FakeStore")
        self.base_url = FAKESTORE_API

    def scrape(self) -> list[dict]:
        """Fetch all products from FakeStore API."""
        logger.info("[FakeStore] Starting scrape...")
        products = []

        response = self._make_request(f"{self.base_url}/products")
        if not response:
            logger.error("[FakeStore] Failed to fetch products.")
            return products

        data = response.json()
        logger.info(f"[FakeStore] Received {len(data)} products from API.")

        for item in data:
            product = self.normalize_product(
                title=item.get("title", ""),
                price=item.get("price", 0),
                category=item.get("category", ""),
                source="fakestore",
                rating=item.get("rating", {}).get("rate", 0),
                image=item.get("image", ""),
                description=item.get("description", ""),
                in_stock=True,
                extra={
                    "rating_count": item.get("rating", {}).get("count", 0),
                    "source_id": str(item.get("id", "")),
                },
            )
            products.append(product)

        self.stats["products_scraped"] = len(products)
        logger.info(f"[FakeStore] Scraped {len(products)} products successfully.")
        return products

    def get_categories(self) -> list[str]:
        """Fetch available categories."""
        response = self._make_request(f"{self.base_url}/products/categories")
        if response:
            return response.json()
        return []
