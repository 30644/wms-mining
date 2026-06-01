import sqlite3
import os

# Use the same path as config.py
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(APP_DIR, "warehouse.db")

print(f"APP_DIR: {APP_DIR}")
print(f"Database path: {DB_PATH}")
print(f"File exists: {os.path.exists(DB_PATH)}")

# Also check the backend directory
backend_db = os.path.join(APP_DIR, "backend", "warehouse.db")
print(f"Backend DB exists: {os.path.exists(backend_db)}")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = [row[0] for row in cursor.fetchall()]
print('Tables in main db:', tables)

# Check backend db
if os.path.exists(backend_db):
    conn2 = sqlite3.connect(backend_db)
    cursor2 = conn2.cursor()
    cursor2.execute('SELECT name FROM sqlite_master WHERE type="table"')
    tables2 = [row[0] for row in cursor2.fetchall()]
    print('Tables in backend db:', tables2)
    conn2.close()

conn.close()