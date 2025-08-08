import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
from datetime import datetime, timedelta

# Define the path once at the top
DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class SellingWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Selling Menu")
        self.geometry("800x700") # Increased size for better layout
        self.resizable(True, True)

        self.all_customers = []
        self.all_products = []
        self.last_sale = None # To hold data for the undo feature

        self.create_widgets()
        self.load_initial_data()

    def _db_query(self, query, params=(), fetchone=False, fetchall=False):
        """A centralized method for database queries to avoid repeated code."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, params)
            result = None
            if fetchone:
                result = cur.fetchone()
            elif fetchall:
                result = cur.fetchall()
            conn.close()
            return result
        except sqlite3.Error as e:
            messagebox.showerror("Database Query Error", f"An error occurred: {e}\nQuery: {query}")
            return None

    def create_widgets(self):
        frame = ttk.Frame(self, padding="10")
        frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        frame.columnconfigure(1, weight=1)

        # --- Customer Section ---
        ttk.Label(frame, text="Search Customer (Phone):").grid(row=0, column=0, sticky='e', padx=5, pady=2)
        self.phone_search_var = tk.StringVar()
        phone_entry = ttk.Entry(frame, textvariable=self.phone_search_var)
        phone_entry.grid(row=0, column=1, pady=2, sticky='ew')
        phone_entry.bind('<KeyRelease>', self.filter_customers_by_phone)

        ttk.Label(frame, text="Select Customer:").grid(row=1, column=0, sticky='e', padx=5, pady=2)
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(frame, textvariable=self.customer_var, state="readonly", height=10)
        self.customer_combo.grid(row=1, column=1, pady=2, sticky='ew')
        self.customer_combo.bind('<Button-1>', lambda e: self.update_customer_combo(self.all_customers))
        self.customer_combo.bind('<FocusIn>', lambda e: self.update_customer_combo(self.all_customers))
        self.customer_combo.bind('<KeyRelease>', self.customer_dropdown_search)
        self.customer_combo.bind('<<ComboboxSelected>>', self.on_customer_selected)
        self.customer_combo.bind('<Return>', lambda e: self.product_search_entry.focus_set())

        # Customer info panel
        self.customer_info = ttk.LabelFrame(frame, text="Customer Info", padding=5)
        self.customer_info.grid(row=0, column=2, rowspan=3, padx=10, sticky='nsew')
        self.customer_debt_label = tk.Label(self.customer_info, text="Debt: N/A", fg="red")
        self.customer_debt_label.pack(anchor='w', pady=2)
        self.customer_status_label = tk.Label(self.customer_info, text="Status: N/A", fg="blue")
        self.customer_status_label.pack(anchor='w', pady=2)

        # --- Product Section ---
        ttk.Label(frame, text="Search Product:").grid(row=2, column=0, sticky='e', padx=5, pady=2)
        self.product_search_var = tk.StringVar()
        self.product_search_entry = ttk.Entry(frame, textvariable=self.product_search_var)
        self.product_search_entry.grid(row=2, column=1, pady=2, sticky='ew')
        self.product_search_entry.bind('<KeyRelease>', self.enhanced_product_search)
        
        ttk.Label(frame, text="Select Product:").grid(row=3, column=0, sticky='e', padx=5, pady=2)
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(frame, textvariable=self.product_var, state="readonly", height=10)
        self.product_combo.grid(row=3, column=1, pady=2, sticky='ew')
        self.product_combo.bind('<<ComboboxSelected>>', self.on_product_selected)
        self.product_combo.bind('<Return>', lambda e: qty_entry.focus_set())
        
        self.product_info_label = ttk.Label(frame, text="Stock: N/A | Price: N/A")
        self.product_info_label.grid(row=3, column=2, padx=10, sticky='w')

        # --- Sale Details ---
        ttk.Label(frame, text="Quantity:").grid(row=4, column=0, sticky='e', padx=5, pady=2)
        self.quantity_var = tk.StringVar(value="1")
        qty_entry = ttk.Entry(frame, textvariable=self.quantity_var, width=10)
        qty_entry.grid(row=4, column=1, pady=2, sticky='w')
        qty_entry.bind('<KeyRelease>', self.update_total_price)
        
        ttk.Label(frame, text="Total Price (EGP):", font=("Arial", 10, "bold")).grid(row=5, column=0, sticky='e', padx=5, pady=5)
        self.total_price_var = tk.StringVar(value="0.00")
        ttk.Label(frame, textvariable=self.total_price_var, font=("Arial", 14, "bold"), foreground="green").grid(row=5, column=1, sticky='w')
        
        # --- Payment Method ---
        payment_frame = ttk.Frame(frame)
        payment_frame.grid(row=6, column=0, columnspan=3, pady=10)
        self.payment_var = tk.StringVar(value="cash")
        ttk.Radiobutton(payment_frame, text="💵 Cash", variable=self.payment_var, value="cash", command=self.toggle_installment).pack(side='left', padx=20)
        ttk.Radiobutton(payment_frame, text="🧾 Installment", variable=self.payment_var, value="installment", command=self.toggle_installment).pack(side='left', padx=20)

        # --- Installment Frame (hidden by default) ---
        self.installment_frame = ttk.LabelFrame(frame, text="Installment Options", padding=10)
        self.installment_frame.grid(row=7, column=0, columnspan=3, pady=5, sticky='ew')
        
        ttk.Label(self.installment_frame, text="Months (1-12):").grid(row=0, column=0, sticky='e', padx=5)
        self.months_var = tk.StringVar(value="3")
        ttk.Entry(self.installment_frame, textvariable=self.months_var, width=10).grid(row=0, column=1, pady=2)
        
        ttk.Label(self.installment_frame, text="Down Payment:").grid(row=1, column=0, sticky='e', padx=5)
        self.down_payment_var = tk.StringVar(value="0.0")
        ttk.Entry(self.installment_frame, textvariable=self.down_payment_var, width=10).grid(row=1, column=1, pady=2)
        
        ttk.Button(self.installment_frame, text="Preview Installment Plan", command=self.show_plan).grid(row=2, column=0, columnspan=2, pady=10)
        
        self.plan_tree = ttk.Treeview(self.installment_frame, columns=("num", "due_date", "amount", "remaining"), show="headings", height=5)
        for col, width in zip(("num", "due_date", "amount", "remaining"), (40, 120, 120, 150)):
            self.plan_tree.heading(col, text=col.replace('_', ' ').title())
            self.plan_tree.column(col, width=width, anchor='center')
        self.plan_tree.grid(row=3, column=0, columnspan=2, pady=5, sticky='ew')
        self.installment_frame.grid_remove() # Hide it initially

        # --- Action Buttons ---
        action_frame = ttk.Frame(frame)
        action_frame.grid(row=8, column=0, columnspan=3, pady=20)
        ttk.Button(action_frame, text="🛒 Submit Sale", command=self.sell, style="Accent.TButton").pack(side='left', padx=10)
        ttk.Button(action_frame, text="↩️ Undo Last Sale", command=self.undo_last_sale).pack(side='left', padx=10)

    # Replace the old load_initial_data with this one.

    def load_initial_data(self):
        """Loads all necessary data from the DB when the window opens."""
        # Load customers
        query = """
            SELECT c.id, c.name, GROUP_CONCAT(cp.phone, ', ') as phones
            FROM customers c LEFT JOIN customer_phones cp ON c.id = cp.customer_id
            GROUP BY c.id ORDER BY c.name
        """
        customer_rows = self._db_query(query, fetchall=True)
        if customer_rows is not None:
            self.all_customers = [{"id": r[0], "name": r[1], "phones": r[2] or ""} for r in customer_rows]
            self.update_customer_combo(self.all_customers)
            # --- CHANGE HERE ---
            # Set the initial text in the combobox only ONCE on load.
            if self.all_customers:
                self.customer_combo.set(self.customer_combo['values'][0])
                self.update_customer_info()

        # Load products
        query = """
            SELECT p.id, p.name, p.device_type, p.quantity, p.selling_price, b.name as brand
            FROM products p LEFT JOIN brands b ON p.brand_id = b.id ORDER BY p.name
        """
        product_rows = self._db_query(query, fetchall=True)
        if product_rows is not None:
            self.all_products = [{
                "id": r[0], "name": r[1], "device_type": r[2], 
                "quantity": r[3], "selling_price": r[4], "brand": r[5] or ""
            } for r in product_rows]
            self.update_product_combo(self.all_products)
            # --- CHANGE HERE ---
            # Set the initial text in the product combobox.
            if self.all_products:
                self.product_combo.set(self.product_combo['values'][0])
                self.on_product_selected()
   # Replace the old update_customer_combo with this one.

    def update_customer_combo(self, customers):
        # --- CHANGE HERE ---
        # This function now ONLY updates the list. It no longer forces a selection.
        display = [f"{c['id']}: {c['name']} ({c['phones']})" for c in customers]
        self.customer_combo['values'] = display
    
    def update_product_combo(self, products):
        display = [f"{p['id']}: {p['name']} ({p['brand']})" for p in products]
        self.product_combo['values'] = display
        if display:
            self.product_combo.set(display[0])
            self.on_product_selected()

    # --- Event Handlers ---
    
    def on_customer_selected(self, event=None):
        self.update_customer_info()
        self.product_search_entry.focus_set()

    def on_product_selected(self, event=None):
        product = self._get_selected_product()
        if not product:
            self.product_info_label.config(text="Stock: N/A | Price: N/A")
            return
        
        price = product.get('selling_price', 0)
        stock = product.get('quantity', 0)
        self.product_info_label.config(text=f"Stock: {stock} | Price: {price:.2f} EGP")
        self.quantity_var.set("1")
        self.update_total_price()

    def update_customer_info(self, event=None):
        """Fetches and displays info for the selected customer."""
        customer = self._get_selected_customer()
        if not customer:
            return
        customer_id = customer['id']
        
        # FIX: Join with transactions table to get customer_id
        debt_query = """
            SELECT SUM(i.amount) FROM installments i
            JOIN transactions t ON i.transaction_id = t.id
            WHERE t.customer_id = ? AND i.paid = 0
        """
        debt = self._db_query(debt_query, (customer_id,), fetchone=True)
        debt_val = debt[0] if debt and debt[0] is not None else 0.0
        self.customer_debt_label.config(text=f"Debt: {debt_val:.2f} EGP", fg="red" if debt_val > 0 else "green")
        
        # FIX: Join with transactions table to get customer_id for overdue check
        overdue_query = """
            SELECT COUNT(i.id) FROM installments i
            JOIN transactions t ON i.transaction_id = t.id
            WHERE t.customer_id = ? AND i.paid = 0 AND i.due_date < ?
        """
        overdue = self._db_query(overdue_query, (customer_id, datetime.now().strftime('%Y-%m-%d')), fetchone=True)
        overdue_count = overdue[0] if overdue else 0
        if overdue_count > 0:
            self.customer_status_label.config(text=f"Status: {overdue_count} Overdue!", fg="red")
        else:
            self.customer_status_label.config(text="Status: Good Standing", fg="green")

    def update_total_price(self, *args):
        product = self._get_selected_product()
        try:
            quantity = int(self.quantity_var.get())
            if not product or quantity < 1:
                raise ValueError
            total = product['selling_price'] * quantity
            self.total_price_var.set(f"{total:.2f}")
        except (ValueError, TypeError):
            self.total_price_var.set("0.00")

    def toggle_installment(self):
        if self.payment_var.get() == "installment":
            self.installment_frame.grid()
        else:
            self.installment_frame.grid_remove()

    # --- Search and Filter ---

    # Replace your old filter_customers_by_phone function with this one.

# Replace the existing filter_customers_by_phone function with this one.

    def filter_customers_by_phone(self, event=None):
        search = self.phone_search_var.get().strip()

        # If the search box is empty, just show all customers in the dropdown
        if not search:
            self.update_customer_combo(self.all_customers)
            return

        # Filter the list of customers based on the phone number search
        filtered = [c for c in self.all_customers if c['phones'] and search in c['phones']]

        # If the filter finds EXACTLY ONE customer, auto-populate but DO NOT move focus.
        if len(filtered) == 1:
            customer_to_select = filtered[0]
            display_string = f"{customer_to_select['id']}: {customer_to_select['name']} ({customer_to_select['phones']})"
            
            # Set the combobox's text. This also updates the underlying variable.
            self.customer_combo.set(display_string)
            
            # --- THE KEY CHANGE IS HERE ---
            # We now call update_customer_info() directly.
            # This updates the info panel on the right WITHOUT moving the cursor.
            self.update_customer_info()

        # Always update the dropdown list itself to show the filtered results.
        self.update_customer_combo(filtered)

    def customer_dropdown_search(self, event=None):
        search = self.customer_combo.get().strip().lower()
        if not search: return
        filtered = [c for c in self.all_customers if search in c['name'].lower()]
        self.customer_combo['values'] = [f"{c['id']}: {c['name']} ({c['phones']})" for c in filtered]
    
    def enhanced_product_search(self, event=None):
        search = self.product_search_var.get().strip().lower()
        if not search:
            self.update_product_combo(self.all_products)
            return
        filtered = [p for p in self.all_products if search in p['name'].lower() or (p['brand'] and search in p['brand'].lower())]
        self.update_product_combo(filtered)

    # --- Main Actions ---

    def show_plan(self):
        try:
            total_price = float(self.total_price_var.get())
            down_payment = float(self.down_payment_var.get())
            months = int(self.months_var.get())
            if not (1 <= months <= 12 and 0 <= down_payment <= total_price):
                raise ValueError("Invalid input values.")
        except (ValueError, TypeError):
            messagebox.showerror("Input Error", "Please enter valid numbers for price, down payment, and months (1-12).")
            return

        principal = total_price - down_payment
        total_interest = principal * 0.02 * months
        total_with_interest = round(principal + total_interest, 2)
        base_installment = round(total_with_interest / months, 2)
        installments = [base_installment] * months
        installments[-1] = round(total_with_interest - sum(installments[:-1]), 2)
        
        self.plan_tree.delete(*self.plan_tree.get_children())
        remaining = total_with_interest
        for i, amount in enumerate(installments, 1):
            due_date = (datetime.now() + timedelta(days=30*i)).strftime('%Y-%m-%d')
            remaining -= amount
            self.plan_tree.insert('', 'end', values=(i, due_date, f"{amount:.2f}", f"{max(0, remaining):.2f}"))

# In modules/selling.py, replace the sell function with this one.

    def sell(self):
        customer = self._get_selected_customer()
        product = self._get_selected_product()
        if not customer or not product:
            messagebox.showerror("Selection Error", "Please select a valid customer and product.")
            return

        try:
            quantity = int(self.quantity_var.get())
            total_price = float(self.total_price_var.get())
            if quantity < 1 or total_price <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a positive number.")
            return

        if quantity > product['quantity']:
            messagebox.showerror("Stock Error", f"Not enough stock for {product['name']}. Available: {product['quantity']}")
            return

        payment_method = self.payment_var.get()
        months, down_payment = 0, 0.0
        if payment_method == 'installment':
            try:
                months = int(self.months_var.get())
                down_payment = float(self.down_payment_var.get())
                if not (1 <= months <= 12 and 0 <= down_payment <= total_price): raise ValueError
            except ValueError:
                messagebox.showerror("Input Error", "Invalid installment months (1-12) or down payment.")
                return

        if not messagebox.askyesno("Confirm Sale", f"Sell {quantity} x {product['name']} to {customer['name']} for {total_price:.2f} EGP?"):
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("BEGIN TRANSACTION")

            cur.execute("""
                INSERT INTO transactions (customer_id, product_id, transaction_date, quantity, total_price, payment_method, months, down_payment)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (customer['id'], product['id'], datetime.now().strftime('%Y-%m-%d %H:%M:%S'), quantity, total_price, payment_method, months or None, down_payment or None))
            transaction_id = cur.lastrowid
            
            cur.execute("UPDATE products SET quantity = quantity - ? WHERE id = ?", (quantity, product['id']))

            if payment_method == 'installment':
                principal = total_price - down_payment
                
                # --- FIX IS HERE ---
                # 1. Update the customer's total debt in the customers table.
                cur.execute("UPDATE customers SET total_debt = total_debt + ? WHERE id = ?", (principal, customer['id']))
                
                # 2. Proceed with creating installment records.
                total_interest = principal * 0.02 * months
                total_with_interest = round(principal + total_interest, 2)
                base_inst = round(total_with_interest / months, 2)
                installments = [base_inst] * months
                installments[-1] = round(total_with_interest - sum(installments[:-1]), 2)
                
                for i, amount in enumerate(installments, 1):
                    due_date = (datetime.now() + timedelta(days=30*i)).strftime('%Y-%m-%d')
                    cur.execute("""
                        INSERT INTO installments (transaction_id, installment_number, due_date, amount, interest, paid)
                        VALUES (?, ?, ?, ?, ?, 0)
                    """, (transaction_id, i, due_date, amount, 0))
            
            conn.commit()
            self.last_sale = {'transaction_id': transaction_id, 'product_id': product['id'], 'quantity': quantity}
            messagebox.showinfo("Success", "Sale recorded successfully!")
            self.load_initial_data()
            
        except sqlite3.Error as e:
            conn.rollback()
            messagebox.showerror("Transaction Failed", f"The sale could not be completed: {e}")
        finally:
            if conn:
                conn.close()

    def undo_last_sale(self):
        if not self.last_sale:
            messagebox.showwarning("Undo", "No sale has been made in this session to undo.")
            return

        if not messagebox.askyesno("Confirm Undo", "Are you sure you want to undo the last sale? This cannot be reversed."):
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("BEGIN TRANSACTION")
            cur.execute("UPDATE products SET quantity = quantity + ? WHERE id = ?", (self.last_sale['quantity'], self.last_sale['product_id']))
            cur.execute("DELETE FROM installments WHERE transaction_id = ?", (self.last_sale['transaction_id'],))
            cur.execute("DELETE FROM transactions WHERE id = ?", (self.last_sale['transaction_id'],))
            conn.commit()
            messagebox.showinfo("Success", "The last sale has been undone.")
            self.last_sale = None
            self.load_initial_data()
        except sqlite3.Error as e:
            conn.rollback()
            messagebox.showerror("Undo Failed", f"Could not undo the sale: {e}")
        finally:
            if conn:
                conn.close()

    # --- Helper Methods ---
    
    def _get_selected_customer(self):
        try:
            selected_str = self.customer_var.get()
            customer_id = int(selected_str.split(':')[0])
            return next((c for c in self.all_customers if c['id'] == customer_id), None)
        except (ValueError, IndexError):
            return None

    def _get_selected_product(self):
        try:
            selected_str = self.product_var.get()
            product_id = int(selected_str.split(':')[0])
            return next((p for p in self.all_products if p['id'] == product_id), None)
        except (ValueError, IndexError):
            return None