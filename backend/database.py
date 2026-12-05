
import sqlite3
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = BASE_DIR / "database" / "restaurant.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    """Create the tables if they do not already exist."""

    connection = get_connection()
    cursor = connection.cursor()

    # Food menu table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            preparation_time INTEGER NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            image_path TEXT NOT NULL,
            available INTEGER DEFAULT 1
        )
    """)

    # Customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE
        )
    """)

    # Orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            total_amount REAL NOT NULL,
            order_status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    """)

    # Individual items inside each order
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            food_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            item_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (food_id) REFERENCES foods(id)
        )
    """)

    # Add description colu if it doesn'nt exist
    cursor.execute("PRAGMA table_info(foods)")
    columns = [column[1] for column in cursor.fetchall()]

    print('FOOD TABLE COLUMNS:', columns)

    if "description" not in columns:
        cursor.execute("ALTER TABLE foods ADD COLUMN description TEXT")

    if "image_path" not in columns:
        cursor.execute("ALERT TABLE foods ADD COLUMN image_path TEXT")

    connection.commit()
    connection.close()

    print("Database tables created successfully!")
