import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import os
import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class CustomersWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Customer Accounts")
        self.geometry("700x400")
        self.resizable(True, True)
        self.create_widgets()
        self.load_customers()
        self.tree.bind('<Double-1>', self.show_customer_profile)

    def create_widgets(self):
        title = ttk.Label(self, text="Customers", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        columns = ("ID", "Name", "Phone(s)", "Address", "National ID", "Total Debt")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=5)
        ttk.Button(btn_frame, text="Add Customer", command=self.add_customer).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Remove Customer", command=self.remove_customer).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Search", command=self.search_customer).grid(row=0, column=2, padx=5)

    def db_connect(self):
        return sqlite3.connect(DB_PATH)

    # In modules/customers.py, replace the entire load_customers function.

    def load_customers(self):
        self.tree.delete(*self.tree.get_children())
        try:
            conn = self.db_connect()
            cur = conn.cursor()
            
            # --- FIX IS HERE ---
            # This query now calculates the debt live, just like the selling window.
            # It ignores the incorrect 'total_debt' column and sums up the actual unpaid installments.
            cur.execute('''
                SELECT 
                    c.id, 
                    c.name, 
                    GROUP_CONCAT(cp.phone, ', '), 
                    c.address, 
                    c.national_id, 
                    COALESCE((
                        SELECT SUM(i.amount) 
                        FROM installments i
                        JOIN transactions t ON i.transaction_id = t.id
                        WHERE t.customer_id = c.id AND i.paid = 0
                    ), 0.0) as calculated_debt
                FROM customers c 
                LEFT JOIN customer_phones cp ON c.id = cp.customer_id
                GROUP BY c.id
                ORDER BY c.name
            ''')
            
            for row in cur.fetchall():
                # Format the debt to two decimal places for display
                formatted_row = list(row)
                formatted_row[5] = f"{row[5]:.2f}"
                self.tree.insert('', 'end', values=formatted_row)
                
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))


    def add_customer(self):
        AddCustomerDialog(self)

    def remove_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a customer to remove.")
            return
        item = self.tree.item(selected[0])
        customer_id = item['values'][0]
        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete customer ID {customer_id}?")
        if not confirm:
            return
        try:
            conn = self.db_connect()
            cur = conn.cursor()
            cur.execute("DELETE FROM customer_phones WHERE customer_id = ?", (customer_id,))
            cur.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Customer deleted.")
            self.load_customers()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def show_customer_profile(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        customer_id = item['values'][0]
        CustomerProfileDialog(self, customer_id)

    def search_customer(self):
        SearchCustomerDialog(self)

class AddCustomerDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Add Customer")
        self.geometry("400x350")
        self.resizable(True, True)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        # Name
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky='e')
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var).grid(row=0, column=1, pady=5)
        # Phones
        ttk.Label(frame, text="Phone(s):").grid(row=1, column=0, sticky='e')
        self.phones_var = tk.StringVar()
        phone_entry = ttk.Entry(frame, textvariable=self.phones_var)
        phone_entry.grid(row=1, column=1, pady=5)
        phone_entry.bind('<KeyRelease>', self.validate_phone_input)
        # Address
        ttk.Label(frame, text="Address:").grid(row=2, column=0, sticky='e')
        self.address_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.address_var).grid(row=2, column=1, pady=5)
        # National ID
        ttk.Label(frame, text="National ID:").grid(row=3, column=0, sticky='e')
        self.national_id_var = tk.StringVar()
        national_id_entry = ttk.Entry(frame, textvariable=self.national_id_var)
        national_id_entry.grid(row=3, column=1, pady=5)
        national_id_entry.bind('<KeyRelease>', self.validate_national_id_input)
        # Notes
        ttk.Label(frame, text="Notes:").grid(row=4, column=0, sticky='e')
        self.notes_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.notes_var).grid(row=4, column=1, pady=5)
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Add", command=self.submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def validate_phone_input(self, event=None):
        value = self.phones_var.get()
        # Allow comma and spaces for multiple phones, but only digits otherwise
        for part in value.split(','):
            if part.strip() and not part.strip().isdigit():
                messagebox.showerror("Input Error", "Phone numbers must be digits only.")
                self.phones_var.set(''.join([c for c in value if c.isdigit() or c in ', ']))
                break

    def validate_national_id_input(self, event=None):
        value = self.national_id_var.get()
        if value and not value.isdigit():
            messagebox.showerror("Input Error", "National ID must be digits only.")
            self.national_id_var.set(''.join([c for c in value if c.isdigit()]))

    def submit(self):
        name = self.name_var.get().strip()
        phones = self.phones_var.get().strip()
        address = self.address_var.get().strip()
        national_id = self.national_id_var.get().strip()
        notes = self.notes_var.get().strip()
        # Validation: required fields
        if not name or not national_id or not phones:
            messagebox.showerror("Input Error", "Name, National ID, and at least one phone number are required.")
            return
        # Validation: national id must be 11 digits
        if not national_id.isdigit() or len(national_id) != 11:
            messagebox.showerror("Input Error", "National ID must be exactly 11 digits.")
            return
        # Validation: phone numbers must be digits and 10-15 digits each
        for phone in [p.strip() for p in phones.split(',') if p.strip()]:
            if not phone.isdigit() or not (10 <= len(phone) <= 15):
                messagebox.showerror("Input Error", "Each phone number must be 10-15 digits.")
                return
        # Validation: duplicate check
        try:
            import sqlite3, os
            DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            # Check for duplicate national id
            cur.execute("SELECT id FROM customers WHERE national_id = ?", (national_id,))
            if cur.fetchone():
                messagebox.showerror("Duplicate", "Customer with this National ID already exists.")
                conn.close()
                return
            # Check for duplicate phone
            for phone in [p.strip() for p in phones.split(',') if p.strip()]:
                cur.execute("SELECT id FROM customer_phones WHERE phone = ?", (phone,))
                if cur.fetchone():
                    messagebox.showerror("Duplicate", f"Customer with phone number {phone} already exists.")
                    conn.close()
                    return
            # Insert customer
            cur.execute("INSERT INTO customers (name, address, national_id, notes) VALUES (?, ?, ?, ?)",
                        (name, address, national_id, notes))
            customer_id = cur.lastrowid
            # Insert phones (comma-separated)
            for phone in [p.strip() for p in phones.split(',') if p.strip()]:
                cur.execute("INSERT INTO customer_phones (customer_id, phone) VALUES (?, ?)", (customer_id, phone))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Customer added successfully.")
            # Insert only the new customer into the treeview if possible
            if hasattr(self.master, 'tree'):
                # Fetch the newly added customer with phones
                try:
                    conn = sqlite3.connect(DB_PATH)
                    cur = conn.cursor()
                    cur.execute('''
                        SELECT c.id, c.name, GROUP_CONCAT(cp.phone, ', '), c.address, c.national_id, c.total_debt
                        FROM customers c LEFT JOIN customer_phones cp ON c.id = cp.customer_id
                        WHERE c.id = ?
                        GROUP BY c.id
                    ''', (customer_id,))
                    row = cur.fetchone()
                    if row:
                        self.master.load_customers()
                    conn.close()
                except Exception as e:
                    messagebox.showerror("Database Error", str(e))
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e)) 

