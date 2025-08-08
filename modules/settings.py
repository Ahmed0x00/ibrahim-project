import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

class SettingsWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Settings")
        self.geometry("400x350")
        self.resizable(True, True)
        self.create_widgets()
        self.load_settings()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(frame, columns=("Key", "Value"), show="headings")
        self.tree.heading("Key", text="Key")
        self.tree.heading("Value", text="Value")
        self.tree.column("Key", width=120)
        self.tree.column("Value", width=180)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Edit Selected", command=self.edit_setting).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self.load_settings).pack(side=tk.LEFT, padx=5)

    def load_settings(self):
        self.tree.delete(*self.tree.get_children())
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT key, value FROM settings")
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
            conn.close()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def edit_setting(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a setting to edit.")
            return
        item = self.tree.item(selected[0])
        key, value = item['values']
        new_value = tk.simpledialog.askstring("Edit Setting", f"Enter new value for '{key}':", initialvalue=value)
        if new_value is None:
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("UPDATE settings SET value = ? WHERE key = ?", (new_value, key))
            conn.commit()
            conn.close()
            messagebox.showinfo("Updated", f"Setting '{key}' updated.")
            self.load_settings()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
