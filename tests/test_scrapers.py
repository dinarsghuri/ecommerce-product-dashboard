"""
Unit tests for E-Commerce Product Dashboard.
Tests scrapers, database, analyzer, and exporter with mocked HTTP responses.
"""

import os
import json
import tempfile
import unittest
from unittest.mock import patch, MagicMock

from scrapers.base_scraper import BaseScraper
from scrapers.fakestore_scraper import FakeStoreScraper
from scrapers.dummyjson_scraper import DummyJSONScraper
from scrapers.books_scraper import BooksScraper
from data.database import Database
from data.analyzer import Analyzer
from export.exporter import Exporter


# ─── Sample Data ──────────────────────────────────────────────

FAKESTORE_RESPONSE = [
    {
        "id": 1,
        "title": "Fjallraven Backpack",
        "price": 109.95,
        "description": "Your perfect pack for everyday use.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/81fPKd-2AYL.jpg",
        "rating": {"rate": 3.9, "count": 120},
    },
    {
        "id": 2,
        "title": "Mens Casual T-Shirts",
        "price": 22.3,
        "description": "Slim-fitting style.",
        "category": "men's clothing",
        "image": "https://fakestoreapi.com/img/71-3HjGNDUL.jpg",
        "rating": {"rate": 4.1, "count": 259},
    },
]

DUMMYJSON_RESPONSE = {
    "products": [
        {
            "id": 1,
            "title": "iPhone 9",
            "price": 549,
            "description": "An apple mobile",
            "category": "smartphones",
            "thumbnail": "https://dummyjson.com/img.jpg",
            "rating": 4.69,
            "stock": 94,
            "brand": "Apple",
            "discountPercentage": 12.96,
            "images": [],
        },
    ],
    "total": 1,
    "skip": 0,
    "limit": 30,
}

BOOKS_HTML = """
<html><body>
<ol class="row">
    <article class="product_pod">
        <h3><a href="book1.html" title="A Light in the Attic">A Light in the Attic</a></h3>
        <p class="price_color">£51.77</p>
        <p class="star-rating Three"></p>
        <p class="instock availability"><i></i>In stock</p>
        <div class="image_container"><img class="thumbnail" src="../media/img/book1.jpg"></div>
    </article>
    <article class="product_pod">
        <h3><a href="book2.html" title="Tipping the Velvet">Tipping the Velvet</a></h3>
        <p class="price_color">£53.74</p>
        <p class="star-rating One"></p>
        <p class="instock availability"><i></i>In stock</p>
        <div class="image_container"><img class="thumbnail" src="../media/img/book2.jpg"></div>
    </article>
</ol>
</body></html>
"""


# ─── Test Scrapers ────────────────────────────────────────────

class TestFakeStoreScraper(unittest.TestCase):
    """Test FakeStore API scraper."""

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_scrape_products(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.json.return_value = FAKESTORE_RESPONSE
        mock_request.return_value = mock_resp

        scraper = FakeStoreScraper()
        products = scraper.scrape()

        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["title"], "Fjallraven Backpack")
        self.assertEqual(products[0]["price"], 109.95)
        self.assertEqual(products[0]["source"], "fakestore")
        self.assertAlmostEqual(products[0]["rating"], 3.9)

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_scrape_empty(self, mock_request):
        mock_request.return_value = None
        scraper = FakeStoreScraper()
        products = scraper.scrape()
        self.assertEqual(len(products), 0)


class TestDummyJSONScraper(unittest.TestCase):
    """Test DummyJSON API scraper."""

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_scrape_products(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.json.return_value = DUMMYJSON_RESPONSE
        mock_request.return_value = mock_resp

        scraper = DummyJSONScraper()
        products = scraper.scrape()

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["title"], "iPhone 9")
        self.assertEqual(products[0]["source"], "dummyjson")
        # Check discount was applied: 549 * (1 - 12.96/100) = 477.84
        self.assertAlmostEqual(products[0]["price"], 477.84, places=1)

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_scrape_pagination_stops(self, mock_request):
        mock_request.return_value = None
        scraper = DummyJSONScraper()
        products = scraper.scrape()
        self.assertEqual(len(products), 0)


