"""models.py - business rules and data classes for the Small Shop Stock Manager."""
from datetime import datetime


class Product:
    """Represents a product in the shop inventory."""

    def __init__(self, code, name, price, quantity=0, min_stock=5):
        code = code.strip().upper()
        name = name.strip()
        if not code:
            raise ValueError("Product code is required")
        if not name:
            raise ValueError("Product name is required")
        if price <= 0:
            raise ValueError("Unit price must be positive")
        if quantity < 0:
            raise ValueError("Initial stock cannot be negative")
        if min_stock < 0:
            raise ValueError("Minimum stock threshold cannot be negative")

        self.code = code
        self.name = name.title()
        self.price = price
        self.quantity = quantity
        self.min_stock = min_stock

    def restock(self, amount):
        """Increase stock quantity by a positive amount."""
        if amount <= 0:
            raise ValueError("Restock quantity must be positive")
        self.quantity += amount

    def sell(self, amount):
        """Decrease stock quantity and return total sale revenue."""
        if amount <= 0:
            raise ValueError("Sale quantity must be positive")
        if amount > self.quantity:
            raise ValueError(f"Insufficient stock (available: {self.quantity})")
        self.quantity -= amount
        return amount * self.price

    def is_low_stock(self):
        """Return True if stock is at or below the low-stock alert threshold."""
        return self.quantity <= self.min_stock

    def stock_value(self):
        """Return total monetary value of current stock for this product."""
        return self.quantity * self.price

    def to_dict(self):
        return {
            "code": self.code,
            "name": self.name,
            "price": self.price,
            "quantity": self.quantity,
            "min_stock": self.min_stock,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            code=data["code"],
            name=data["name"],
            price=data["price"],
            quantity=data["quantity"],
            min_stock=data.get("min_stock", 5),
        )

    def __str__(self):
        status = "LOW!" if self.is_low_stock() else "OK"
        return (
            f"{self.code:<8}{self.name:<20}{self.price:>10,}"
            f"{self.quantity:>8}{self.min_stock:>8}  {status}"
        )


class Shop:
    """Manages products, sales transactions, and daily reporting for a small shop."""

    def __init__(self, name="Boutique Olivia"):
        self.name = name
        self.products = {}      # product code -> Product
        self.sales = []         # list of sale transaction dicts

    def add_product(self, product):
        if product.code in self.products:
            raise ValueError(f"Product with code {product.code} already exists")
        self.products[product.code] = product

    def find(self, code):
        code = code.strip().upper()
        try:
            return self.products[code]
        except KeyError:
            raise ValueError(f"No product found with code {code}")

    def remove_product(self, code):
        product = self.find(code)
        if product.quantity > 0:
            raise ValueError("Cannot remove a product that still has stock remaining")
        del self.products[product.code]

    def record_sale(self, code, amount, sale_date=None):
        product = self.find(code)
        revenue = product.sell(amount)
        date_str = sale_date or datetime.now().strftime("%Y-%m-%d")
        time_str = datetime.now().strftime("%H:%M:%S")
        sale_record = {
            "date": date_str,
            "time": time_str,
            "code": product.code,
            "name": product.name,
            "quantity": amount,
            "unit_price": product.price,
            "total": revenue,
        }
        self.sales.append(sale_record)
        return sale_record

    def low_stock_products(self):
        return [p for p in self.products.values() if p.is_low_stock()]

    def total_stock_value(self):
        return sum(p.stock_value() for p in self.products.values())

    def sales_for_date(self, target_date=None):
        target_date = target_date or datetime.now().strftime("%Y-%m-%d")
        return [s for s in self.sales if s["date"] == target_date]

    def daily_revenue(self, target_date=None):
        return sum(s["total"] for s in self.sales_for_date(target_date))
