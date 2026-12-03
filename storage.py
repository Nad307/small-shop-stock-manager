"""storage.py - JSON persistence and CSV export for the Small Shop Stock Manager."""
import csv
import json
import os
from models import Product, Shop


def save(shop, filename="shop.json"):
    """Save shop inventory and sales history to a JSON file."""
    data = {
        "name": shop.name,
        "products": [p.to_dict() for p in shop.products.values()],
        "sales": shop.sales,
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load(filename="shop.json", default_name="Boutique Olivia"):
    """Load shop data from JSON, or create a new empty shop if file is missing."""
    if not os.path.exists(filename):
        return Shop(default_name)
    with open(filename, encoding="utf-8") as f:
        data = json.load(f)
    shop = Shop(data.get("name", default_name))
    for item in data.get("products", []):
        shop.add_product(Product.from_dict(item))
    shop.sales = data.get("sales", [])
    return shop


def export_stock_csv(shop, filename="stock_report.csv"):
    """Export current stock inventory to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "name", "price", "quantity", "min_stock", "stock_value", "low_stock"])
        for p in shop.products.values():
            writer.writerow([
                p.code,
                p.name,
                p.price,
                p.quantity,
                p.min_stock,
                p.stock_value(),
                "YES" if p.is_low_stock() else "NO",
            ])
