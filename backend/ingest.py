import sqlite3
import os

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
  customer_id TEXT PRIMARY KEY,
  name TEXT, region TEXT, country TEXT
);

CREATE TABLE IF NOT EXISTS products (
  material_id TEXT PRIMARY KEY,
  description TEXT, category TEXT, unit TEXT
);

CREATE TABLE IF NOT EXISTS sales_orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT REFERENCES customers,
  order_date TEXT, status TEXT, total_amount REAL
);

CREATE TABLE IF NOT EXISTS order_items (
  item_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  material_id TEXT REFERENCES products,
  quantity REAL, unit_price REAL, net_amount REAL
);

CREATE TABLE IF NOT EXISTS deliveries (
  delivery_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  delivery_date TEXT, plant TEXT, status TEXT
);

CREATE TABLE IF NOT EXISTS invoices (
  invoice_id TEXT PRIMARY KEY,
  order_id TEXT REFERENCES sales_orders,
  delivery_id TEXT REFERENCES deliveries,
  invoice_date TEXT, amount REAL, status TEXT
);

CREATE TABLE IF NOT EXISTS payments (
  payment_id TEXT PRIMARY KEY,
  invoice_id TEXT REFERENCES invoices,
  payment_date TEXT, amount REAL, method TEXT
);

CREATE TABLE IF NOT EXISTS journal_entries (
  entry_id TEXT PRIMARY KEY,
  invoice_id TEXT REFERENCES invoices,
  entry_date TEXT, debit_account TEXT,
  credit_account TEXT, amount REAL
);
"""

def generate_mock_data(cursor):
    customers = [
        ("CUST_001", "Acme Corp", "NA", "USA"),
        ("CUST_002", "Globex", "EMEA", "UK")
    ]
    cursor.executemany("INSERT OR IGNORE INTO customers VALUES (?, ?, ?, ?)", customers)

    products = [
        ("MAT_100", "Steel Widget", "Hardware", "PC"),
        ("MAT_200", "Rubber Hose", "Plumbing", "M")
    ]
    cursor.executemany("INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", products)

    orders = [
        ("ORD_1001", "CUST_001", "2023-01-10", "Completed", 1500.00),
        ("ORD_1002", "CUST_002", "2023-01-12", "Delivered", 800.00),
        ("ORD_1003", "CUST_001", "2023-01-15", "Pending", 300.00)
    ]
    cursor.executemany("INSERT OR IGNORE INTO sales_orders VALUES (?, ?, ?, ?, ?)", orders)

    items = [
        ("ITEM_01", "ORD_1001", "MAT_100", 100, 15.00, 1500.00),
        ("ITEM_02", "ORD_1002", "MAT_200", 40, 20.00, 800.00),
        ("ITEM_03", "ORD_1003", "MAT_100", 20, 15.00, 300.00)
    ]
    cursor.executemany("INSERT OR IGNORE INTO order_items VALUES (?, ?, ?, ?, ?, ?)", items)

    deliveries = [
        ("DEL_5001", "ORD_1001", "2023-01-12", "Plant_A", "Delivered"),
        ("DEL_5002", "ORD_1002", "2023-01-16", "Plant_B", "Delivered")
    ]
    cursor.executemany("INSERT OR IGNORE INTO deliveries VALUES (?, ?, ?, ?, ?)", deliveries)

    invoices = [
        ("INV_9001", "ORD_1001", "DEL_5001", "2023-01-13", 1500.00, "Paid"),
        ("INV_9002", "ORD_1001", "DEL_5001", "2023-01-14", 500.00, "Unpaid")
    ]
    cursor.executemany("INSERT OR IGNORE INTO invoices VALUES (?, ?, ?, ?, ?, ?)", invoices)

    payments = [
        ("PAY_111", "INV_9001", "2023-01-15", 1500.00, "WireTransfer")
    ]
    cursor.executemany("INSERT OR IGNORE INTO payments VALUES (?, ?, ?, ?, ?)", payments)

    journals = [
        ("JE_001", "INV_9001", "2023-01-13", "AR", "Sales", 1500.00)
    ]
    cursor.executemany("INSERT OR IGNORE INTO journal_entries VALUES (?, ?, ?, ?, ?, ?)", journals)

def run_ingest():
    os.makedirs("data/raw", exist_ok=True)
    conn = sqlite3.connect("data/graph.db")
    cur = conn.cursor()
    cur.executescript(SCHEMA)
    
    cur.execute("SELECT COUNT(*) FROM sales_orders")
    if cur.fetchone()[0] == 0:
        print("Inserting mock data into data/graph.db...")
        generate_mock_data(cur)
    else:
        print("Database already contains data.")
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    run_ingest()
