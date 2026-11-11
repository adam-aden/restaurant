import sqlite3

DB = 'restaurant.db'

def get_conn():
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA foreign_keys = on;')
    return conn

def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.executescript("""
                   CREATE TABLE IF NOT EXISTS menu(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT NOT NULL,
                       price REAL NOT NULL,
                       is_available BOOLEAN NOT NULL DEFAULT 1
                   );
                   CREATE TABLE IF NOT EXISTS staff(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT NOT NULL,
                       passcode TEXT NOT NULL
                   );
                   CREATE TABLE IF NOT EXISTS orders(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       customer_name TEXT,
                       status TEXT NOT NULL DEFAULT 'pending',
                       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                   );
                   CREATE TABLE IF NOT EXISTS order_items(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       order_id INTEGER NOT NULL,
                       menu_id INTEGER NOT NULL,
                       quantity INTEGER NOT NULL,
                       price_at_order REAL NOT NULL
                   );
                    """)
    cursor.execute("SELECT COUNT(*) FROM menu")
    if cursor.fetchone()[0]== 0:
        cursor.excutemany("INSERT INTO menu (name, price) VALUES (?, ?)",[
            ('Margherita Pizza', 10.99),
            ('Pepperoni Pizza', 12.99),
            ('Vegetarian Pizza', 11.99)
        ])
        cursor.execute("INSERT INTO staff (name, passcode) VALUES (?, ?)", ('admin', '1234'))
    conn.commit()
    conn.close()
    
def login():
    conn = get_conn()
    cursor = conn.cursor()
    role = int(input("1.staff 2.customer(number):"))
    if role == 1:
        name = input("enter your name: ")
        