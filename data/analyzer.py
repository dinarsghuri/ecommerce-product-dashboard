"""
Analyzer — Analytics engine for cross-source product comparison.
"""

import logging

from data.database import Database


logger = logging.getLogger(__name__)


class Analyzer:
    """Analytics engine for product data."""

    def __init__(self, db: Database = None):
        self.db = db or Database()

    def get_summary(self) -> dict:
        """Get overall summary statistics."""
        conn = self.db._get_conn()
        try:
            row = conn.execute("""
                SELECT
                    COUNT(*) as total,
                    ROUND(AVG(price), 2) as avg_price,
                    MIN(price) as min_price,
                    MAX(price) as max_price,
                    SUM(CASE WHEN in_stock = 1 THEN 1 ELSE 0 END) as in_stock,
                    COUNT(DISTINCT category) as categories,
                    COUNT(DISTINCT source) as sources
                FROM products
            """).fetchone()
            return dict(row) if row else {}
        finally:
            conn.close()

    def get_source_stats(self) -> list[dict]:
        """Get statistics per source."""
        conn = self.db._get_conn()
        try:
            rows = conn.execute("""
                SELECT
                    source,
                    COUNT(*) as count,
                    ROUND(AVG(price), 2) as avg_price,
                    MIN(price) as min_price,
                    MAX(price) as max_price,
                    ROUND(AVG(rating), 1) as avg_rating
                FROM products
                GROUP BY source
                ORDER BY count DESC
            """).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_category_stats(self) -> list[dict]:
        """Get statistics per category."""
        conn = self.db._get_conn()
        try:
            rows = conn.execute("""
                SELECT
                    category,
                    COUNT(*) as count,
                    ROUND(AVG(price), 2) as avg_price,
                    GROUP_CONCAT(DISTINCT source) as sources
                FROM products
                GROUP BY category
                ORDER BY count DESC
                LIMIT 20
            """).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_price_distribution(self) -> list[dict]:
        """Get price distribution in ranges."""
        conn = self.db._get_conn()
        try:
            rows = conn.execute("""
                SELECT
                    CASE
                        WHEN price < 10 THEN '$0-10'
                        WHEN price < 25 THEN '$10-25'
                        WHEN price < 50 THEN '$25-50'
                        WHEN price < 100 THEN '$50-100'
                        ELSE '$100+'
                    END as price_range,
                    COUNT(*) as count,
                    source
                FROM products
                GROUP BY price_range, source
                ORDER BY MIN(price)
            """).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_top_rated(self, limit: int = 10) -> list[dict]:
        """Get top rated products across all sources."""
        conn = self.db._get_conn()
        try:
            rows = conn.execute("""
                SELECT title, price, rating, category, source, image
                FROM products
                WHERE rating > 0
                ORDER BY rating DESC, price ASC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_cheapest(self, limit: int = 10) -> list[dict]:
        """Get cheapest products."""
        conn = self.db._get_conn()
        try:
            rows = conn.execute("""
                SELECT title, price, rating, category, source, image
                FROM products
                ORDER BY price ASC
                LIMIT ?
            """, (limit,)).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def get_price_comparison_chart_data(self) -> dict:
        """Get data formatted for Chart.js price comparison."""
        source_stats = self.get_source_stats()
        return {
            "labels": [s["source"] for s in source_stats],
            "avg_prices": [s["avg_price"] for s in source_stats],
            "min_prices": [s["min_price"] for s in source_stats],
            "max_prices": [s["max_price"] for s in source_stats],
            "counts": [s["count"] for s in source_stats],
        }

    def get_category_chart_data(self) -> dict:
        """Get data formatted for Chart.js category chart."""
        cat_stats = self.get_category_stats()
        return {
            "labels": [c["category"] for c in cat_stats[:10]],
            "counts": [c["count"] for c in cat_stats[:10]],
            "avg_prices": [c["avg_price"] for c in cat_stats[:10]],
        }
