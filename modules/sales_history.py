import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class SalesHistoryWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Sales History")
        self.geometry("1100x600")
        self.resizable(True, True)
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        columns = ("Date", "Hour", "Minute", "Customer", "Phone", "Product", "Quantity", "Total Price", "Payment Type", "Months", "Down Payment", "Completed")
        self.history_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=90)
        self.history_tree.pack(fill=tk.BOTH, expand=True)
        self.load_selling_history()

    def load_selling_history(self):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute('''
                SELECT t.transaction_date, c.name, 
                    (SELECT GROUP_CONCAT(phone, ', ') FROM customer_phones WHERE customer_id = c.id) as phones,
                    p.name, t.quantity, t.total_price, t.payment_method, t.months, t.down_payment
                FROM transactions t
                JOIN products p ON t.product_id = p.id
                JOIN customers c ON t.customer_id = c.id
                ORDER BY t.transaction_date DESC
            ''')
            self.history_tree.delete(*self.history_tree.get_children())
            for row in cur.fetchall():
                date, customer, phone, product, quantity, total_price, payment_type, months, down_payment = row
                payment_type = payment_type.capitalize()
                # Extract hour and minute from transaction_date
                hour = ''
                minute = ''
                date_str = date
                if date and isinstance(date, str):
                    parts = date.split()
                    if len(parts) == 2:
                        date_str = parts[0]
                        time_parts = parts[1].split(':')
                        if len(time_parts) >= 2:
                            hour = time_parts[0]
                            minute = time_parts[1]
                # Completed logic
                if payment_type == 'Installment':
                    cur.execute('SELECT COUNT(*) FROM installments WHERE transaction_id = (SELECT id FROM transactions WHERE transaction_date = ? AND customer_id = (SELECT id FROM customers WHERE name = ?)) AND paid = 0', (date, customer))
                    unpaid = cur.fetchone()[0]
                    completed = 'Yes' if unpaid == 0 and months else 'No'
                else:
                    completed = 'Yes'  # All cash payments are completed
                self.history_tree.insert('', 'end', values=(date_str, hour, minute, customer, phone or '', product, quantity, total_price, payment_type, months or '', down_payment or '', completed))
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
