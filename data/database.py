"""
Database — SQLite storage for products and price history.
"""

import os
import sqlite3
import logging
from datetime import datetime

from config import DB_PATH


logger = logging.getLogger(__name__)


class Database:
    """SQLite database for storing products and tracking price history."""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or DB_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create tables if they don't exist."""
        conn = self._get_conn()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    price REAL NOT NULL,
                    category TEXT DEFAULT 'Uncategorized',
                    source TEXT NOT NULL,
                    rating REAL DEFAULT 0.0,
                    image TEXT DEFAULT '',
                    description TEXT DEFAULT '',
                    in_stock INTEGER DEFAULT 1,
                    brand TEXT DEFAULT '',
                    source_id TEXT DEFAULT '',
                    first_seen TEXT NOT NULL,
                    last_updated TEXT NOT NULL,
                    UNIQUE(title, source)
                );

                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    price REAL NOT NULL,
                    recorded_at TEXT NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products(id)
                );

                CREATE INDEX IF NOT EXISTS idx_products_source ON products(source);
                CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
                CREATE INDEX IF NOT EXISTS idx_price_history_product ON price_history(product_id);
            """)
            conn.commit()
            logger.info("Database initialized successfully.")
        finally:
            conn.close()

    def save_products(self, products: list[dict]) -> dict:
        """Save products to database. Returns stats about the operation."""
        stats = {"new": 0, "updated": 0, "price_changes": 0, "total": len(products)}
        now = datetime.now().isoformat()
        conn = self._get_conn()

        try:
            for product in products:
                cursor = conn.execute(
                    "SELECT id, price FROM products WHERE title = ? AND source = ?",
                    (product["title"], product["source"]),
                )
                existing = cursor.fetchone()

                if existing:
                    # Update existing product
                    old_price = existing["price"]
                    new_price = product["price"]

                    conn.execute(
                        """UPDATE products SET
                            price = ?, category = ?, rating = ?, image = ?,
                            description = ?, in_stock = ?, last_updated = ?
                        WHERE id = ?""",
                        (
                            new_price, product["category"], product["rating"],
                            product["image"], product.get("description", ""),
                            int(product["in_stock"]), now, existing["id"],
                        ),
                    )
                    stats["updated"] += 1

                    # Track price change
                    if abs(old_price - new_price) > 0.01:
                        conn.execute(
                            "INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)",
                            (existing["id"], new_price, now),
                        )
                        stats["price_changes"] += 1
                else:
                    # Insert new product
                    cursor = conn.execute(
                        """INSERT INTO products
                            (title, price, category, source, rating, image, description,
                             in_stock, brand, source_id, first_seen, last_updated)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            product["title"], product["price"], product["category"],
                            product["source"], product["rating"], product["image"],
                            product.get("description", ""), int(product["in_stock"]),
                            product.get("brand", ""), product.get("source_id", ""),
                            now, now,
                        ),
                    )
                    # Record initial price
                    conn.execute(
                        "INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)",
                        (cursor.lastrowid, product["price"], now),
                    )
                    stats["new"] += 1

            conn.commit()
            logger.info(f"Saved {stats['total']} products: {stats['new']} new, {stats['updated']} updated.")
        finally:
            conn.close()

        return stats

    def get_all_products(self) -> list[dict]:
        """Retrieve all products."""
        conn = self._get_conn()
        try:
            rows = conn.execute(
                "SELECT * FROM products ORDER BY source, category, title"
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_products_by_source(self, source: str) -> list[dict]:
        """Retrieve products from a specific source."""
        conn = self._get_conn()
        try:
            rows = conn.execute(
                "SELECT * FROM products WHERE source = ? ORDER BY category, title",
                (source,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_price_history(self, product_id: int) -> list[dict]:
        """Get price history for a product."""
        conn = self._get_conn()
        try:
            rows = conn.execute(
                "SELECT * FROM price_history WHERE product_id = ? ORDER BY recorded_at",
                (product_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_product_count(self) -> int:
        """Get total product count."""
        conn = self._get_conn()
        try:
            return conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        finally:
            conn.close()

    def clear_all(self):
        """Clear all data (for testing)."""
        conn = self._get_conn()
        try:
            conn.execute("DELETE FROM price_history")
            conn.execute("DELETE FROM products")
            conn.commit()
        finally:
            conn.close()
