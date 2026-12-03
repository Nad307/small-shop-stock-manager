"""main.py - CLI menu for the Small Shop Stock Manager."""
import os
from datetime import datetime
import security
import storage
from models import Product

DATA_FILE = "shop.json"


def ask_int(prompt):
    """Read a whole number from user input, raising ValueError on invalid text."""
    try:
        return int(input(prompt).strip())
    except ValueError:
        raise ValueError("Value must be a whole number")


def setup_if_needed():
    """Prompt administrator to create a password on very first launch."""
    if not os.path.exists(security.ADMIN_FILE):
        print("=== First-Time Setup: Create Administrator Password ===")
        while True:
            try:
                pwd = input("New admin password (min 8 chars, at least 1 digit): ")
                security.set_admin_password(pwd)
                security.log_event("admin password initialized")
                print("Administrator password saved.\n")
                break
            except ValueError as err:
                print("Error:", err)


def login():
    """Authenticate administrator with up to 3 attempts."""
    if not security.verify_log_integrity():
        print("WARNING: Audit log was modified outside the program!")
        security.log_event("WARNING: audit log integrity check failed")

    for _ in range(3):
        if security.check_password(input("Administrator password: ")):
            security.log_event("login success")
            return True
        print("Access denied")
        security.log_event("login failure")
    print("Too many failed attempts. Access locked.")
    security.log_event("WARNING: account locked after 3 failed login attempts")
    return False


def show_inventory(shop):
    """Display full product table, stock levels, and low-stock alerts."""
    print(f"\n--- {shop.name} : Inventory ---")
    if not shop.products:
        print("No products registered yet.")
        return
    print(f"{'Code':<8}{'Product':<20}{'Price':>10}{'Stock':>8}{'Min':>8}  Status")
    print("-" * 62)
    for product in shop.products.values():
        print(product)
    print("-" * 62)
    print(f"Total stock value: {shop.total_stock_value():,} BIF")
    low = shop.low_stock_products()
    if low:
        names = ", ".join(f"{p.name} ({p.quantity})" for p in low)
        print(f"LOW-STOCK ALERT: {names}")


def show_daily_report(shop, target_date=None):
    """Display sales transactions and total revenue for a given day (default: today)."""
    target_date = target_date or datetime.now().strftime("%Y-%m-%d")
    day_sales = shop.sales_for_date(target_date)
    print(f"\n--- {shop.name} : Daily Sales Report ({target_date}) ---")
    if not day_sales:
        print("No sales recorded for this date.")
        return
    print(f"{'Time':<10}{'Code':<8}{'Product':<18}{'Qty':>5}{'Unit':>10}{'Total':>12}")
    print("-" * 63)
    for s in day_sales:
        print(
            f"{s['time']:<10}{s['code']:<8}{s['name']:<18}"
            f"{s['quantity']:>5}{s['unit_price']:>10,}{s['total']:>12,}"
        )
    print("-" * 63)
    print(f"Transactions: {len(day_sales)} | Daily Revenue: {shop.daily_revenue(target_date):,} BIF")


def main():
    setup_if_needed()
    if not login():
        return

    shop = storage.load(DATA_FILE)
    while True:
        print(
            "\n1 Add product | 2 Restock | 3 Record sale | 4 Inventory & Alerts | "
            "5 Daily report | 6 Export CSV | 7 Remove product | 0 Exit"
        )
        choice = input("Choice: ").strip()
        if choice == "0":
            break
        try:
            if choice == "1":
                code = input("Product code (e.g. P001): ")
                name = input("Product name: ")
                price = ask_int("Unit price (BIF): ")
                qty = ask_int("Initial stock quantity: ")
                min_s = ask_int("Low-stock alert threshold: ")
                shop.add_product(Product(code, name, price, qty, min_s))
                security.log_event(f"product added: {code.strip().upper()}")
                print("Product added.")
            elif choice == "2":
                code = input("Product code: ")
                qty = ask_int("Quantity to add: ")
                product = shop.find(code)
                product.restock(qty)
                security.log_event(f"restocked {product.code} (+{qty})")
                print(f"New stock for {product.name}: {product.quantity}")
            elif choice == "3":
                code = input("Product code: ")
                qty = ask_int("Quantity sold: ")
                sale = shop.record_sale(code, qty)
                product = shop.find(code)
                security.log_event(f"sale recorded: {sale['code']} x{qty} = {sale['total']} BIF")
                print(f"Sale recorded: {sale['total']:,} BIF")
                if product.is_low_stock():
                    print(f"ALERT: {product.name} stock is low ({product.quantity} left)!")
            elif choice == "4":
                show_inventory(shop)
            elif choice == "5":
                date_in = input("Date YYYY-MM-DD (leave blank for today): ").strip()
                show_daily_report(shop, date_in if date_in else None)
            elif choice == "6":
                storage.export_stock_csv(shop)
                security.log_event("inventory exported to stock_report.csv")
                print("Inventory exported to stock_report.csv")
            elif choice == "7":
                code = input("Product code to remove: ")
                shop.remove_product(code)
                security.log_event(f"product removed: {code.strip().upper()}")
                print("Product removed.")
            else:
                print("Unknown option")
        except ValueError as error:
            print("Error:", error)
            security.log_event("rejected: " + str(error))
        storage.save(shop, DATA_FILE)

    security.log_event("logout")
    security.save_log_hash()
    print("Goodbye")


if __name__ == "__main__":
    main()
