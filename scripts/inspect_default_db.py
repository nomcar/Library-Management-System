import os
import sqlite3
import sys


DB_PATH = os.path.join(os.getcwd(), "songs", "default_songs.db")


def main():
    if not os.path.exists(DB_PATH):
        print(f"Default DB not found at: {DB_PATH}")
        sys.exit(1)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name, type, sql FROM sqlite_master WHERE type IN ('table','view')")
    tables = cur.fetchall()
    if not tables:
        print("No tables found in default DB")
    for t in tables:
        name, typ, sql = t
        print("TABLE:", name)
        try:
            cur.execute(f"PRAGMA table_info('{name}')")
            cols = cur.fetchall()
            print("COLUMNS:")
            for c in cols:
                print(c)
            cur.execute(f"SELECT * FROM '{name}' LIMIT 20")
            rows = cur.fetchall()
            print("SAMPLE ROWS:")
            for r in rows:
                print(r)
        except Exception as e:
            print("Error reading table", name, e)
        print("---")
    conn.close()


if __name__ == '__main__':
    main()