class TestBooksScraper(unittest.TestCase):
    """Test Books.toscrape.com scraper."""

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_scrape_books(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.text = BOOKS_HTML
        mock_request.return_value = mock_resp

        scraper = BooksScraper()
        products = scraper.scrape(max_pages=1)

        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["title"], "A Light in the Attic")
        self.assertEqual(products[0]["price"], 51.77)
        self.assertEqual(products[0]["source"], "books")
        self.assertEqual(products[0]["rating"], 3.0)

    @patch("scrapers.base_scraper.BaseScraper._make_request")
    def test_rating_parsing(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.text = BOOKS_HTML
        mock_request.return_value = mock_resp

        scraper = BooksScraper()
        products = scraper.scrape(max_pages=1)

        self.assertEqual(products[1]["rating"], 1.0)  # "One" star


# ─── Test Database ────────────────────────────────────────────

class TestDatabase(unittest.TestCase):
    """Test SQLite database operations."""

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.db = Database(db_path=self.tmp.name)

    def tearDown(self):
        os.unlink(self.tmp.name)

    def _sample_products(self):
        return [
            BaseScraper.normalize_product("Product A", 10.0, "Cat1", "fakestore", rating=4.0),
            BaseScraper.normalize_product("Product B", 25.5, "Cat2", "dummyjson", rating=3.5),
            BaseScraper.normalize_product("Product C", 8.99, "Cat1", "books", rating=5.0),
        ]

    def test_save_new_products(self):
        stats = self.db.save_products(self._sample_products())
        self.assertEqual(stats["new"], 3)
        self.assertEqual(stats["updated"], 0)

    def test_update_existing_products(self):
        self.db.save_products(self._sample_products())
        # Save again — should update not insert
        stats = self.db.save_products(self._sample_products())
        self.assertEqual(stats["new"], 0)
        self.assertEqual(stats["updated"], 3)

    def test_detect_price_changes(self):
        self.db.save_products(self._sample_products())
        # Change prices
        changed = self._sample_products()
        changed[0]["price"] = 15.0  # changed
        changed[1]["price"] = 25.5  # same
        stats = self.db.save_products(changed)
        self.assertEqual(stats["price_changes"], 1)

    def test_get_all_products(self):
        self.db.save_products(self._sample_products())
        products = self.db.get_all_products()
        self.assertEqual(len(products), 3)

    def test_get_products_by_source(self):
        self.db.save_products(self._sample_products())
        fs_products = self.db.get_products_by_source("fakestore")
        self.assertEqual(len(fs_products), 1)


# ─── Test Analyzer ────────────────────────────────────────────

class TestAnalyzer(unittest.TestCase):
    """Test analytics engine."""

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.db = Database(db_path=self.tmp.name)
        self.analyzer = Analyzer(self.db)
        # Seed data
        self.db.save_products([
            BaseScraper.normalize_product("A", 10.0, "Cat1", "fakestore", rating=4.0),
            BaseScraper.normalize_product("B", 20.0, "Cat2", "dummyjson", rating=3.0),
            BaseScraper.normalize_product("C", 30.0, "Cat1", "books", rating=5.0),
        ])

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_summary(self):
        s = self.analyzer.get_summary()
        self.assertEqual(s["total"], 3)
        self.assertAlmostEqual(s["avg_price"], 20.0)
        self.assertEqual(s["min_price"], 10.0)
        self.assertEqual(s["max_price"], 30.0)

    def test_source_stats(self):
        stats = self.analyzer.get_source_stats()
        self.assertEqual(len(stats), 3)

    def test_category_stats(self):
        cats = self.analyzer.get_category_stats()
        self.assertGreater(len(cats), 0)

    def test_chart_data(self):
        data = self.analyzer.get_price_comparison_chart_data()
        self.assertIn("labels", data)
        self.assertIn("avg_prices", data)
        self.assertEqual(len(data["labels"]), 3)


# ─── Test Exporter ────────────────────────────────────────────

class TestExporter(unittest.TestCase):
    """Test file export functionality."""

    def setUp(self):
        self.exporter = Exporter()
        self.products = [
            {"title": "Product A", "price": 10.0, "category": "Cat1",
             "source": "fakestore", "rating": 4.0, "in_stock": True},
            {"title": "Product B", "price": 20.0, "category": "Cat2",
             "source": "dummyjson", "rating": 3.0, "in_stock": False},
        ]

    def test_export_csv(self):
        path = self.exporter.export_csv(self.products)
        self.assertTrue(path.endswith(".csv"))
        self.assertTrue(os.path.exists(path))
        os.unlink(path)

    def test_export_excel(self):
        path = self.exporter.export_excel(self.products)
        self.assertTrue(path.endswith(".xlsx"))
        self.assertTrue(os.path.exists(path))
        os.unlink(path)

    def test_export_json(self):
        path = self.exporter.export_json(self.products)
        self.assertTrue(path.endswith(".json"))
        self.assertTrue(os.path.exists(path))
        # Verify JSON structure
        with open(path) as f:
            data = json.load(f)
        self.assertIn("metadata", data)
        self.assertEqual(data["metadata"]["total_products"], 2)
        os.unlink(path)

    def test_export_empty(self):
        path = self.exporter.export_csv([])
        self.assertEqual(path, "")


if __name__ == "__main__":
    unittest.main()
