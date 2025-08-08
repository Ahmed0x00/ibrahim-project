import tkinter as tk
from tkinter import ttk, messagebox
import os
from modules.inventory import InventoryWindow
from modules.customers import CustomersWindow
from modules.selling import SellingWindow
from modules.reports import ReportsWindow
from modules.backup import BackupWindow
from modules.sales_history import SalesHistoryWindow  # Updated import

MODULES = [
    ("Inventory", "Open Inventory Module"),
    ("Customers", "Open Customers Module"),
    ("Selling", "Open Selling Module"),
    ("Sales History", "View Sales History"),
    ("Reports", "Open Reports Module"),
    ("Backup", "Open Backup Module"),  # Renamed from Price Checker
]

def not_implemented(name):
    messagebox.showinfo("Not Implemented", f"{name} is not implemented yet.")

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Offline Business Management System")
        self.geometry("600x400")
        self.resizable(False, False)
        self.create_widgets()
        self.inventory_window = None
        self.customers_window = None
        self.selling_window = None
        self.sales_history_window = None
        self.reports_window = None
        self.backup_window = None
        self.settings_window = None

    def create_widgets(self):
        title = ttk.Label(self, text="Business Management System", font=("Arial", 20, "bold"))
        title.pack(pady=20)
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)
        tooltips = {
            "Inventory": "Manage products and stock",
            "Customers": "Manage customer accounts",
            "Selling": "Record sales and installments. Tip: Use Tab/Enter to quickly move between fields.",
            "Sales History": "View all sales history",
            "Reports": "View and export business reports",
            "Backup": "Backup and restore your data",
            "Settings": "Application settings"
        }
        for i, (mod, desc) in enumerate(MODULES):
            if mod == "Inventory":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_inventory)
            elif mod == "Customers":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_customers)
            elif mod == "Selling":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_selling)
                btn.bind('<Return>', lambda e: self.open_selling())
            elif mod == "Sales History":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_sales_history)
            elif mod == "Reports":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_reports)
            elif mod == "Backup":
                btn = ttk.Button(btn_frame, text=mod, width=25, command=self.open_backup)
            else:
                btn = ttk.Button(btn_frame, text=mod, width=25, command=lambda m=mod: not_implemented(m))
            btn.grid(row=i, column=0, pady=5, padx=10)
            # Add tooltip
            btn.bind("<Enter>", lambda e, t=tooltips.get(mod, ""): self.show_tooltip(e, t))
            btn.bind("<Leave>", self.hide_tooltip)
        # Add Settings button
        settings_btn = ttk.Button(btn_frame, text="Settings", width=25, command=self.open_settings)
        settings_btn.grid(row=len(MODULES), column=0, pady=5, padx=10)
        settings_btn.bind("<Enter>", lambda e: self.show_tooltip(e, tooltips["Settings"]))
        settings_btn.bind("<Leave>", self.hide_tooltip)
        settings_btn.bind('<Return>', lambda e: self.open_settings())
        # Footer bar with version and keyboard tip
        footer = ttk.Label(self, text="Business Management System v1.0  |  Tip: Use Tab/Enter to navigate and activate modules", font=("Arial", 10))
        footer.pack(side=tk.BOTTOM, pady=5)
        self.tooltip = None

    def show_tooltip(self, event, text):
        if text:
            x = event.widget.winfo_rootx() + 50
            y = event.widget.winfo_rooty() + 20
            self.tooltip = tk.Toplevel(self)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.geometry(f"+{x}+{y}")
            label = ttk.Label(self.tooltip, text=text, background="#ffffe0", relief="solid", borderwidth=1, font=("Arial", 10))
            label.pack(ipadx=5, ipady=2)

    def hide_tooltip(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None

    def open_inventory(self):
        if self.inventory_window is None or not self.inventory_window.winfo_exists():
            self.inventory_window = InventoryWindow(self)
        else:
            self.inventory_window.lift()

    def open_customers(self):
        if self.customers_window is None or not self.customers_window.winfo_exists():
            self.customers_window = CustomersWindow(self)
        else:
            self.customers_window.lift()
    def open_selling(self):
        if self.selling_window is None or not self.selling_window.winfo_exists():
            self.selling_window = SellingWindow(self)
        else:
            self.selling_window.lift()
    def open_sales_history(self):
        if self.sales_history_window is None or not self.sales_history_window.winfo_exists():
            self.sales_history_window = SalesHistoryWindow(self)
        else:
            self.sales_history_window.lift()
    def open_reports(self):
        if self.reports_window is None or not self.reports_window.winfo_exists():
            self.reports_window = ReportsWindow(self)
        else:
            self.reports_window.lift()
    def open_backup(self):
        if self.backup_window is None or not self.backup_window.winfo_exists():
            self.backup_window = BackupWindow(self)
        else:
            self.backup_window.lift()
    def open_settings(self):
        from modules.settings import SettingsWindow
        if not hasattr(self, 'settings_window') or self.settings_window is None or not self.settings_window.winfo_exists():
            self.settings_window = SettingsWindow(self)
        else:
            self.settings_window.lift()

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()