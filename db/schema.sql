-- Products Table
CREATE TABLE IF NOT EXISTS brands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_id INTEGER,
    device_type TEXT,
    name TEXT,
    description TEXT,
    notes TEXT,
    classification TEXT,
    selling_price REAL,
    buying_price REAL,
    quantity INTEGER DEFAULT 0,
    added_date TEXT,
    FOREIGN KEY (brand_id) REFERENCES brands(id)
);

CREATE TABLE IF NOT EXISTS product_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    change_date TEXT,
    change_type TEXT,
    quantity INTEGER,
    notes TEXT,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Customers Table
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    address TEXT,
    national_id TEXT,
    notes TEXT,
    total_debt REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS customer_phones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    phone TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

-- Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    product_id INTEGER,
    transaction_date TEXT,
    quantity INTEGER,
    total_price REAL,
    payment_method TEXT,
    discount REAL,
    months INTEGER DEFAULT NULL, -- Added for installment sales
    down_payment REAL DEFAULT NULL, -- Added for installment sales
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Installments Table
CREATE TABLE IF NOT EXISTS installments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER,
    installment_number INTEGER,
    due_date TEXT,
    amount REAL,
    interest REAL,
    paid INTEGER DEFAULT 0,
    paid_date TEXT,
    FOREIGN KEY (transaction_id) REFERENCES transactions(id)
);

-- Settings Table
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);