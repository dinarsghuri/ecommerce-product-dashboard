"""
E-Commerce Product Dashboard — Flask Web Application.
Scrape, compare, and visualize product data from multiple sources.
"""

import os
import sys
import json
import logging

from flask import Flask, render_template, jsonify, send_file, request

from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG, OUTPUT_DIR, SOURCES
from data.database import Database
from data.analyzer import Analyzer
from export.exporter import Exporter
from scrapers.fakestore_scraper import FakeStoreScraper
from scrapers.dummyjson_scraper import DummyJSONScraper
from scrapers.books_scraper import BooksScraper


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
db = Database()
analyzer = Analyzer(db)
exporter = Exporter()


# ─── Web Routes ──────────────────────────────────────────────

@app.route("/")
def dashboard():
    """Render the main dashboard page."""
    products = db.get_all_products()
    summary = analyzer.get_summary()
    source_stats = analyzer.get_source_stats()

    return render_template(
        "dashboard.html",
        products=products,
        summary=summary,
        source_stats=source_stats,
        sources_config=SOURCES,
        product_count=len(products),
    )


# ─── API Routes ──────────────────────────────────────────────

@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    """Trigger scraping from all sources."""
    try:
        all_products = []
        results = {}

        # Scrape FakeStore
        try:
            fs = FakeStoreScraper()
            fs_products = fs.scrape()
            all_products.extend(fs_products)
            results["fakestore"] = {"count": len(fs_products), "status": "success", **fs.get_stats()}
        except Exception as e:
            results["fakestore"] = {"count": 0, "status": f"error: {e}"}
            logger.error(f"FakeStore scrape failed: {e}")

        # Scrape DummyJSON
        try:
            dj = DummyJSONScraper()
            dj_products = dj.scrape()
            all_products.extend(dj_products)
            results["dummyjson"] = {"count": len(dj_products), "status": "success", **dj.get_stats()}
        except Exception as e:
            results["dummyjson"] = {"count": 0, "status": f"error: {e}"}
            logger.error(f"DummyJSON scrape failed: {e}")

        # Scrape Books
        try:
            bk = BooksScraper()
            bk_products = bk.scrape(max_pages=3)
            all_products.extend(bk_products)
            results["books"] = {"count": len(bk_products), "status": "success", **bk.get_stats()}
        except Exception as e:
            results["books"] = {"count": 0, "status": f"error: {e}"}
            logger.error(f"Books scrape failed: {e}")

        # Save to database
        save_stats = db.save_products(all_products)

        return jsonify({
            "success": True,
            "total_scraped": len(all_products),
            "sources": results,
            "save_stats": save_stats,
        })

    except Exception as e:
        logger.exception(f"Scrape failed: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/products")
def api_products():
    """Get all products as JSON."""
    source = request.args.get("source")
    if source:
        products = db.get_products_by_source(source)
    else:
        products = db.get_all_products()
    return jsonify(products)


@app.route("/api/stats")
def api_stats():
    """Get analytics data for charts."""
    return jsonify({
        "summary": analyzer.get_summary(),
        "source_stats": analyzer.get_source_stats(),
        "category_stats": analyzer.get_category_stats(),
        "price_distribution": analyzer.get_price_distribution(),
        "price_comparison": analyzer.get_price_comparison_chart_data(),
        "category_chart": analyzer.get_category_chart_data(),
        "top_rated": analyzer.get_top_rated(5),
        "cheapest": analyzer.get_cheapest(5),
    })


@app.route("/api/export/<fmt>")
def api_export(fmt):
    """Export data and return the file."""
    products = db.get_all_products()
    if not products:
        return jsonify({"error": "No data to export"}), 404

    if fmt == "csv":
        filepath = exporter.export_csv(products)
    elif fmt == "excel":
        filepath = exporter.export_excel(products)
    elif fmt == "json":
        filepath = exporter.export_json(products)
    else:
        return jsonify({"error": "Invalid format"}), 400

    if filepath and os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({"error": "Export failed"}), 500


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("\n[INFO] Starting E-Commerce Product Dashboard")
    print(f"   Open: http://{FLASK_HOST}:{FLASK_PORT}\n")
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
