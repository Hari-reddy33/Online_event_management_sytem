import sqlite3

def create_database():
    # Connect to (or create) the database file
    conn = sqlite3.connect('events.db')
    cursor = conn.cursor()

    # 1. Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dob TEXT NOT NULL,
            age INTEGER,
            address TEXT,
            phone TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # 2. Create Bookings Table
    # Note: user_id links the booking to the specific client
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            event_type TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            guests INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # 3. Create Admin Table (Pre-filled with one admin)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Insert a default Admin (Email: admin@event.com | Password: admin123)
    try:
        cursor.execute("INSERT INTO admins (email, password) VALUES (?, ?)", 
                       ('admin@event.com', 'admin123'))
    except sqlite3.IntegrityError:
        pass # Admin already exists

    conn.commit()
    conn.close()
    print("Database 'events.db' created successfully with required tables.")

if __name__ == "__main__":
    create_database()