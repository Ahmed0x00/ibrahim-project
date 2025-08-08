import sqlite3
import os
from datetime import datetime

db_path = os.path.join(os.path.dirname(__file__), 'el_project.db')
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Clear tables
cur.execute('DELETE FROM products')
cur.execute('DELETE FROM brands')
cur.execute('DELETE FROM customers')
cur.execute('DELETE FROM customer_phones')
cur.execute('DELETE FROM transactions')
cur.execute('DELETE FROM installments')
conn.commit()

# Insert brands
brands = ['Apple', 'Samsung', 'Lenovo', 'Sony', 'Logitech', 'HP', 'Google', 'Dell', 'JBL']
for brand in brands:
    cur.execute('INSERT INTO brands (name) VALUES (?)', (brand,))
conn.commit()
brand_ids = {name: cur.execute('SELECT id FROM brands WHERE name=?', (name,)).fetchone()[0] for name in brands}

# Sample products
products = [
    (brand_ids['Apple'], 'Phone', 'iPhone 14', 'Latest Apple iPhone', '', 'Smartphone', 799.99, 650.00, 20, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Samsung'], 'Phone', 'Galaxy S23', 'Flagship Samsung phone', '', 'Smartphone', 699.99, 600.00, 15, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Lenovo'], 'Laptop', 'ThinkPad X1', 'Business laptop', '', 'Laptop', 1299.99, 1100.00, 10, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Sony'], 'Headphones', 'WH-1000XM5', 'Noise cancelling headphones', '', 'Audio', 349.99, 300.00, 25, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Logitech'], 'Mouse', 'MX Master 3', 'Wireless mouse', '', 'Accessory', 99.99, 80.00, 30, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['HP'], 'Printer', 'DeskJet 2720', 'All-in-one printer', '', 'Printer', 59.99, 45.00, 8, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Apple'], 'Laptop', 'MacBook Air', 'Lightweight laptop', '', 'Laptop', 999.99, 850.00, 5, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Google'], 'Phone', 'Pixel 7', 'Google flagship phone', '', 'Smartphone', 599.99, 500.00, 12, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['Dell'], 'Laptop', 'XPS 13', 'Premium ultrabook', '', 'Laptop', 1099.99, 950.00, 7, datetime.now().strftime('%Y-%m-%d')),
    (brand_ids['JBL'], 'Speaker', 'Flip 6', 'Portable Bluetooth speaker', '', 'Audio', 129.99, 100.00, 18, datetime.now().strftime('%Y-%m-%d'))
]
cur.executemany('''INSERT INTO products (brand_id, device_type, name, description, notes, classification, selling_price, buying_price, quantity, added_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', products)

# Sample customers
customers = [
    ('John Doe', '123 Main St', 'A123456789', '', 0.0),
    ('Jane Smith', '456 Oak Ave', 'B987654321', '', 0.0),
    ('Alice Johnson', '789 Pine Rd', 'C112233445', '', 0.0),
    ('Bob Lee', '321 Maple St', 'D223344556', '', 0.0),
    ('Charlie Brown', '654 Elm St', 'E334455667', '', 0.0)
]
cur.executemany('INSERT INTO customers (name, address, national_id, notes, total_debt) VALUES (?, ?, ?, ?, ?)', customers)
conn.commit()

# Add phones for customers
phones = [
    (1, '0123456789'),
    (2, '0987654321'),
    (3, '0112233445'),
    (4, '0223344556'),
    (5, '0334455667')
]
cur.executemany('INSERT INTO customer_phones (customer_id, phone) VALUES (?, ?)', phones)
conn.commit()

conn.close()
print('Database reset and seeded with sample products and customers.')
