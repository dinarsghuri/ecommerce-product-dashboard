"""
Books Scraper — Scrapes book data from books.toscrape.com.
Demonstrates HTML scraping with BeautifulSoup and pagination.
"""

import logging

from bs4 import BeautifulSoup

from config import BOOKS_TOSCRAPE_URL
from scrapers.base_scraper import BaseScraper


logger = logging.getLogger(__name__)

RATING_MAP = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
}


class BooksScraper(BaseScraper):
    """Scraper for Books to Scrape (https://books.toscrape.com)."""

    def __init__(self):
        super().__init__("Books")
        self.base_url = BOOKS_TOSCRAPE_URL

    def scrape(self, max_pages: int = 5) -> list[dict]:
        """Scrape books from books.toscrape.com with pagination."""
        logger.info(f"[Books] Starting scrape (max {max_pages} pages)...")
        products = []

        for page in range(1, max_pages + 1):
            url = f"{self.base_url}/catalogue/page-{page}.html"
            response = self._make_request(url)

            if not response:
                logger.warning(f"[Books] Failed to fetch page {page}.")
                break

            soup = BeautifulSoup(response.text, "lxml")
            articles = soup.select("article.product_pod")

            if not articles:
                logger.info(f"[Books] No more products on page {page}.")
                break

            for article in articles:
                product = self._parse_book(article)
                if product:
                    products.append(product)

            logger.info(f"[Books] Page {page}: {len(articles)} books found.")

        self.stats["products_scraped"] = len(products)
        logger.info(f"[Books] Scraped {len(products)} books successfully.")
        return products

    def _parse_book(self, article) -> dict | None:
        """Parse a single book article element."""
        try:
            # Title
            title_tag = article.select_one("h3 a")
            title = title_tag["title"] if title_tag else "Unknown"

            # Price
            price_text = article.select_one("p.price_color")
            price = float(price_text.text.strip("£Â").strip()) if price_text else 0.0

            # Rating
            star_tag = article.select_one("p.star-rating")
            rating = 0
            if star_tag:
                classes = star_tag.get("class", [])
                for cls in classes:
                    if cls.lower() in RATING_MAP:
                        rating = RATING_MAP[cls.lower()]
                        break

            # Stock
            in_stock = bool(article.select_one("p.instock.availability"))

            # Image
            img_tag = article.select_one("img.thumbnail")
            image = ""
            if img_tag and img_tag.get("src"):
                image = f"{self.base_url}/{img_tag['src'].lstrip('../')}"

            return self.normalize_product(
                title=title,
                price=price,
                category="Books",
                source="books",
                rating=float(rating),
                image=image,
                description="",
                in_stock=in_stock,
            )

        except Exception as e:
            logger.warning(f"[Books] Failed to parse book: {e}")
            return None
