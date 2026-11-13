import sqlite3

DB = 'restaurant.db'

def connect():
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA foreign_keys = on;')
    return conn

def init_db():
    conn = connect()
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
        cursor.executemany("INSERT INTO menu (name, price) VALUES (?, ?)",[
            ('Margherita Pizza', 10.99),
            ('Pepperoni Pizza', 12.99),
            ('Vegetarian Pizza', 11.99)
        ])
        cursor.execute("INSERT INTO staff (name, passcode) VALUES (?, ?)", ('admin', '1234'))
    conn.commit()
    conn.close()
    
def login():
    conn = connect()
    cursor = conn.cursor()
    role = int(input("1.customer 2.staff(number):"))
    if role == 1:
        name = input("enter your name: ")
        cursor.execute
        return f'{name}'
    elif role == 2:
        name = input("enter your name: ")
        passcode = input("enter your passcode: ")
        cursor.execute("SELECT * FROM staff WHERE passcode=?", (passcode,))
        staff = cursor.fetchone()
        if staff:
            return "staff"
    return "invalid"


#custumer
def show_menu():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu WHERE name IS NOT NULL")
    names = cursor.fetchall()
    for name in names:
        print(f'{name[0]} {name[1]} - ${name[2]} - {"Available" if name[3] else "Not Available"}')
        conn.close()
        
def place_order(customer_name, items):
    conn = connect()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO orders (customer_name) VALUES (?)", (customer_name,))
        order_id = cursor.lastrowid
        for menu_id, qty in items:
            cursor.execute('SELECT price FROM menu WHERE id = ?', (menu_id,))
            row = cursor.fetchone()
            raise ValueError(f"we don't have {menu_id}")
        price = row[0]
        cursor.execute(
            'INSERT INTO order_items (id, order_id, menu_id, quantity, price_at_order),VALUES (?,?,?,?)',
            (order_id, menu_id, qty, price)
        )
        conn.commit()
        return order_id
    except Exception as e:
        conn.rollback()
        print("can't order ", e)
        return None
    finally:
        conn.close()
        
def view_my_order(order_id):
    conn = connect()
    cursur = conn.cursor()
    try:
        cursur.execute('JOIN order_items FROM menu WHERE id=?', (order_id))
        orders = cursur.fetchall()
        for order in orders:
            print(f'ออเดอร์: {order}')
    
    except ValueError:
        pass

#staff
def add_menu(addname, addprice):
    conn = connect()
    curser = conn.cursor()
    curser.execute('INSERT INTO menu (name, price)'
                   'VALUES(?,?)', (addname, addprice))
    menu_added = curser
    conn.commit()
    print(f"เพิ่ม {addname} - ${addprice} สำเร็จ")
    conn.close()

def list_orders(status=None):
    conn = connect()
    curser = conn.cursor
    curser.execute('SELETE * FROM orders WHERE id, customer_name, status, created_at', (status,))
    lists = curser.fetchall()
    for list in lists:
        print(f'{list}')
        conn.close()
    
login()



        
        
