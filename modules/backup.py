import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import shutil
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
BACKUP_DIR = os.path.join(os.path.dirname(__file__), '../backups')

class BackupWindow(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Backup & Restore")
        self.geometry("400x300")
        self.resizable(True, True)
        self.last_backup = self.automatic_backup()
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self)
        frame.pack(padx=20, pady=40, fill=tk.BOTH, expand=True)
        ttk.Button(frame, text="Export Backup", command=self.export_backup, width=25).pack(pady=10)
        ttk.Button(frame, text="Import Backup", command=self.import_backup, width=25).pack(pady=10)
        ttk.Label(frame, text="Export: Save a copy of your data.\nImport: Restore from a backup file.").pack(pady=10)
        self.last_backup_label = ttk.Label(frame, text=f"Last auto-backup: {self.last_backup}" if self.last_backup else "No backup yet.")
        self.last_backup_label.pack(pady=10)

    def automatic_backup(self):
        try:
            if not os.path.exists(BACKUP_DIR):
                os.makedirs(BACKUP_DIR)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = os.path.join(BACKUP_DIR, f'backup_{timestamp}.db')
            shutil.copy2(DB_PATH, backup_file)
            return backup_file
        except Exception as e:
            return None

    def export_backup(self):
        dest = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("SQLite DB", "*.db"), ("All Files", "*.*")], title="Export Backup")
        if not dest:
            return
        confirm = messagebox.askyesno("Confirm Export", f"Export backup to {dest}? Continue?")
        if not confirm:
            return
        try:
            shutil.copy2(DB_PATH, dest)
            messagebox.showinfo("Success", f"Backup exported to {dest}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export backup: {str(e)}")

    def import_backup(self):
        src = filedialog.askopenfilename(filetypes=[("SQLite DB", "*.db"), ("All Files", "*.*")], title="Import Backup")
        if not src:
            return
        confirm = messagebox.askyesno("Confirm Import", "Importing a backup will overwrite your current data. Continue?")
        if not confirm:
            return
        try:
            shutil.copy2(src, DB_PATH)
            messagebox.showinfo("Success", "Backup imported. Please restart the application.")
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import backup: {str(e)}")