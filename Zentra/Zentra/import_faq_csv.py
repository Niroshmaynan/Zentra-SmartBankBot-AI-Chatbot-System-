
import sqlite3
import pandas as pd

# Load the CSV file
df = pd.read_csv("faq.csv")

# Connect to SQLite database
conn = sqlite3.connect("knowledge.db")
cursor = conn.cursor()

# Optional: clear existing entries
cursor.execute("DELETE FROM faqs")

# Insert each question and answer
for index, row in df.iterrows():
    cursor.execute("INSERT INTO faqs (question, answer) VALUES (?, ?)", (row['question'], row['answer']))

conn.commit()
conn.close()
print("✅ FAQs imported successfully from CSV!")
