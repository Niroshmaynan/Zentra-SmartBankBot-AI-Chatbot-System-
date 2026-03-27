import sqlite3
import json

# Load the JSON file
with open("knowledge_base.json", "r") as f:
    data = json.load(f)

# Connect to SQLite database (or create it)
conn = sqlite3.connect("knowledge.db")
cursor = conn.cursor()

# Drop the existing table if any
cursor.execute("DROP TABLE IF EXISTS faqs")

# Create the new FAQs table
cursor.execute('''
    CREATE TABLE faqs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        answer TEXT NOT NULL
    )
''')

# Insert data from JSON into the database
for item in data:
    cursor.execute("INSERT INTO faqs (question, answer) VALUES (?, ?)", (item["question"], item["answer"]))

# Commit and close
conn.commit()
conn.close()

print("✅ Database created and populated from knowledge_base.json!")

