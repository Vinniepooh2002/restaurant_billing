import sqlite3

def create_connection(db_file):
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(db_file)
    return conn

def create_tables(conn):
    """Create menu and orders tables if they don't exist."""
    cursor = conn.cursor()

    # Menu Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            category TEXT,
            price REAL,
            gst REAL
        )
    ''')

    # Orders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_type TEXT,
            items TEXT,
            subtotal REAL,
            gst REAL,
            discount REAL,
            total REAL,
            payment_method TEXT,
            date_time TEXT
        )
    ''')

    conn.commit()

def insert_menu_items(conn, menu_items):
    """
    Insert multiple menu items.
    menu_items should be a list of tuples:
    (item_name, category, price, gst)
    """
    cursor = conn.cursor()
    cursor.executemany('''
        INSERT INTO menu (item_name, category, price, gst) 
        VALUES (?, ?, ?, ?)
    ''', menu_items)
    conn.commit()

def get_menu(conn):
    """Fetch all menu items from the database."""
    cursor = conn.cursor()
    cursor.execute('SELECT id, item_name, category, price, gst FROM menu')
    return cursor.fetchall()
