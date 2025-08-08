# selling_window.py

import tkinter as tk
from tkinter import ttk, messagebox
from .db_access import get_products, get_customers, record_sale # <-- Make sure record_sale is imported
from .installment_plan import calculate_installment_plan
from .validators import validate_quantity, validate_months, validate_down_payment
from datetime import datetime

class SellingWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Selling Menu")
        self.geometry("850x750")
        self.resizable(True, True)

        # Data holders
        self.products = []
        self.customers = []
        self.cart = []
        self.selected_customer = None

        # Tkinter variables
        self.customer_var = tk.StringVar()
        self.product_var = tk.StringVar()
        self.quantity_var = tk.StringVar(value='1')
        self.payment_method_var = tk.StringVar(value="Cash")
        self.months_var = tk.StringVar(value='3')
        self.down_payment_var = tk.StringVar(value='0.0')
        self.discount_var = tk.DoubleVar(value=0.0)

        self.load_data()
        self.create_widgets()
        self.update_customer_list()
        self.update_product_list()

    def load_data(self):
        """Loads products and customers from the database."""
        try:
            self.products = get_products()
            self.customers = get_customers()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to load data: {e}")
            self.destroy()

    def create_widgets(self):
        """Creates all the GUI elements for the selling window."""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Customer Selection ---
        customer_frame = ttk.LabelFrame(main_frame, text="1. Select Customer", padding="10")
        customer_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        ttk.Label(customer_frame, text="Customer:").grid(row=0, column=0, sticky="w")
        self.customer_combo = ttk.Combobox(customer_frame, textvariable=self.customer_var, state="readonly", width=40)
        self.customer_combo.grid(row=0, column=1, sticky="ew", padx=5)
        self.customer_combo.bind("<<ComboboxSelected>>", self.on_customer_select)
        
        # This is the label that was causing the error
        self.customer_debt_label = ttk.Label(customer_frame, text="Customer Debt: EGP 0.00", foreground="blue")
        self.customer_debt_label.grid(row=0, column=2, sticky="w", padx=10)

        # --- Product Selection & Cart ---
        product_frame = ttk.LabelFrame(main_frame, text="2. Add Products to Cart", padding="10")
        product_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        ttk.Label(product_frame, text="Product:").grid(row=0, column=0, sticky="w")
        self.product_combo = ttk.Combobox(product_frame, textvariable=self.product_var, state="readonly", width=40)
        self.product_combo.grid(row=0, column=1, sticky="ew", padx=5)
        self.product_combo.bind("<<ComboboxSelected>>", self.on_product_select)

        self.product_details_label = ttk.Label(product_frame, text="Price: EGP 0.00 | Stock: 0")
        self.product_details_label.grid(row=0, column=2, sticky="w", padx=10)

        ttk.Label(product_frame, text="Quantity:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(product_frame, textvariable=self.quantity_var, width=10).grid(row=1, column=1, sticky="w", padx=5)
        ttk.Button(product_frame, text="Add to Cart", command=self.add_to_cart).grid(row=1, column=2, padx=5)

        # --- Cart Treeview ---
        cart_frame = ttk.LabelFrame(main_frame, text="Shopping Cart", padding="10")
        cart_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        main_frame.grid_rowconfigure(2, weight=1) # Allow cart to expand
        main_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("name", "quantity", "price", "total")
        self.cart_tree = ttk.Treeview(cart_frame, columns=columns, show="headings", height=8)
        self.cart_tree.heading("name", text="Product Name")
        self.cart_tree.heading("quantity", text="Quantity")
        self.cart_tree.heading("price", text="Unit Price")
        self.cart_tree.heading("total", text="Total Price")
        self.cart_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Button(cart_frame, text="Remove Selected", command=self.remove_from_cart).pack(side=tk.TOP, padx=5, pady=5)

        # --- Totals and Payment ---
        summary_frame = ttk.LabelFrame(main_frame, text="3. Payment", padding="10")
        summary_frame.grid(row=3, column=0, sticky="ew", padx=5, pady=5)

        ttk.Label(summary_frame, text="Discount (EGP):").grid(row=0, column=2, sticky="e", padx=5)
        ttk.Entry(summary_frame, textvariable=self.discount_var, width=10).grid(row=0, column=3, sticky="w")
        
        self.total_label = ttk.Label(summary_frame, text="Total: EGP 0.00", font=("Arial", 12, "bold"))
        self.total_label.grid(row=1, column=2, columnspan=2, sticky="e", pady=10)
        
        self.discount_var.trace_add("write", self.update_totals)

        # --- Payment Method ---
        payment_frame = ttk.Frame(summary_frame)
        payment_frame.grid(row=0, column=0, rowspan=2, sticky="w")
        ttk.Radiobutton(payment_frame, text="Cash", variable=self.payment_method_var, value="Cash", command=self.toggle_installment_fields).pack(anchor="w")
        ttk.Radiobutton(payment_frame, text="Installment", variable=self.payment_method_var, value="Installment", command=self.toggle_installment_fields).pack(anchor="w")

        # --- Installment Details (Initially Hidden) ---
        self.installment_frame = ttk.LabelFrame(main_frame, text="Installment Details", padding="10")
        # Don't grid it yet, will be shown/hidden by toggle_installment_fields

        ttk.Label(self.installment_frame, text="Months (1-12):").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        ttk.Entry(self.installment_frame, textvariable=self.months_var, width=10).grid(row=0, column=1, sticky="w")
        ttk.Label(self.installment_frame, text="Down Payment (EGP):").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        ttk.Entry(self.installment_frame, textvariable=self.down_payment_var, width=10).grid(row=1, column=1, sticky="w")
        
        # --- Action Buttons ---
        action_frame = ttk.Frame(main_frame, padding="10")
        action_frame.grid(row=5, column=0, columnspan=2, sticky="ew")
        ttk.Button(action_frame, text="Submit Sale", command=self.submit_sale, style="Accent.TButton").pack(side=tk.RIGHT)
        ttk.Button(action_frame, text="Clear All", command=self.clear_all).pack(side=tk.RIGHT, padx=10)

        # Initial state
        self.toggle_installment_fields()

    # --- Event Handlers and Logic ---

    def update_customer_list(self):
        self.customer_combo['values'] = [f"{c['name']} (ID: {c['id']})" for c in self.customers]

    def update_product_list(self):
        self.product_combo['values'] = [f"{p['name']} ({p['brand']})" for p in self.products]

    def on_customer_select(self, event=None):
        selected_str = self.customer_var.get()
        cust_id = int(selected_str.split("ID: ")[1].replace(")", ""))
        self.selected_customer = next((c for c in self.customers if c['id'] == cust_id), None)
        if self.selected_customer:
            debt = self.selected_customer.get('total_debt', 0.0)
            self.customer_debt_label.config(text=f"Customer Debt: EGP {debt:.2f}")
        
    def on_product_select(self, event=None):
        selected_str = self.product_var.get()
        # Find product based on the unique name and brand combination
        selected_product = next((p for p in self.products if f"{p['name']} ({p['brand']})" == selected_str), None)
        if selected_product:
            price = selected_product.get('selling_price', 0.0)
            qty = selected_product.get('quantity', 0)
            self.product_details_label.config(text=f"Price: EGP {price:.2f} | Stock: {qty}")

    def add_to_cart(self):
        selected_str = self.product_var.get()
        product = next((p for p in self.products if f"{p['name']} ({p['brand']})" == selected_str), None)
        
        if not product:
            messagebox.showerror("Error", "Please select a product.")
            return

        if not validate_quantity(self.quantity_var.get()):
            messagebox.showerror("Error", "Please enter a valid quantity (> 0).")
            return
            
        quantity_to_add = int(self.quantity_var.get())
        if quantity_to_add > product['quantity']:
            messagebox.showerror("Stock Error", f"Not enough stock. Only {product['quantity']} available.")
            return

        # Check if product is already in cart, if so, update quantity
        for item in self.cart:
            if item['id'] == product['id']:
                item['quantity'] += quantity_to_add
                break
        else: # If loop finishes without break, product is not in cart
            cart_item = product.copy()
            cart_item['quantity'] = quantity_to_add
            self.cart.append(cart_item)
            
        self.update_cart_treeview()
        self.update_totals()

    def remove_from_cart(self):
        selected_items = self.cart_tree.selection()
        if not selected_items:
            messagebox.showerror("Error", "Please select an item from the cart to remove.")
            return
        
        for item_id in selected_items:
            product_name = self.cart_tree.item(item_id, 'values')[0]
            # Find and remove from self.cart list
            self.cart = [item for item in self.cart if item['name'] != product_name]
        
        self.update_cart_treeview()
        self.update_totals()

    def update_cart_treeview(self):
        # Clear existing items
        for i in self.cart_tree.get_children():
            self.cart_tree.delete(i)
        # Add items from self.cart
        for item in self.cart:
            total_price = item['quantity'] * item['selling_price']
            self.cart_tree.insert("", "end", values=(item['name'], item['quantity'], f"{item['selling_price']:.2f}", f"{total_price:.2f}"))

    def update_totals(self, *args):
        subtotal = sum(item['quantity'] * item['selling_price'] for item in self.cart)
        discount = self.discount_var.get()
        if discount < 0:
            discount = 0
            self.discount_var.set(0)
        
        total = subtotal - discount
        self.total_label.config(text=f"Total: EGP {total:.2f}")

    def toggle_installment_fields(self):
        if self.payment_method_var.get() == "Installment":
            self.installment_frame.grid(row=3, column=1, sticky="ew", padx=5, pady=5, rowspan=2)
        else:
            self.installment_frame.grid_remove()

    def clear_all(self):
        self.cart.clear()
        self.update_cart_treeview()
        self.discount_var.set(0.0)
        self.customer_var.set('')
        self.product_var.set('')
        self.quantity_var.set('1')
        self.payment_method_var.set('Cash')
        self.toggle_installment_fields()
        self.customer_debt_label.config(text="Customer Debt: EGP 0.00")
        self.product_details_label.config(text="Price: EGP 0.00 | Stock: 0")
        self.selected_customer = None

    def submit_sale(self):
        # --- Validations ---
        if not self.selected_customer:
            messagebox.showerror("Validation Error", "Please select a customer.")
            return
        if not self.cart:
            messagebox.showerror("Validation Error", "The shopping cart is empty.")
            return

        subtotal = sum(item['quantity'] * item['selling_price'] for item in self.cart)
        total_price = subtotal - self.discount_var.get()
        
        payment_method = self.payment_method_var.get()
        installments_plan = None
        
        if payment_method == "Installment":
            months_str = self.months_var.get()
            dp_str = self.down_payment_var.get()
            if not validate_months(months_str):
                messagebox.showerror("Validation Error", "Months must be an integer between 1 and 12.")
                return
            if not validate_down_payment(dp_str, total_price):
                messagebox.showerror("Validation Error", f"Down payment must be a number between 0 and {total_price:.2f}.")
                return
            
            months = int(months_str)
            down_payment = float(dp_str)
            installments_plan, final_total = calculate_installment_plan(total_price, down_payment, months)
            total_price = final_total # Update total price to include interest

        # --- Confirmation ---
        confirm_msg = f"Submit sale for {self.selected_customer['name']}?\n"
        confirm_msg += f"Total Amount: EGP {total_price:.2f}\n"
        confirm_msg += f"Payment Method: {payment_method}"
        if messagebox.askyesno("Confirm Sale", confirm_msg):
            try:
                record_sale(
                    customer_id=self.selected_customer['id'],
                    sale_date=datetime.today().strftime('%Y-%m-%d'),
                    total_amount=total_price,
                    discount=self.discount_var.get(),
                    payment_method=payment_method,
                    cart_items=self.cart,
                    installments=installments_plan, # Will be None for cash sales
                    down_payment=float(self.down_payment_var.get()) if payment_method == 'Installment' else 0
                )
                messagebox.showinfo("Success", "Sale recorded successfully!")
                self.load_data() # Reload data to reflect stock changes
                self.clear_all()
            except Exception as e:
                messagebox.showerror("Database Error", f"Failed to record sale: {e}")