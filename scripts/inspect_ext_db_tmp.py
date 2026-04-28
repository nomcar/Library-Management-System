import sys
import os
import sqlite3

# ensure repo root is on sys.path so we can import local modules when running
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database

def main():
    p = getattr(database, 'EXTERNAL_DB_PATH', None)
    print('EXTERNAL_DB_PATH=', p)
    print('exists=', os.path.exists(p) if p else False)
    if p and os.path.exists(p):
        conn = sqlite3.connect(p)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [r[0] for r in cur.fetchall()]
        print('tables:', tables)
        for t in tables:
            try:
                cur.execute(f"PRAGMA table_info('{t}')")
                cols = cur.fetchall()
                print('table', t, 'cols:', cols)
            except Exception as e:
                print('failed to inspect', t, e)
        conn.close()

if __name__ == '__main__':
    main()
