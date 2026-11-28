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
    try:
        while True:
            role = int(input("1.customer 2.staff(number):"))
            if role not in (1, 2):
                print("only 1 or 2")
                continue
        
            if role == 1:
                return 'custumer'
            elif role == 2:
                for attempt in range(3):
                    passcode = input("enter your passcode: ")
                    cursor.execute("SELECT * FROM staff WHERE passcode=?", (passcode,))
                    staff = cursor.fetchone()
                    if staff is not None:
                        return 'staff'
                print(f"worng password {2 - attempt} left")
            print("3 time now try again")
    finally:
        conn.close()
            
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
            if row is None:
                raise ValueError(f"we don't have {menu_id}")
            price = row[0]
            cursor.execute(
                'INSERT INTO order_items (order_id, menu_id, quantity, price_at_order) VALUES (?,?,?,?)',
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
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT id, customer_name, status, created_at FROM orders WHERE id=?',
            (order_id,)
        )
        order = cursor.fetchone()
        if order is None:
            return 'order not found'
        
        cursor.execute("""
                       SELECT m.name, oi.quantity, oi.price_at_order
                       FROM order_items oi
                       JOIN menu m ON m.id = oi.menu_id
                       WHERE oi.order_id = ?
                       ORDER BY oi.id
                       """, (order_id,))
        items = cursor.fetchall()
        total = sum(qty * price for _, qty, price in items)
        print(f'=============order {order[0]}=============')
        print(f'custumer {order[1]}')
        print(f'status {order[2]}')
        print(f'time {order[3]}')
        print('list:')
        for name, qty, price in items:
            print(f'{name:<15} x {qty:<3} - {qty * price:<8.2f}$')
        print("=" * 30)
        print(f"{'total':<20} {total:<8.2f}$")
    finally:
        conn.close()
            
#staff
def add_menu(addname, addprice):
    conn = connect()
    curser = conn.cursor()
    curser.execute('INSERT INTO menu (name, price)'
                   'VALUES(?,?)', (addname, addprice))
    menu_added = curser.fetchall()
    conn.commit()
    for added in menu_added:
        print(f"add {added} success")
    conn.close()

def list_orders(status=None):
    conn = connect()
    curser = conn.cursor()
    if status is None:
        curser.execute('SELECT id, customer_name, status, created_at FROM orders')
    else:
        curser.execute('SELECT id, customer_name, status, created_at FROM orders WHERE status = ?', (status,))
    lists = curser.fetchall()
    for list in lists:
        print(f'{list[0]}. {list[1]}, {list[2]}, {list[3]}')
        conn.close()
        
valid_status = {'pending', 'cooking', 'served', 'paid', 'cancelled'}
allowed_status = {
    'pending': {'cooking', 'cancelled'},
    'cooking': {'served'},
    'served': {'paid'},
    'paid': set(),
    'cancelled': set(),
}
        
def update_status(order_id, new_status):
    if new_status not in valid_status:
        return f'status {new_status} is not correct'
            
    conn = connect()
    curser = conn.cursor()
    try:
        curser.execute('SELECT status FROM orders WHERE id=?', (order_id,))
        row = curser.fetchone()
        if row is None:
            return "can't find order"
        
        current = row[0]
        allowed = allowed_status[current]
        
        if new_status not in allowed:
            return f"can't change {current} into {new_status}"
        
        curser.execute('UPDATE orders SET status = ? WHERE id = ?',
                       (new_status, order_id)
                       )
        conn.commit()
        
        curser.execute('SELECT id, status FROM orders ORDER BY id')
        update = curser.fetchall()
        for id, status in update:
            print(f"{id} - {status}")
            
    finally:
        conn.close()

def toggle_menu(menu_id):
    conn = connect()
    cursor = conn.cursor()
    try:
        cursor.execute('UPDATE menu SET is_available = NOT is_available WHERE id=?', (menu_id,))
        if cursor.rowcount == 0:
            return f'id {menu_id} not found'
        conn.commit()
        print(f"change id({menu_id}) availability toggled")
    finally:
        conn.close()

def order_summary(only_paid=True):
    conn = connect()
    cursor = conn.cursor()
    try:
        sql = """
             SELECT m.name,
                    SUM(oi.quantity) AS total_qty,
                    SUM(oi.quantity * oi.price_at_order) AS total_price
             FROM order_items oi
             JOIN menu m ON m.id = oi.menu_id
             JOIN orders o ON o.id = oi.order_id
        """
        params = []
        if only_paid:
            sql += "WHERE o.status = ?"
            params.append('paid')
        else:
            sql += "WHERE o.status != ?"
            params.append('cancalled')
        
        sql += "GROUP BY m.id ORDER BY total_price DESC"
        
        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall()
        
        if not rows:
            print("Sales data is not yet available")
            return
        
        print("\n=====abstract======")
        grand_total = 0
        for name, qry, price in rows:
            print(f"{name:<15} x {qry:<3} {price:>10.2f} $")
            grand_total += price
        print("-" * 36)
        print(f"{'all':<20} {grand_total:>10.2f} $")
        return rows
    finally:
        conn.close()
        
def customer_flow():
    show_menu()
    
    items = []
    while True:
        print('1.view menu 2.order 3.view your orders 4.exit')
        choose = int(input("answer:"))
        
        if choose == 1:
            show_menu()
            
        elif choose == 2:
            while True:
                food_id = input('food(id)type done when done:')
                if food_id.lower() == 'done':
                    break
                if not food_id.isdigit():
                    print('enter number')
                    continue
                value = int(input('food(value):'))
                items.append((int(food_id), value))
                
            user = input('name:')
            order = place_order(user, items)
            if order is None:
                print("You haven't ordered yet")
            else:
                print(f"your order {order}")
            
        elif choose == 3:
            id = int(input("id"))
            view_my_order(id)
        
        elif choose == 4:
            print('goodbye')
            break
        
        else:
            pass

def staff_flow():
    while True:
        print('1.add menu 2.list orders 3.update status 4.toggle menu 5.show orders 6.order summary 7.exit')
        choose = int(input("answer:"))
        
        if choose == 1:
            name = input('enter menu name:')
            price = int(input('enter price:'))
            add_menu(name, price)
            
        elif choose == 2:
            while True:
                print('type all for list all')
                print(", ".join(valid_status))
                status = input('enter status:')
                if status == "all":
                    list_orders()
                    break
                elif not status:
                    print('enter status again')
                    continue
                elif status:
                    list_orders(status)
                    break
            
        elif choose == 3:
            list_orders()
            id = input('enter id order:')
            
            print(", ".join(valid_status))
            sta = input('enter status')
            
            update_status(id, sta)
            
        elif choose == 4:
            show_menu()
            
            id = int(input("enter id:"))
            if not id:
                print("enter number")
                continue
            toggle_menu(id)
            
        elif choose == 5:
            show_menu()
        
        elif choose == 6:
            status = input("enter status")
            order_summary(status)
        
        elif choose == 7:
            print("goodbye")
            break
                
        else:
            pass
        
#UI
def main():
    init_db()
    role = login()
    if role == "custumer":
        customer_flow()
    elif role == "staff":
        staff_flow()

main()