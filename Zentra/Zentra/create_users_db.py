import sqlite3

# Create or connect to the users.db file
conn = sqlite3.connect("users.db")

# Create a cursor object
cursor = conn.cursor()

# Create users table with exact structure
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    email TEXT NOT NULL,
    password TEXT NOT NULL
)
""")

# Save and close the database
conn.commit()
conn.close()

print("✅ users.db created with correct table structure.")