# In modules/customers.py, replace the entire CustomerProfileDialog class.

class CustomerProfileDialog(tk.Toplevel):
    def __init__(self, master, customer_id):
        super().__init__(master)
        self.title("Customer Profile")
        self.geometry("600x550") # Adjusted size
        self.resizable(True, True)
        self.customer_id = customer_id
        self.master = master # To call refresh
        
        self.create_widgets()
        self.load_profile()

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Customer Details ---
        info_frame = ttk.LabelFrame(main_frame, text="Customer Details", padding="10")
        info_frame.pack(fill=tk.X, pady=5)
        
        self.name_label = ttk.Label(info_frame, text="Name: ...", font=("Arial", 12, "bold"))
        self.name_label.grid(row=0, column=0, columnspan=2, sticky='w', pady=2)
        
        self.address_label = ttk.Label(info_frame, text="Address: ...")
        self.address_label.grid(row=1, column=0, sticky='w')
        self.nid_label = ttk.Label(info_frame, text="National ID: ...")
        self.nid_label.grid(row=1, column=1, sticky='w', padx=20)
        
        self.phones_label = ttk.Label(info_frame, text="Phones: ...")
        self.phones_label.grid(row=2, column=0, sticky='w')
        self.notes_label = ttk.Label(info_frame, text="Notes: ...")
        self.notes_label.grid(row=2, column=1, sticky='w', padx=20)
        
        self.debt_label = ttk.Label(info_frame, text="Total Debt: ...", font=("Arial", 10, "bold"), foreground="red")
        self.debt_label.grid(row=3, column=0, columnspan=2, sticky='w', pady=5)

        # --- Installment History ---
        history_frame = ttk.LabelFrame(main_frame, text="Installment History", padding="10")
        history_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # The Treeview now shows INSTALLMENTS
        columns = ("ID", "Due Date", "Amount", "Status", "Product")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings")
        for col, width in zip(columns, (40, 100, 100, 80, 150)):
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=width, anchor='center')
        
        # Color coding for paid/unpaid
        self.history_tree.tag_configure('paid', background='#c8e6c9') # Light green
        self.history_tree.tag_configure('unpaid', background='#ffcdd2') # Light red
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Add a scrollbar
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        # --- Action Button ---
        ttk.Button(main_frame, text="Mark Selected Installment as Paid", command=self.mark_as_paid, style="Accent.TButton").pack(pady=10)

    def load_profile(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            # Get customer details
            cur.execute('SELECT name, address, national_id, total_debt, notes FROM customers WHERE id = ?', (self.customer_id,))
            customer_data = cur.fetchone()
            # Get all phone numbers
            cur.execute('SELECT phone FROM customer_phones WHERE customer_id = ?', (self.customer_id,))
            phones = ", ".join([row[0] for row in cur.fetchall()])
            
            if customer_data:
                self.name_label.config(text=f"Name: {customer_data[0]}")
                self.address_label.config(text=f"Address: {customer_data[1] or 'N/A'}")
                self.nid_label.config(text=f"National ID: {customer_data[2]}")
                self.debt_label.config(text=f"Total Debt: {customer_data[3]:.2f} EGP")
                self.notes_label.config(text=f"Notes: {customer_data[4] or 'N/A'}")
                self.phones_label.config(text=f"Phones: {phones or 'N/A'}")

            # Get installment history
            cur.execute('''
                SELECT i.id, i.due_date, i.amount, i.paid, p.name
                FROM installments i
                JOIN transactions t ON i.transaction_id = t.id
                JOIN products p ON t.product_id = p.id
                WHERE t.customer_id = ?
                ORDER BY i.due_date ASC
            ''', (self.customer_id,))
            
            self.history_tree.delete(*self.history_tree.get_children())
            for row in cur.fetchall():
                status = "Paid" if row[3] == 1 else "Unpaid"
                tag = "paid" if row[3] == 1 else "unpaid"
                # Display: ID, Due Date, Amount, Status, Product Name
                self.history_tree.insert('', 'end', values=(row[0], row[1], f"{row[2]:.2f}", status, row[4]), tags=(tag,))
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def mark_as_paid(self):
        selected_item = self.history_tree.selection()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select an installment to mark as paid.")
            return

        item_values = self.history_tree.item(selected_item[0], 'values')
        installment_id = item_values[0]
        installment_amount = float(item_values[2])
        status = item_values[3]
        
        if status == "Paid":
            messagebox.showinfo("Already Paid", "This installment has already been marked as paid.")
            return

        if not messagebox.askyesno("Confirm Payment", f"Mark installment ID {installment_id} (Amount: {installment_amount:.2f}) as paid?"):
            return

        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("BEGIN TRANSACTION")
            
            # 1. Update the installment record
            cur.execute("UPDATE installments SET paid = 1, paid_date = ? WHERE id = ?", (datetime.now().strftime('%Y-%m-%d'), installment_id))
            
            # 2. Decrease the customer's total debt
            cur.execute("UPDATE customers SET total_debt = total_debt - ? WHERE id = ?", (installment_amount, self.customer_id))

            conn.commit()
            messagebox.showinfo("Success", "Payment recorded successfully!")
            
            # Refresh both this profile window and the main customers window
            self.load_profile()
            self.master.load_customers()

        except sqlite3.Error as e:
            conn.rollback()
            messagebox.showerror("Database Error", f"Failed to record payment: {e}")
        finally:
            if conn:
                conn.close()

class SearchCustomerDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Search Customer")
        self.geometry("400x200")
        self.resizable(True, True)
        self.master = master
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky='e')
        self.name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.name_var).grid(row=0, column=1, pady=5)
        ttk.Label(frame, text="Phone:").grid(row=1, column=0, sticky='e')
        self.phone_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.phone_var).grid(row=1, column=1, pady=5)
        ttk.Label(frame, text="National ID:").grid(row=2, column=0, sticky='e')
        self.nid_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.nid_var).grid(row=2, column=1, pady=5)
        ttk.Button(frame, text="Search", command=self.search).grid(row=3, column=0, columnspan=2, pady=10)

    def search(self):
        name = self.name_var.get().strip().lower()
        phone = self.phone_var.get().strip()
        nid = self.nid_var.get().strip()
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            query = '''
                SELECT c.id, c.name, GROUP_CONCAT(cp.phone, ', '), c.address, c.national_id, c.total_debt
                FROM customers c LEFT JOIN customer_phones cp ON c.id = cp.customer_id
                WHERE 1=1
            '''
            params = []
            if name:
                query += " AND LOWER(c.name) LIKE ?"
                params.append(f"%{name}%")
            if phone:
                query += " AND cp.phone LIKE ?"
                params.append(f"%{phone}%")
            if nid:
                query += " AND c.national_id LIKE ?"
                params.append(f"%{nid}%")
            query += " GROUP BY c.id"
            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()
            self.master.tree.delete(*self.master.tree.get_children())
            for row in rows:
                self.master.tree.insert('', 'end', values=row)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))