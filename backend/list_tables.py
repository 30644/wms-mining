import sqlite3
conn = sqlite3.connect("warehouse.db")
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
tables = [r[0] for r in cur.fetchall()]
for t in tables:
    cur.execute(f"PRAGMA table_info('{t}')")
    cols = cur.fetchall()
    date_cols = [c[1] for c in cols if c[1].endswith('_at') or c[1].endswith('_time') or c[1] in ('outbound_at', 'approved_at')]
    if date_cols:
        print(f"{t}: {date_cols}")
conn.close()
