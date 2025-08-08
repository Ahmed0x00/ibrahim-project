import sqlite3
import os

def init_db(db_path='el_project.db', schema_path='db/schema.sql'):
    if not os.path.exists(db_path):
        print(f'Creating new database at {db_path}')
    conn = sqlite3.connect(db_path)
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = f.read()
    conn.executescript(schema)
    conn.commit()
    conn.close()
    print('Database initialized.')

if __name__ == '__main__':
    db_file = os.path.join(os.path.dirname(__file__), '../db/el_project.db')
    schema_file = os.path.join(os.path.dirname(__file__), 'schema.sql')
    init_db(db_path=db_file, schema_path=schema_file) 