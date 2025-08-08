import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
from datetime import datetime, date
from fpdf import FPDF

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class PDF(FPDF):
    """Custom PDF class to handle headers and footers."""
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Business Analytical Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

class ReportsWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Analytical Reports")
        self.geometry("900x700")
        # Store data to avoid re-querying for PDF export
        self.report_data = {}
        self.create_widgets()
        # Generate a report for the current month when the window opens
        self.generate_and_update_report() 

    def _db_query(self, query, params=()):
        """Helper to run database queries."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(query, params)
            rows = cur.fetchall()
            conn.close()
            return rows
        except sqlite3.Error as e:
            messagebox.showerror("Database Query Error", f"An error occurred in a query: {e}")
            return []

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- 1. Controls Frame ---
        controls_frame = ttk.LabelFrame(main_frame, text="Select Report Period", padding="10")
        controls_frame.pack(fill=tk.X)
        
        today = date.today()
        start_of_month = today.replace(day=1)
        
        ttk.Label(controls_frame, text="Start Date:").grid(row=0, column=0, padx=5, pady=5)
        self.start_date_var = tk.StringVar(value=start_of_month.strftime('%Y-%m-%d'))
        ttk.Entry(controls_frame, textvariable=self.start_date_var).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(controls_frame, text="End Date:").grid(row=0, column=2, padx=5, pady=5)
        self.end_date_var = tk.StringVar(value=today.strftime('%Y-%m-%d'))
        ttk.Entry(controls_frame, textvariable=self.end_date_var).grid(row=0, column=3, padx=5, pady=5)

        # FIX: Single button to generate the report and then export it.
        ttk.Button(controls_frame, text="Generate & Export Report", command=self.generate_and_export, style="Accent.TButton").grid(row=0, column=4, padx=20, pady=5)

        # --- 2. KPIs Frame ---
        kpi_frame = ttk.LabelFrame(main_frame, text="Dashboard", padding="10")
        kpi_frame.pack(fill=tk.X, pady=10)
        self.kpi_labels = {
            "Total Sales": ttk.Label(kpi_frame, font=("Arial", 10, "bold")),
            "Total Profit": ttk.Label(kpi_frame, font=("Arial", 10, "bold"), foreground="green"),
            "Cash Sales": ttk.Label(kpi_frame),
            "Installment Sales": ttk.Label(kpi_frame),
            "Transactions": ttk.Label(kpi_frame),
            "New Debt Issued": ttk.Label(kpi_frame, foreground="red"),
        }
        self.kpi_labels["Total Sales"].grid(row=0, column=0, padx=10, pady=2, sticky='w')
        self.kpi_labels["Total Profit"].grid(row=0, column=1, padx=10, pady=2, sticky='w')
        self.kpi_labels["Transactions"].grid(row=0, column=2, padx=10, pady=2, sticky='w')
        self.kpi_labels["Cash Sales"].grid(row=1, column=0, padx=10, pady=2, sticky='w')
        self.kpi_labels["Installment Sales"].grid(row=1, column=1, padx=10, pady=2, sticky='w')
        self.kpi_labels["New Debt Issued"].grid(row=1, column=2, padx=10, pady=2, sticky='w')

        # --- 3. Notebook (Tabbed Interface) ---
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        self.summary_tree_top_products = self.add_tab_with_treeview(notebook, "📊 Summary", "Top Selling Products", ("Product", "Quantity Sold", "Total Value"))
        self.summary_tree_top_customers = self.add_tab_with_treeview(notebook, "📊 Summary", "Top Customers by Value", ("Customer", "Purchases", "Total Value"), add_to_existing_tab=True, parent_tab=notebook.tabs()[-1])
        self.details_tree = self.add_tab_with_treeview(notebook, "🧾 All Transactions", "All Transactions", ("Date", "Customer", "Product", "Qty", "Total", "Payment"))
        self.profit_tree = self.add_tab_with_treeview(notebook, "💰 Profit Breakdown", "Profit Breakdown", ("Date", "Product", "Qty", "Sale Price", "Cost", "Profit"))

    def add_tab_with_treeview(self, notebook, tab_name, label_text, columns, add_to_existing_tab=False, parent_tab=None):
        """Helper to create tabs and treeviews, reducing repeated code."""
        if add_to_existing_tab:
            frame = self.nametowidget(parent_tab)
        else:
            frame = ttk.Frame(notebook, padding="10")
            notebook.add(frame, text=tab_name)
        
        ttk.Label(frame, text=label_text, font=("Arial", 10, "bold")).pack(anchor='w', pady=(10,0) if add_to_existing_tab else 0)
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor='center')
        tree.pack(fill=tk.BOTH, expand=True, pady=5)
        return tree

    def generate_and_update_report(self, export=False):
        """Main function to query the DB, store data, and update the UI."""
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        date_range = (f"{start_date} 00:00:00", f"{end_date} 23:59:59")

        # --- FIX: All queries are now complete and correct ---
        kpi_query = """SELECT COALESCE(SUM(total_price),0), COALESCE(SUM(CASE WHEN payment_method='cash' THEN total_price ELSE 0 END),0), COALESCE(SUM(CASE WHEN payment_method='installment' THEN total_price ELSE 0 END),0), COALESCE(SUM(CASE WHEN payment_method='installment' THEN total_price - down_payment ELSE 0 END),0), COUNT(id) FROM transactions WHERE transaction_date BETWEEN ? AND ?"""
        top_prod_query = """SELECT p.name, SUM(t.quantity), SUM(t.total_price) FROM transactions t JOIN products p ON t.product_id = p.id WHERE t.transaction_date BETWEEN ? AND ? GROUP BY p.name ORDER BY SUM(t.total_price) DESC LIMIT 10"""
        top_cust_query = """SELECT c.name, COUNT(t.id), SUM(t.total_price) FROM transactions t JOIN customers c ON t.customer_id = c.id WHERE t.transaction_date BETWEEN ? AND ? GROUP BY c.name ORDER BY SUM(t.total_price) DESC LIMIT 10"""
        details_query = """SELECT strftime('%Y-%m-%d',t.transaction_date), c.name, p.name, t.quantity, t.total_price, t.payment_method FROM transactions t JOIN customers c ON t.customer_id=c.id JOIN products p ON t.product_id=p.id WHERE t.transaction_date BETWEEN ? AND ? ORDER BY t.transaction_date DESC"""
        profit_query = """SELECT strftime('%Y-%m-%d',t.transaction_date), p.name, t.quantity, t.total_price, (p.buying_price*t.quantity), (t.total_price-(p.buying_price*t.quantity)) FROM transactions t JOIN products p ON t.product_id=p.id WHERE t.transaction_date BETWEEN ? AND ? ORDER BY t.transaction_date DESC"""

        # Store all results
        self.report_data['kpi'] = self._db_query(kpi_query, date_range)
        self.report_data['top_products'] = self._db_query(top_prod_query, date_range)
        self.report_data['top_customers'] = self._db_query(top_cust_query, date_range)
        self.report_data['details'] = self._db_query(details_query, date_range)
        self.report_data['profit'] = self._db_query(profit_query, date_range)
        self.report_data['date_range'] = (start_date, end_date)

        # Update UI from stored data
        if self.report_data['kpi']:
            total_sales, cash_sales, inst_sales, new_debt, trans_count = self.report_data['kpi'][0]
            self.kpi_labels["Total Sales"].config(text=f"Total Sales: {total_sales:.2f} EGP")
            self.kpi_labels["Cash Sales"].config(text=f"Cash Sales: {cash_sales:.2f} EGP")
            self.kpi_labels["Installment Sales"].config(text=f"Installment Sales: {inst_sales:.2f} EGP")
            self.kpi_labels["New Debt Issued"].config(text=f"New Debt Issued: {new_debt:.2f} EGP")
            self.kpi_labels["Transactions"].config(text=f"Transactions: {trans_count}")
        
        total_profit = sum(row[5] for row in self.report_data['profit'])
        self.kpi_labels["Total Profit"].config(text=f"Estimated Profit: {total_profit:.2f} EGP")

        self.populate_treeview(self.summary_tree_top_products, self.report_data['top_products'])
        self.populate_treeview(self.summary_tree_top_customers, self.report_data['top_customers'])
        self.populate_treeview(self.details_tree, self.report_data['details'])
        self.populate_treeview(self.profit_tree, self.report_data['profit'])

        if export:
            self.export_pdf()

    def generate_and_export(self):
        """Called by the button to both update the screen and then export."""
        self.generate_and_update_report(export=True)

    def populate_treeview(self, tree, rows):
        tree.delete(*tree.get_children())
        for row in rows:
            formatted_row = [f"{item:.2f}" if isinstance(item, (int, float)) else item for item in row]
            tree.insert('', 'end', values=formatted_row)
            
    def export_pdf(self):
        start_date, end_date = self.report_data['date_range']
        filepath = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF Documents", "*.pdf")],
            initialfile=f"Report_{start_date}_to_{end_date}.pdf")
        if not filepath:
            messagebox.showinfo("Cancelled", "PDF export was cancelled.")
            return

        pdf = PDF()
        pdf.add_page()
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, f"Report for period: {start_date} to {end_date}", 0, 1, 'C')
        pdf.ln(10)

        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, "Period Summary", 0, 1)
        pdf.set_font('Arial', '', 10)
        for label in self.kpi_labels.values():
            pdf.cell(0, 8, label.cget("text"), 0, 1)
        pdf.ln(10)
        
        self.write_treeview_to_pdf(pdf, "Top Selling Products", self.summary_tree_top_products)
        self.write_treeview_to_pdf(pdf, "Top Customers by Value", self.summary_tree_top_customers)
        pdf.add_page()
        self.write_treeview_to_pdf(pdf, "Profit Breakdown per Transaction", self.profit_tree)
        pdf.add_page()
        self.write_treeview_to_pdf(pdf, "All Transactions", self.details_tree)
        
        try:
            pdf.output(filepath)
            messagebox.showinfo("Success", f"Report successfully exported to\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to save PDF: {e}")

    def write_treeview_to_pdf(self, pdf, title, tree):
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, title, 0, 1)
        pdf.ln(2)

        pdf.set_font('Arial', 'B', 9)
        pdf.set_fill_color(220, 220, 220)
        columns = tree['columns']
        col_widths = [int(tree.column(col, "width")) for col in columns]
        # Normalize widths for PDF page (190mm usable width)
        total_width = sum(col_widths)
        pdf_widths = [(w / total_width) * 190 for w in col_widths]
        
        for i, col in enumerate(columns):
            pdf.cell(pdf_widths[i], 8, col, 1, 0, 'C', 1)
        pdf.ln()

        pdf.set_font('Arial', '', 8)
        for row_id in tree.get_children():
            row_values = tree.item(row_id)['values']
            for i, val in enumerate(row_values):
                pdf.cell(pdf_widths[i], 7, str(val), 1)
            pdf.ln()
        pdf.ln(10)