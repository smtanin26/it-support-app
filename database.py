
import sqlite3

DATABASE_NAME = "it_support.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    # IT problems table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT DEFAULT 'IT-support',
            registered_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'Åpen',
            assigned_to TEXT,
            difficulty TEXT,
            priority TEXT
        )
    """)

    conn.commit()
    conn.close()

def insert_demo_users():

    users = [
        # Ordinary employees
        ("A", "1234", "ansatt"),
        ("B", "1234", "ansatt"),
        ("C", "1234", "ansatt"),
        ("D", "1234", "ansatt"),
        ("E", "1234", "ansatt"),
        ("F", "1234", "ansatt"),
        ("G", "1234", "ansatt"),
        ("H", "1234", "ansatt"),
        ("I", "1234", "ansatt"),
        ("J", "1234", "ansatt"),
        ("K", "1234", "ansatt"),
        ("L", "1234", "ansatt"),
        ("M", "1234", "ansatt"),
        ("N", "1234", "ansatt"),
        ("O", "1234", "ansatt"),

        # IT employees
        ("AA", "1234", "it_medarbeider"),
        ("BB", "1234", "it_medarbeider"),
        ("CC", "1234", "it_medarbeider"),
        ("DD", "1234", "it_medarbeider"),
        ("EE", "1234", "it_medarbeider"),

        # Administrator
        ("AAA", "admin123", "administrator")
    ]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executemany("""
        INSERT OR IGNORE INTO users
        (username, password, role)
        VALUES (?, ?, ?)
    """, users)

    conn.commit()
    conn.close()

    print("Demo users inserted successfully!")

if __name__ == "__main__":
    create_tables()
    insert_demo_users()
    print("Database setup completed successfully!")
