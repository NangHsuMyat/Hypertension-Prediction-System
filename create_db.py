import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT,
    password TEXT
)
""")

# Prediction history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS prediction_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    age INTEGER,
    genetic INTEGER,
    smoking INTEGER,
    alcohol INTEGER,
    stress INTEGER,
    sleep REAL,
    exercise INTEGER,
    bmi REAL,
    result TEXT
)
""")

conn.commit()
conn.close()

print("Database tables created successfully")