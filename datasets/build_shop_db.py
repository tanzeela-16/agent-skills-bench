import os, random, sqlite3, datetime

random.seed(42)
PATH = "datasets/shop.db"
if os.path.exists(PATH):
    os.remove(PATH)
con = sqlite3.connect(PATH)
con.executescript("""
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, country TEXT NOT NULL, signup_date TEXT NOT NULL);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price REAL NOT NULL);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, order_date TEXT NOT NULL, status TEXT NOT NULL, total REAL NOT NULL);
CREATE TABLE order_items (id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL);
CREATE INDEX idx_customers_country ON customers(country);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_items_order ON order_items(order_id);
CREATE INDEX idx_items_product ON order_items(product_id);
""")

def day(start, span):
    return (start + datetime.timedelta(days=random.randrange(span))).isoformat()

countries = ["Spain", "Japan", "Brazil", "Canada", "Kenya", "India", "Norway", "Chile", "Egypt", "Peru"]
cats = ["books", "toys", "tools", "garden", "music", "sports", "food", "office"]

con.executemany("INSERT INTO customers VALUES (?,?,?,?)",
    [(i, f"Customer {i}", random.choice(countries), day(datetime.date(2020, 1, 1), 1800)) for i in range(1, 2001)])
con.executemany("INSERT INTO products VALUES (?,?,?,?)",
    [(i, f"Product {i}", random.choice(cats), round(random.uniform(2, 200), 2)) for i in range(1, 201)])

orders, items = [], []
for oid in range(1, 20001):
    cust = random.randint(1, 1800)          # customers 1801-2000 never order
    orders.append((oid, cust, day(datetime.date(2022, 1, 1), 1096),
                   random.choice(["paid", "shipped", "cancelled", "refunded"]),
                   round(random.uniform(5, 500), 2)))
    for _ in range(random.randint(1, 5)):
        items.append((None, oid, random.randint(1, 180), random.randint(1, 5)))  # products 181-200 never sold
con.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders)
con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)
con.execute("ANALYZE")
con.commit()
con.close()
print("Built", PATH, "-", len(orders), "orders,", len(items), "items")