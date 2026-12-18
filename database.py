
import sqlite3

conn = sqlite3.connect("cinebook.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    movie_name TEXT,
    show_time TEXT,
    seats TEXT,
    total_amount INTEGER
)
""")

conn.commit()
conn.close()

print("Database created successfully!")
