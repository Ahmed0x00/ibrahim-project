import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class InventoryWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Inventory Management")
        self.geometry("800x500")
        self.resizable(True, True)
        self.create_widgets()
        self.load_products()
        self.tree.bind('<Double-1>', self.show_product_info)

    def create_widgets(self):
        title = ttk.Label(self, text="Inventory", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        columns = ("ID", "Brand", "Device Type", "Name", "Quantity", "Selling Price", "Buying Price")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Add Product", command=self.add_product).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Edit Product", command=self.edit_product).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Remove Product", command=self.remove_product).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Add Stock", command=self.add_stock).grid(row=0, column=3, padx=5)
        ttk.Button(btn_frame, text="Search/Filter", command=self.search_product).grid(row=0, column=4, padx=5)

    def db_connect(self):
        return sqlite3.connect(DB_PATH)

    def load_products(self):
        self.tree.delete(*self.tree.get_children())
        try:
            conn = self.db_connect()
            cur = conn.cursor()
            cur.execute('''
                SELECT p.id, b.name, p.device_type, p.name, p.quantity, p.selling_price, p.buying_price
                FROM products p LEFT JOIN brands b ON p.brand_id = b.id
            ''')
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def add_product(self):
        AddProductDialog(self)

    def edit_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product to edit.")
            return
        item = self.tree.item(selected[0])
        values = item['values']
        product_id = values[0]
        EditProductDialog(self, product_id)

    def remove_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product to remove.")
            return
        item = self.tree.item(selected[0])
        values = item['values']
        product_id = values[0]
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete product ID {product_id}? This will also remove its history.")
        if not confirm:
            return
        try:
            conn = self.db_connect()
            cur = conn.cursor()
            cur.execute("DELETE FROM product_history WHERE product_id = ?", (product_id,))
            cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Product and its history deleted.")
            self.load_products()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def search_product(self):
        SearchProductDialog(self)

    def add_stock(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a product to add stock.")
            return
        item = self.tree.item(selected[0])
        product_id = item['values'][0]
        AddStockDialog(self, product_id)

    def show_product_info(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        product_id = item['values'][0]
        try:
            conn = self.db_connect()
            cur = conn.cursor()
            cur.execute('''
                SELECT p.id, b.name, p.device_type, p.name, p.description, p.notes, p.classification, p.selling_price, p.buying_price, p.quantity, p.added_date
                FROM products p LEFT JOIN brands b ON p.brand_id = b.id WHERE p.id = ?
            ''', (product_id,))
            row = cur.fetchone()
            conn.close()
            if row:
                info = f"ID: {row[0]}\nBrand: {row[1]}\nDevice Type: {row[2]}\nName: {row[3]}\nDescription: {row[4]}\nNotes: {row[5]}\nClassification: {row[6]}\nSelling Price: {row[7]}\nBuying Price: {row[8]}\nQuantity: {row[9]}\nAdded Date: {row[10]}"
                ProductInfoDialog(self, info)
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

class AddProductDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Add Product")
        self.geometry("400x550")
        self.resizable(True, True)
        self.master = master
        self.create_widgets()
        self.load_brands()
        self.load_device_types()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        # Brand
        ttk.Label(frame, text="Brand:").grid(row=0, column=0, sticky='e')
        self.brand_var = tk.StringVar()
        self.brand_combo = ttk.Combobox(frame, textvariable=self.brand_var, state="readonly")
        self.brand_combo.grid(row=0, column=1, pady=5)
        ttk.Button(frame, text="Add New Brand", command=self.add_new_brand).grid(row=0, column=2, padx=5)
        # Device Type
        ttk.Label(frame, text="Device Type:").grid(row=1, column=0, sticky='e')
        self.device_type_var = tk.StringVar()
        self.device_type_combo = ttk.Combobox(frame, textvariable=self.device_type_var, state="readonly")
        self.device_type_combo.grid(row=1, column=1, pady=5)
        ttk.Button(frame, text="Add New Device Type", command=self.add_new_device_type).grid(row=1, column=2, padx=5)
        # Name
        ttk.Label(frame, text="Product Name:").grid(row=2, column=0, sticky='e')
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var).grid(row=2, column=1, pady=5)
        # Quantity
        ttk.Label(frame, text="Quantity:").grid(row=3, column=0, sticky='e')
        self.quantity_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.quantity_var).grid(row=3, column=1, pady=5)
        # Selling Price
        ttk.Label(frame, text="Selling Price:").grid(row=4, column=0, sticky='e')
        self.selling_price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.selling_price_var).grid(row=4, column=1, pady=5)
        # Buying Price
        ttk.Label(frame, text="Buying Price:").grid(row=5, column=0, sticky='e')
        self.buying_price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.buying_price_var).grid(row=5, column=1, pady=5)
        # Description
        ttk.Label(frame, text="Description:").grid(row=6, column=0, sticky='e')
        self.description_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.description_var).grid(row=6, column=1, pady=5)
        # Notes
        ttk.Label(frame, text="Notes:").grid(row=7, column=0, sticky='e')
        self.notes_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.notes_var).grid(row=7, column=1, pady=5)
        # Classification
        ttk.Label(frame, text="Classification:").grid(row=8, column=0, sticky='e')
        self.classification_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.classification_var).grid(row=8, column=1, pady=5)
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=9, column=0, columnspan=3, pady=30)  # Increased bottom padding
        ttk.Button(btn_frame, text="Add", command=self.submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def load_brands(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM brands ORDER BY name")
            brands = [row[0] for row in cur.fetchall()]
            self.brand_combo['values'] = brands
            if brands:
                self.brand_combo.current(0)
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def add_new_brand(self):
        new_brand = simpledialog.askstring("Add New Brand", "Enter new brand name:", parent=self)
        if new_brand:
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("INSERT OR IGNORE INTO brands (name) VALUES (?)", (new_brand.strip(),))
                conn.commit()
                conn.close()
                self.load_brands()
                self.brand_var.set(new_brand.strip())
            except Exception as e:
                messagebox.showerror("Database Error", str(e))

    def load_device_types(self):
        try:
            import sqlite3, os
            DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS device_types (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)")
            cur.execute("SELECT name FROM device_types ORDER BY name")
            types = [row[0] for row in cur.fetchall()]
            self.device_type_combo['values'] = types
            if types:
                self.device_type_combo.current(0)
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def add_new_device_type(self):
        from tkinter import simpledialog
        new_type = simpledialog.askstring("Add New Device Type", "Enter new device type:", parent=self)
        if new_type:
            try:
                import sqlite3, os
                DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("INSERT OR IGNORE INTO device_types (name) VALUES (?)", (new_type.strip(),))
                conn.commit()
                conn.close()
                self.load_device_types()
                self.device_type_var.set(new_type.strip())
            except Exception as e:
                messagebox.showerror("Database Error", str(e))

    def submit(self):
        brand = self.brand_var.get().strip() or None
        device_type = self.device_type_var.get().strip() or None
        name = self.name_var.get().strip() or None
        quantity = self.quantity_var.get().strip()
        selling_price = self.selling_price_var.get().strip()
        buying_price = self.buying_price_var.get().strip()
        description = self.description_var.get().strip() or None
        notes = self.notes_var.get().strip() or None
        classification = self.classification_var.get().strip() or None
        # Validation
        if not name:
            messagebox.showerror("Input Error", "Product name is required.")
            return
        if not brand:
            messagebox.showerror("Input Error", "Brand is required.")
            return
        if not device_type:
            messagebox.showerror("Input Error", "Device type is required.")
            return
        try:
            quantity_val = int(quantity) if quantity else 0
            if quantity_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a positive integer.")
            return
        try:
            selling_price_val = float(selling_price) if selling_price else None
            if selling_price_val is not None and selling_price_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Selling price must be a positive number.")
            return
        try:
            buying_price_val = float(buying_price) if buying_price else None
            if buying_price_val is not None and buying_price_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Buying price must be a positive number.")
            return
        # Prevent duplicate product names
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT id FROM products WHERE name = ?", (name,))
            if cur.fetchone():
                messagebox.showerror("Input Error", "A product with this name already exists.")
                conn.close()
                return
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return
        # Insert brand if not exists, get brand_id
        brand_id = None
        if brand:
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("INSERT OR IGNORE INTO brands (name) VALUES (?)", (brand,))
                conn.commit()
                cur.execute("SELECT id FROM brands WHERE name = ?", (brand,))
                brand_id = cur.fetchone()[0]
                conn.close()
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
                return
        # Insert product
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO products (brand_id, device_type, name, description, notes, classification, selling_price, buying_price, quantity, added_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, DATE('now'))
            """, (
                brand_id, device_type, name, description, notes, classification, selling_price_val, buying_price_val, quantity_val
            ))
            product_id = cur.lastrowid
            # Add product history if quantity > 0
            if quantity_val > 0:
                cur.execute("""
                    INSERT INTO product_history (product_id, change_date, change_type, quantity, notes)
                    VALUES (?, DATE('now'), 'add', ?, ?)
                """, (product_id, quantity_val, 'Initial stock'))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Product added successfully.")
            from modules.inventory import InventoryWindow
            if isinstance(self.master, InventoryWindow):
                self.master.load_products()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e)) 

class EditProductDialog(tk.Toplevel):
    def __init__(self, master, product_id):
        super().__init__(master)
        self.title("Edit Product")
        self.geometry("400x550")
        self.resizable(True, True)
        self.master = master
        self.product_id = product_id
        self.create_widgets()
        self.load_product()
        self.load_brands()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        # Brand
        ttk.Label(frame, text="Brand:").grid(row=0, column=0, sticky='e')
        self.brand_var = tk.StringVar()
        self.brand_combo = ttk.Combobox(frame, textvariable=self.brand_var, state="readonly")
        self.brand_combo.grid(row=0, column=1, pady=5)
        ttk.Button(frame, text="Add New Brand", command=self.add_new_brand).grid(row=0, column=2, padx=5)
        # Device Type
        ttk.Label(frame, text="Device Type:").grid(row=1, column=0, sticky='e')
        self.device_type_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.device_type_var).grid(row=1, column=1, pady=5)
        # Name
        ttk.Label(frame, text="Product Name:").grid(row=2, column=0, sticky='e')
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var).grid(row=2, column=1, pady=5)
        # Quantity
        ttk.Label(frame, text="Quantity:").grid(row=3, column=0, sticky='e')
        self.quantity_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.quantity_var).grid(row=3, column=1, pady=5)
        # Selling Price
        ttk.Label(frame, text="Selling Price:").grid(row=4, column=0, sticky='e')
        self.selling_price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.selling_price_var).grid(row=4, column=1, pady=5)
        # Buying Price
        ttk.Label(frame, text="Buying Price:").grid(row=5, column=0, sticky='e')
        self.buying_price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.buying_price_var).grid(row=5, column=1, pady=5)
        # Description
        ttk.Label(frame, text="Description:").grid(row=6, column=0, sticky='e')
        self.description_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.description_var).grid(row=6, column=1, pady=5)
        # Notes
        ttk.Label(frame, text="Notes:").grid(row=7, column=0, sticky='e')
        self.notes_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.notes_var).grid(row=7, column=1, pady=5)
        # Classification
        ttk.Label(frame, text="Classification:").grid(row=8, column=0, sticky='e')
        self.classification_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.classification_var).grid(row=8, column=1, pady=5)
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=9, column=0, columnspan=3, pady=15)
        ttk.Button(btn_frame, text="Save", command=self.submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def load_brands(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM brands ORDER BY name")
            brands = [row[0] for row in cur.fetchall()]
            self.brand_combo['values'] = brands
            if brands and self.brand_var.get() in brands:
                self.brand_combo.set(self.brand_var.get())
            elif brands:
                self.brand_combo.current(0)
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def add_new_brand(self):
        new_brand = simpledialog.askstring("Add New Brand", "Enter new brand name:", parent=self)
        if new_brand:
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("INSERT OR IGNORE INTO brands (name) VALUES (?)", (new_brand.strip(),))
                conn.commit()
                conn.close()
                self.load_brands()
                self.brand_var.set(new_brand.strip())
            except Exception as e:
                messagebox.showerror("Database Error", str(e))

    def load_product(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('''
                SELECT b.name, p.device_type, p.name, p.quantity, p.selling_price, p.buying_price, p.description, p.notes, p.classification
                FROM products p LEFT JOIN brands b ON p.brand_id = b.id WHERE p.id = ?
            ''', (self.product_id,))
            row = cur.fetchone()
            if row:
                self.brand_var.set(row[0] or "")
                self.device_type_var.set(row[1] or "")
                self.name_var.set(row[2] or "")
                self.quantity_var.set(str(row[3]) if row[3] is not None else "")
                self.selling_price_var.set(str(row[4]) if row[4] is not None else "")
                self.buying_price_var.set(str(row[5]) if row[5] is not None else "")
                self.description_var.set(row[6] or "")
                self.notes_var.set(row[7] or "")
                self.classification_var.set(row[8] or "")
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def submit(self):
        brand = self.brand_var.get().strip() or None
        device_type = self.device_type_var.get().strip() or None
        name = self.name_var.get().strip() or None
        quantity = self.quantity_var.get().strip()
        selling_price = self.selling_price_var.get().strip()
        buying_price = self.buying_price_var.get().strip()
        description = self.description_var.get().strip() or None
        notes = self.notes_var.get().strip() or None
        classification = self.classification_var.get().strip() or None
        # Validation
        if not name:
            messagebox.showerror("Input Error", "Product name is required.")
            return
        if not brand:
            messagebox.showerror("Input Error", "Brand is required.")
            return
        if not device_type:
            messagebox.showerror("Input Error", "Device type is required.")
            return
        try:
            quantity_val = int(quantity) if quantity else 0
            if quantity_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a positive integer.")
            return
        try:
            selling_price_val = float(selling_price) if selling_price else None
            if selling_price_val is not None and selling_price_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Selling price must be a positive number.")
            return
        try:
            buying_price_val = float(buying_price) if buying_price else None
            if buying_price_val is not None and buying_price_val < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Buying price must be a positive number.")
            return
        # Prevent duplicate product names (except for this product)
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT id FROM products WHERE name = ? AND id != ?", (name, self.product_id))
            if cur.fetchone():
                messagebox.showerror("Input Error", "A product with this name already exists.")
                conn.close()
                return
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return
        # Insert brand if not exists, get brand_id
        brand_id = None
        if brand:
            try:
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("INSERT OR IGNORE INTO brands (name) VALUES (?)", (brand,))
                conn.commit()
                cur.execute("SELECT id FROM brands WHERE name = ?", (brand,))
                brand_id = cur.fetchone()[0]
                conn.close()
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
                return
        # Update product
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            # Get old quantity
            cur.execute("SELECT quantity FROM products WHERE id = ?", (self.product_id,))
            old_quantity = cur.fetchone()[0]
            cur.execute("""
                UPDATE products SET brand_id=?, device_type=?, name=?, description=?, notes=?, classification=?, selling_price=?, buying_price=?, quantity=? WHERE id=?
            """, (
                brand_id, device_type, name, description, notes, classification, selling_price_val, buying_price_val, quantity_val, self.product_id
            ))
            # Update product history if quantity changed
            if quantity_val != old_quantity:
                change_type = 'add' if quantity_val > old_quantity else 'remove'
                change_qty = abs(quantity_val - old_quantity)
                cur.execute("""
                    INSERT INTO product_history (product_id, change_date, change_type, quantity, notes)
                    VALUES (?, DATE('now'), ?, ?, ?)
                """, (self.product_id, change_type, change_qty, 'Edited stock'))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Product updated successfully.")
            from modules.inventory import InventoryWindow
            if isinstance(self.master, InventoryWindow):
                self.master.load_products()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e)) 

class SearchProductDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Search/Filter Products")
        self.geometry("350x250")
        self.resizable(False, False)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        # Brand
        ttk.Label(frame, text="Brand:").grid(row=0, column=0, sticky='e')
        self.brand_var = tk.StringVar()
        self.brand_combo = ttk.Combobox(frame, textvariable=self.brand_var, state="readonly")
        self.brand_combo.grid(row=0, column=1, pady=5)
        self.load_brands()
        # Device Type
        ttk.Label(frame, text="Device Type:").grid(row=1, column=0, sticky='e')
        self.device_type_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.device_type_var).grid(row=1, column=1, pady=5)
        # Name
        ttk.Label(frame, text="Product Name:").grid(row=2, column=0, sticky='e')
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var).grid(row=2, column=1, pady=5)
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Search", command=self.search).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def load_brands(self):
        try:
            import os
            import sqlite3
            DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name FROM brands ORDER BY name")
            brands = [row[0] for row in cur.fetchall()]
            self.brand_combo['values'] = [''] + brands
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def search(self):
        brand = self.brand_var.get().strip()
        device_type = self.device_type_var.get().strip()
        name = self.name_var.get().strip()
        # Build query
        query = '''SELECT p.id, b.name, p.device_type, p.name, p.quantity, p.selling_price, p.buying_price FROM products p LEFT JOIN brands b ON p.brand_id = b.id WHERE 1=1'''
        params = []
        if brand:
            query += " AND b.name = ?"
            params.append(brand)
        if device_type:
            query += " AND p.device_type LIKE ?"
            params.append(f"%{device_type}%")
        if name:
            query += " AND p.name LIKE ?"
            params.append(f"%{name}%")
        try:
            import os
            import sqlite3
            DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()
            from modules.inventory import InventoryWindow
            if isinstance(self.master, InventoryWindow):
                self.master.tree.delete(*self.master.tree.get_children())
                for row in rows:
                    self.master.tree.insert('', 'end', values=row)
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        self.destroy()

    def reset(self):
        from modules.inventory import InventoryWindow
        if isinstance(self.master, InventoryWindow):
            self.master.load_products()
        self.destroy() 

class ProductInfoDialog(tk.Toplevel):
    def __init__(self, master, info):
        super().__init__(master)
        self.title("Product Info")
        self.geometry("400x400")
        self.resizable(True, True)
        text = tk.Text(self, wrap=tk.WORD)
        text.insert(tk.END, info)
        text.config(state=tk.DISABLED)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        ttk.Button(self, text="Close", command=self.destroy).pack(pady=10) 

class AddStockDialog(tk.Toplevel):
    def __init__(self, master, product_id):
        super().__init__(master)
        self.title("Add Stock")
        self.geometry("300x200")
        self.resizable(True, True)
        self.master = master
        self.product_id = product_id
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        ttk.Label(frame, text="Quantity to Add:").grid(row=0, column=0, sticky='e')
        self.qty_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.qty_var).grid(row=0, column=1, pady=5)
        ttk.Button(frame, text="Add", command=self.submit).grid(row=1, column=0, columnspan=2, pady=15)

    def submit(self):
        qty = self.qty_var.get().strip()
        try:
            qty_val = int(qty)
            if qty_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a positive integer.")
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            # Get current quantity for info
            cur.execute("SELECT quantity FROM products WHERE id = ?", (self.product_id,))
            current_qty = cur.fetchone()[0]
            cur.execute("UPDATE products SET quantity = quantity + ? WHERE id = ?", (qty_val, self.product_id))
            cur.execute("INSERT INTO product_history (product_id, change_date, change_type, quantity, notes) VALUES (?, DATE('now'), 'add', ?, 'Stock added')", (self.product_id, qty_val))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"Stock added successfully. Previous: {current_qty}, Added: {qty_val}, New: {current_qty + qty_val}")
            if hasattr(self.master, 'load_products'):
                self.master.load_products()
            if hasattr(self.master, 'show_product_info'):
                self.master.show_product_info(None)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to add stock: {str(e)}")