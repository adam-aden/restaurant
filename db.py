import sqlite3

DB = 'restaurant.db'

def get_conn():
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA foreign_keys = on;')
    return conn

def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS menu(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT NOT NULL,
                       price REAL NOT NULL,
                       is_available BOOLEAN NOT NULL DEFAULT 1
                   );

                   """)
    
    
for conn in get_conn:
    cursor = conn.cursor()
    

if __name__ == '__main__':
    init_db()