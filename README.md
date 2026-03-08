# E-Commerce Multi-Site Product Scraper & Dashboard

A professional Python-based multi-source web scraping tool with a real-time web dashboard. Scrapes products from **3 different data sources**, compares prices, provides analytics, and exports clean reports.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-green?style=flat-square&logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)

---

## Features

| Feature | Description |
|---------|-------------|
| **Multi-Source Scraping** | Collects data from 3 sources: FakeStore API, DummyJSON API, and Books to Scrape |
| **API Integration** | REST API consumption with pagination, error handling, and rate limiting |
| **HTML Scraping** | BeautifulSoup-based scraping with pagination for static websites |
| **Web Dashboard** | Interactive Flask dashboard with Chart.js visualizations |
| **Price Comparison** | Cross-source price analytics and comparison charts |
| **Multi-Format Export** | Export to CSV, styled Excel, and JSON |
| **Robust Architecture** | Abstract base scraper, retries, User-Agent rotation, logging |
| **20 Unit Tests** | Comprehensive test suite with mocked HTTP responses |
| **Premium Dark UI** | Glassmorphism design with animations and responsive layout |

---

## Tech Stack

- **Python 3.10+** — Core language
- **Flask** — Web framework for the dashboard
- **BeautifulSoup4** + **lxml** — HTML parsing
- **Requests** — HTTP client with session management
- **Pandas** — Data manipulation & export
- **OpenPyXL** — Professional Excel formatting
- **Chart.js** — Interactive charts and visualizations
- **SQLite3** — Database for products and price history
- **Pytest** — Testing framework

---

## Project Structure

```
ecommerce-product-dashboard/
├── app.py                       # Flask web application
├── config.py                    # Configuration & API endpoints
├── requirements.txt             # Python dependencies
├── scrapers/
│   ├── base_scraper.py          # Abstract base scraper (retries, rate limiting)
│   ├── fakestore_scraper.py     # FakeStore API scraper
│   ├── dummyjson_scraper.py     # DummyJSON API scraper
│   └── books_scraper.py         # Books.toscrape.com HTML scraper
├── data/
│   ├── database.py              # SQLite storage & price tracking
│   └── analyzer.py              # Analytics & chart data engine
├── export/
│   └── exporter.py              # CSV, Excel, JSON export
├── templates/
│   └── dashboard.html           # Dashboard template
├── static/
│   ├── style.css                # Premium dark theme
│   └── app.js                   # Chart.js & interactivity
├── tests/
│   └── test_scrapers.py         # 20 unit tests
├── output/                      # Exported files
└── .gitignore
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ecommerce-product-dashboard.git
cd ecommerce-product-dashboard

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Start the Dashboard
```bash
python app.py
```
Open your browser at **http://127.0.0.1:5000**

### Dashboard Features
1. **Click "Scrape All Sources"** — Fetches products from all 3 data sources
2. **View Charts** — Price comparison bar chart and category doughnut chart
3. **Filter Products** — Filter by source or search by product name
4. **Export Data** — Download as CSV, Excel, or JSON

### Data Sources

| Source | Type | Products |
|--------|------|----------|
| **FakeStore** | REST API | ~20 products (clothing, electronics, jewelry) |
| **DummyJSON** | REST API | ~100 products (phones, laptops, groceries...) |
| **Books to Scrape** | HTML Scraping | ~60 books (fiction, non-fiction, poetry...) |

---

## Dashboard Preview

The dashboard features:
- **Summary cards** with total products, average price, sources, and categories
- **Source badges** showing product count per source
- **Price comparison chart** (bar chart by source)
- **Category breakdown** (doughnut chart)
- **Source performance table** with min/max/avg prices
- **Filterable products table** with source tags and stock indicators

---

## Running Tests

```bash
python -m pytest tests/ -v
```

---

## Configuration

Edit `config.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `REQUEST_DELAY` | 1.0s | Delay between requests |
| `MAX_RETRIES` | 3 | Max retry attempts |
| `TIMEOUT` | 15s | Request timeout |
| `USER_AGENTS` | 4 agents | User-Agent rotation list |
| `FLASK_PORT` | 5000 | Dashboard port |

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard page |
| `/api/scrape` | POST | Trigger scraping from all sources |
| `/api/products` | GET | Get all products (JSON) |
| `/api/products?source=fakestore` | GET | Filter by source |
| `/api/stats` | GET | Analytics data for charts |
| `/api/export/<format>` | GET | Download CSV/Excel/JSON |

---

## License

This project is licensed under the MIT License.

---

## Author

**DINAR S.** — Python Developer | Web Scraping & Automation Specialist

- [Upwork Profile](https://www.upwork.com/)
- [GitHub](https://github.com/yourusername)
