"""
DummyJSON Scraper — Scrapes products from dummyjson.com/products.
Demonstrates REST API integration with pagination.
"""

import logging

from config import DUMMYJSON_API
from scrapers.base_scraper import BaseScraper


logger = logging.getLogger(__name__)


class DummyJSONScraper(BaseScraper):
    """Scraper for DummyJSON API (https://dummyjson.com/products)."""

    def __init__(self):
        super().__init__("DummyJSON")
        self.base_url = f"{DUMMYJSON_API}/products"

    def scrape(self, limit: int = 100) -> list[dict]:
        """Fetch products from DummyJSON with pagination."""
        logger.info("[DummyJSON] Starting scrape...")
        products = []
        skip = 0
        batch_size = 30  # DummyJSON default limit

        while skip < limit:
            current_limit = min(batch_size, limit - skip)
            response = self._make_request(
                self.base_url,
                params={"limit": current_limit, "skip": skip},
            )

            if not response:
                logger.error(f"[DummyJSON] Failed at skip={skip}.")
                break

            data = response.json()
            items = data.get("products", [])

            if not items:
                break

            for item in items:
                # Calculate discounted price
                original_price = item.get("price", 0)
                discount_pct = item.get("discountPercentage", 0)
                final_price = original_price * (1 - discount_pct / 100)

                product = self.normalize_product(
                    title=item.get("title", ""),
                    price=final_price,
                    category=item.get("category", ""),
                    source="dummyjson",
                    rating=item.get("rating", 0),
                    image=(item.get("thumbnail", "") or item.get("images", [""])[0]),
                    description=item.get("description", ""),
                    in_stock=item.get("stock", 0) > 0,
                    extra={
                        "brand": item.get("brand", "N/A"),
                        "original_price": round(original_price, 2),
                        "discount_pct": round(discount_pct, 1),
                        "stock": item.get("stock", 0),
                        "source_id": str(item.get("id", "")),
                    },
                )
                products.append(product)

            skip += len(items)
            total = data.get("total", 0)
            logger.info(f"[DummyJSON] Fetched {len(products)}/{total} products.")

            if skip >= total:
                break

        self.stats["products_scraped"] = len(products)
        logger.info(f"[DummyJSON] Scraped {len(products)} products successfully.")
        return products
