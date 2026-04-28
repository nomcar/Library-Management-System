import sqlite3
import os

DB = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'default_songs.db'))

def main():
    print('opening', DB, 'exists', os.path.exists(DB))
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM default_songs LIMIT 5")
    rows = cursor.fetchall()
    for row in rows:
        print(row)
    conn.close()

if __name__ == '__main__':
    main()
