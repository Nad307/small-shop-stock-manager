# Small Shop Stock Manager

A modular, secure command-line inventory and daily sales management system built in Python for a market stall or small boutique (**CETU3-BCS 3203: Python Programming — Module 12 Mini Project**).

---

## Features & Business Rules

1. **Administrator Authentication (`R6`)**: Protected by a salted **PBKDF2-HMAC-SHA256** password hash (`100,000` iterations). Password requires at least 8 characters and 1 digit, with automatic lockout after 3 failed login attempts.
2. **Product Management (`R1`, `R4`)**: Register products with a unique code, name, positive unit price, initial stock, and low-stock threshold.
3. **Stock & Sales Operations (`R2`, `R3`)**: Restock products and record customer sales while preventing negative quantities or overselling beyond available stock.
4. **Low-Stock Alerts**: Automatically flags products whose stock falls to or below their minimum threshold.
5. **Daily Sales Report & CSV Export**: View itemized sales and total revenue for any date (`YYYY-MM-DD`) and export current stock to `stock_report.csv`.
6. **JSON Persistence (`R5`)**: Automatically saves all products and sales history to `shop.json` after every operation.
7. **Audit Logging & Integrity Check (`R7`)**: Logs every login, action, and rejected input with timestamps to `audit.log` and verifies log integrity via SHA-256 (`audit.sha256`).
8. **Input Validation & Resilience**: All user inputs are validated so invalid entries never crash the application.

---

## Project Architecture

```text
small_shop_stock_manager/
├── models.py       # Product and Shop classes with all business rules
├── storage.py      # JSON persistence (shop.json) and CSV export
├── security.py     # Salted PBKDF2 password hashing, audit logging, SHA-256 log check
├── main.py         # Interactive CLI menu and error handling
├── tests.py        # 8 automated unit tests covering normal, boundary, and error cases
├── .gitignore      # Prevents committing sensitive files (admin.json, audit.log, shop.json)
└── README.md       # Project documentation
```

---

## How to Run

### 1. Run the automated tests
```bash
python tests.py
```

### 2. Start the application
```bash
python main.py
```
On first launch, you will be prompted to set an administrator password (minimum 8 characters, including at least 1 digit).

---

## Example Session

```text
=== First-Time Setup: Create Administrator Password ===
New admin password (min 8 chars, at least 1 digit): Boutique2026
Administrator password saved.

Administrator password: Boutique2026

1 Add product | 2 Restock | 3 Record sale | 4 Inventory & Alerts | 5 Daily report | 6 Export CSV | 7 Remove product | 0 Exit
Choice: 1
Product code (e.g. P001): P001
Product name: Rice 5kg
Unit price (BIF): 15000
Initial stock quantity: 10
Low-stock alert threshold: 3
Product added.

Choice: 3
Product code: P001
Quantity sold: 8
Sale recorded: 120,000 BIF
ALERT: Rice 5Kg stock is low (2 left)!
```
