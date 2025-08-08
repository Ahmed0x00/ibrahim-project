import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class FinanceWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Finance Module")
        self.geometry("600x500")
        self.resizable(True, True)
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        # Inputs
        ttk.Label(frame, text="Total Price:").grid(row=0, column=0, sticky='e')
        self.total_price_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.total_price_var).grid(row=0, column=1, pady=5)
        ttk.Label(frame, text="Down Payment:").grid(row=1, column=0, sticky='e')
        self.down_payment_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.down_payment_var).grid(row=1, column=1, pady=5)
        ttk.Label(frame, text="Number of Installments (max 12):").grid(row=2, column=0, sticky='e')
        self.installments_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.installments_var).grid(row=2, column=1, pady=5)
        ttk.Label(frame, text="First Payment Date (YYYY-MM-DD):").grid(row=3, column=0, sticky='e')
        self.first_date_var = tk.StringVar(value=datetime.today().strftime('%Y-%m-%d'))
        ttk.Entry(frame, textvariable=self.first_date_var).grid(row=3, column=1, pady=5)
        ttk.Button(frame, text="Calculate", command=self.calculate).grid(row=4, column=0, columnspan=2, pady=10)
        # Output labels
        self.principal_label = ttk.Label(frame, text="Principal: ...")
        self.principal_label.grid(row=5, column=0, columnspan=2, sticky='w', pady=2)
        self.total_interest_label = ttk.Label(frame, text="Total Interest: ...")
        self.total_interest_label.grid(row=6, column=0, columnspan=2, sticky='w', pady=2)
        self.total_with_interest_label = ttk.Label(frame, text="Total with Interest: ...")
        self.total_with_interest_label.grid(row=7, column=0, columnspan=2, sticky='w', pady=2)
        self.installment_amount_label = ttk.Label(frame, text="Installment Amount: ...")
        self.installment_amount_label.grid(row=8, column=0, columnspan=2, sticky='w', pady=2)
        # Table
        self.tree = ttk.Treeview(self, columns=("#", "Due Date", "Installment Amount", "Remaining Principal"), show="headings")
        for col in ("#", "Due Date", "Installment Amount", "Remaining Principal"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def calculate(self):
        total_price = self.total_price_var.get().strip()
        down_payment = self.down_payment_var.get().strip()
        installments = self.installments_var.get().strip()
        first_date = self.first_date_var.get().strip()
        # Validation
        try:
            total_price = float(total_price)
            if total_price <= 0:
                messagebox.showerror("Input Error", "Total price must be a positive number.")
                return
        except ValueError:
            messagebox.showerror("Input Error", "Total price must be a number.")
            return
        try:
            down_payment = float(down_payment) if down_payment else 0.0
            if down_payment < 0:
                messagebox.showerror("Input Error", "Down payment cannot be negative.")
                return
            if down_payment > total_price:
                messagebox.showerror("Input Error", "Down payment cannot exceed total price.")
                return
        except ValueError:
            messagebox.showerror("Input Error", "Down payment must be a number.")
            return
        try:
            installments = int(installments)
            if installments < 1 or installments > 12:
                messagebox.showerror("Input Error", "Installments must be between 1 and 12.")
                return
        except ValueError:
            messagebox.showerror("Input Error", "Number of installments must be an integer.")
            return
        try:
            first_due = datetime.strptime(first_date, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Input Error", "First payment date must be in YYYY-MM-DD format.")
            return
        principal = total_price - down_payment
        total_interest = principal * 0.02 * installments
        total_with_interest = principal + total_interest
        installment_amount = round(total_with_interest / installments, 2)
        self.principal_label.config(text=f"Principal: {principal:.2f}")
        self.total_interest_label.config(text=f"Total Interest: {total_interest:.2f}")
        self.total_with_interest_label.config(text=f"Total with Interest: {total_with_interest:.2f}")
        self.installment_amount_label.config(text=f"Installment Amount: {installment_amount:.2f}")
        remaining = total_with_interest
        self.tree.delete(*self.tree.get_children())
        for i in range(1, installments + 1):
            due_date = (first_due + timedelta(days=30*(i-1))).strftime('%Y-%m-%d')
            if i == installments:
                inst_amt = round(remaining, 2)
            else:
                inst_amt = installment_amount
            next_remaining = max(0, round(remaining - inst_amt, 2))
            self.tree.insert('', 'end', values=(i, due_date, f"{inst_amt:.2f}", f"{next_remaining:.2f}"))
            remaining = next_remaining 