"""
Exporter — Export products to CSV, Excel, and JSON.
"""

import os
import json
import logging
from datetime import datetime

import pandas as pd

from config import OUTPUT_DIR


logger = logging.getLogger(__name__)


class Exporter:
    """Export products to CSV, styled Excel, and JSON."""

    def __init__(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def _get_filename(self, extension: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(OUTPUT_DIR, f"products_{timestamp}.{extension}")

    def export_csv(self, products: list[dict]) -> str:
        """Export to CSV file."""
        if not products:
            return ""
        filepath = self._get_filename("csv")
        df = pd.DataFrame(products)
        df.to_csv(filepath, index=False, encoding="utf-8-sig")
        logger.info(f"Exported {len(products)} products to {filepath}")
        return filepath

    def export_excel(self, products: list[dict]) -> str:
        """Export to professionally styled Excel."""
        if not products:
            return ""
        filepath = self._get_filename("xlsx")
        df = pd.DataFrame(products)

        # Select and rename columns for clarity
        columns = {
            "title": "Product Title",
            "price": "Price ($)",
            "category": "Category",
            "source": "Source",
            "rating": "Rating",
            "in_stock": "In Stock",
        }
        export_df = df[[c for c in columns if c in df.columns]].rename(columns=columns)

        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            export_df.to_excel(writer, index=False, sheet_name="Products")
            ws = writer.sheets["Products"]

            # Style header
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
            thin_border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin"),
            )

            for col_num, col in enumerate(ws.iter_cols(1, ws.max_column), 1):
                cell = col[0]
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center")
                cell.border = thin_border

                # Auto-width
                max_len = max(len(str(c.value or "")) for c in col)
                ws.column_dimensions[cell.column_letter].width = min(max_len + 4, 50)

            # Style data rows
            for row in ws.iter_rows(2, ws.max_row, 1, ws.max_column):
                for cell in row:
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="center", vertical="center")

        logger.info(f"Exported {len(products)} products to {filepath}")
        return filepath

    def export_json(self, products: list[dict]) -> str:
        """Export to JSON file."""
        if not products:
            return ""
        filepath = self._get_filename("json")

        export_data = {
            "metadata": {
                "exported_at": datetime.now().isoformat(),
                "total_products": len(products),
                "sources": list(set(p["source"] for p in products)),
            },
            "products": products,
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported {len(products)} products to {filepath}")
        return filepath

    def export_all(self, products: list[dict]) -> dict:
        """Export to all formats."""
        return {
            "csv": self.export_csv(products),
            "excel": self.export_excel(products),
            "json": self.export_json(products),
        }
