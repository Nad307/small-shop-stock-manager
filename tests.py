"""tests.py - automated unit tests for the Small Shop Stock Manager."""
import os
import tempfile
import security
import storage
from models import Product, Shop


def test_add_product_and_stock_value():
    shop = Shop("Test Boutique")
    p = Product("p001", "rice 5kg", 15000, quantity=10, min_stock=3)
    shop.add_product(p)
    assert p.code == "P001"
    assert p.name == "Rice 5Kg"
    assert shop.total_stock_value() == 150000


def test_duplicate_product_code_refused():
    shop = Shop("Test Boutique")
    shop.add_product(Product("P001", "Sugar", 4000, 10))
    try:
        shop.add_product(Product("p001", "Salt", 1000, 5))
    except ValueError:
        return
    raise AssertionError("Duplicate product code was accepted")


def test_sale_updates_stock_and_revenue():
    shop = Shop("Test Boutique")
    shop.add_product(Product("P002", "Cooking Oil", 12000, quantity=8, min_stock=3))
    sale = shop.record_sale("P002", 3, sale_date="2026-12-02")
    assert sale["total"] == 36000
    assert shop.find("P002").quantity == 5
    assert shop.daily_revenue("2026-12-02") == 36000


def test_overselling_refused():
    shop = Shop("Test Boutique")
    shop.add_product(Product("P003", "Soap", 2500, quantity=4))
    try:
        shop.record_sale("P003", 5)
    except ValueError:
        return
    raise AssertionError("Sale exceeding available stock was accepted")


def test_negative_or_zero_values_refused():
    for bad_price in [0, -500]:
        try:
            Product("P004", "Bread", bad_price, 5)
            raise AssertionError("Non-positive price accepted")
        except ValueError:
            pass

    p = Product("P004", "Bread", 2000, 5)
    for bad_qty in [0, -2]:
        try:
            p.restock(bad_qty)
            raise AssertionError("Non-positive restock accepted")
        except ValueError:
            pass


def test_low_stock_alert():
    shop = Shop("Test Boutique")
    shop.add_product(Product("P005", "Milk", 3500, quantity=6, min_stock=4))
    assert len(shop.low_stock_products()) == 0
    shop.record_sale("P005", 2)
    low = shop.low_stock_products()
    assert len(low) == 1 and low[0].code == "P005"


def test_json_persistence_roundtrip():
    shop = Shop("Kigali Stall")
    shop.add_product(Product("P010", "Coffee", 8000, quantity=12, min_stock=4))
    shop.record_sale("P010", 2, sale_date="2026-12-02")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
        tmp_path = tmp.name
    try:
        storage.save(shop, tmp_path)
        reloaded = storage.load(tmp_path)
        assert reloaded.name == "Kigali Stall"
        assert reloaded.find("P010").quantity == 10
        assert reloaded.daily_revenue("2026-12-02") == 16000
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_password_hashing_and_tamper_detection():
    with tempfile.TemporaryDirectory() as tmpdir:
        admin_f = os.path.join(tmpdir, "admin.json")
        log_f = os.path.join(tmpdir, "audit.log")
        hash_f = os.path.join(tmpdir, "audit.sha256")

        security.set_admin_password("Boutique2026", admin_file=admin_f)
        assert security.check_password("Boutique2026", admin_file=admin_f) is True
        assert security.check_password("WrongPass1", admin_file=admin_f) is False

        security.log_event("login success", log_file=log_f)
        security.save_log_hash(log_file=log_f, hash_file=hash_f)
        assert security.verify_log_integrity(log_file=log_f, hash_file=hash_f) is True

        with open(log_f, "a", encoding="utf-8") as f:
            f.write("tampered line\n")
        assert security.verify_log_integrity(log_file=log_f, hash_file=hash_f) is False


ALL_TESTS = [
    test_add_product_and_stock_value,
    test_duplicate_product_code_refused,
    test_sale_updates_stock_and_revenue,
    test_overselling_refused,
    test_negative_or_zero_values_refused,
    test_low_stock_alert,
    test_json_persistence_roundtrip,
    test_password_hashing_and_tamper_detection,
]


if __name__ == "__main__":
    for test in ALL_TESTS:
        test()
        print("PASSED:", test.__name__)
    print(f"\nAll {len(ALL_TESTS)} tests passed successfully!")
