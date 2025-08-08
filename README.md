# Offline Business Management System

A modular offline desktop application for inventory, customer accounts, sales, finance, and reporting. Built with Python, Tkinter, and SQLite3.

## Modules
- **Inventory Management**: Add, edit, search, and track products and history.
- **Customer Accounts**: Manage customers, debts, and purchase/installment history.
- **Finance**: Installment plan calculator with interest.
- **Selling**: Record sales, assign payment plans, and apply discounts.
- **Reports**: Inventory value, sales, breakdowns, and more.
- **Data Security & Backup**: Automated export/import of key data.

## Tech Stack
- Python 3.x
- Tkinter (GUI)
- SQLite3 (Database)

## Getting Started
1. Run `main.py` to launch the application.
2. All data is stored locally in the `db/` folder.
3. Backups are created automatically in the `backups/` folder.

## Folder Structure
- `/modules/` - App modules (inventory, customers, etc.)
- `/db/` - Database file and schema
- `/utils/` - Helper functions
- `/assets/` - Icons, images

---

**Designed for offline use on Windows 7 and above.** 