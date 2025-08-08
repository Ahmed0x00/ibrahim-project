# Add these functions to your existing db_access.py file
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '../db/el_project.db')

def get_customers():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # Assuming your customers table has these columns. Adjust if necessary.
    # The subquery calculates the total remaining debt for each customer from the installments table.
    cur.execute('''
        SELECT c.id, c.name, c.phone, c.address, c.national_id, c.notes, 
               COALESCE((SELECT SUM(amount) FROM installments WHERE customer_id = c.id AND paid = 0), 0) as total_debt
        FROM customers c 
        ORDER BY c.name
    ''')
    customers = [
        {
            "id": row[0],
            "name": row[1],
            "phone": row[2],
            "address": row[3],
            "national_id": row[4],
            "notes": row[5],
            "total_debt": row[6]
        } for row in cur.fetchall()
    ]
    conn.close()
    return customers

def record_sale(customer_id, sale_date, total_amount, discount, payment_method, cart_items, installments, down_payment):
    """
    Records a new sale, updates product quantities, and creates installment records if necessary.
    This function assumes you have 'sales', 'sale_items', and 'installments' tables.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        # 1. Insert into the main sales table
        cur.execute('''
            INSERT INTO sales (customer_id, sale_date, total_amount, discount, payment_method)
            VALUES (?, ?, ?, ?, ?)
        ''', (customer_id, sale_date, total_amount, discount, payment_method))
        sale_id = cur.lastrowid

        # 2. Insert each item from the cart into sale_items and update product stock
        for item in cart_items:
            cur.execute('''
                INSERT INTO sale_items (sale_id, product_id, quantity, price_per_unit)
                VALUES (?, ?, ?, ?)
            ''', (sale_id, item['id'], item['quantity'], item['selling_price']))
            
            # Update product quantity in the products table
            cur.execute('''
                UPDATE products SET quantity = quantity - ? WHERE id = ?
            ''', (item['quantity'], item['id']))

        # 3. If it's an installment sale, create the installment records
        if payment_method == 'Installment' and installments:
            # Record the down payment as the first "paid" transaction
            if down_payment > 0:
                 cur.execute('''
                    INSERT INTO installments (sale_id, customer_id, due_date, amount, paid, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                 ''', (sale_id, customer_id, sale_date, down_payment, 1, 'Down Payment')) # paid=1 means it's paid
            
            # Record the future installments
            for inst in installments:
                cur.execute('''
                    INSERT INTO installments (sale_id, customer_id, due_date, amount, paid)
                    VALUES (?, ?, ?, ?, ?)
                ''', (sale_id, customer_id, inst['due_date'], inst['amount'], 0)) # paid=0 means not yet paid

        conn.commit()
    except Exception as e:
        conn.rollback() # Roll back all changes if an error occurs
        raise e # Re-raise the exception to be caught by the GUI
    finally:
        conn.close()