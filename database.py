import os
import sqlite3
from typing import List, Dict


DB_PATH = os.path.join(os.path.dirname(__file__), "library.db")
# The default_songs.db may be placed either in a `songs/` subdirectory or
# at the repository root. Try the common locations and pick the first one.
_BASE = os.path.dirname(__file__)
_CANDIDATES = [
    os.path.join(_BASE, "songs", "default_songs.db"),
    os.path.join(_BASE, "default_songs.db"),
]
EXTERNAL_DB_PATH = next((p for p in _CANDIDATES if os.path.exists(p)), _CANDIDATES[1])


def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the two required tables if they don't exist yet."""
    conn = _get_connection()
    cur = conn.cursor()
    # Drop legacy Songs_Predefined table if present — predefined songs are
    # read from the external default_songs.db file instead.
    try:
        cur.execute("DROP TABLE IF EXISTS Songs_Predefined")
    except Exception:
        # if drop fails for any reason, continue — no hard failure
        pass

    # Ensure the user songs table exists (this is where we persist user-added songs)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS Songs_User (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            genre TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()


def get_all_songs() -> List[Dict]:
    """Return all songs from both tables as a list of dicts.

    Each dict has keys: id, title, artist, genre, source
    """
    # Return user-added songs from the main library DB. Predefined songs are read
    # from the external default_songs.db file (see get_predefined_songs()).
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, title, artist, genre FROM Songs_User ORDER BY artist COLLATE NOCASE, title COLLATE NOCASE"
    )
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_predefined_songs() -> List[Dict]:
    """Read predefined songs from the external songs/default_songs.db file.

    The file's expected column sequence is: sr_no, title, genre, artist
    If the DB or tables are missing, this returns an empty list.
    """
    if not os.path.exists(EXTERNAL_DB_PATH):
        return []

    try:
        conn = sqlite3.connect(EXTERNAL_DB_PATH)
        cur = conn.cursor()
        # find first non-system table
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
        tables = [r[0] for r in cur.fetchall()]
        if not tables:
            conn.close()
            return []

        # prefer a table that has at least 3 columns
        for tbl in tables:
            try:
                cur.execute(f"PRAGMA table_info('{tbl}')")
                cols = cur.fetchall()
                if len(cols) < 3:
                    continue
                # Read all rows and map by position: sr_no, title, genre, artist
                cur.execute(f"SELECT * FROM '{tbl}'")
                rows = cur.fetchall()
                result = []
                for r in rows:
                    # r is a tuple; map by index
                    sr_no = r[0] if len(r) > 0 else None
                    title = r[1] if len(r) > 1 else ""
                    genre = r[2] if len(r) > 2 else ""
                    artist = r[3] if len(r) > 3 else ""
                    result.append({"sr_no": sr_no, "title": title, "genre": genre, "artist": artist})
                conn.close()
                return result
            except Exception:
                # try next table
                continue
        conn.close()
    except Exception:
        return []
    return []


def search_songs(field: str, query: str) -> List[Dict]:
    """Search songs by field ('artist' or 'genre') across both tables.

    Partial, case-insensitive match.
    """
    if field not in ("artist", "genre"):
        raise ValueError("field must be 'artist' or 'genre'")

    # Search both the external predefined DB and the user DB. For the small
    # external DB we load rows into memory and filter in Python; for the user
    # DB we use SQL.
    q = query.strip().lower()
    results: List[Dict] = []

    # predefined
    pre = get_predefined_songs()
    for s in pre:
        v = str(s.get(field, "") or "").lower()
        if q in v:
            # normalize to title/genre/artist keys for the UI
            results.append({"title": s.get("title", ""), "genre": s.get("genre", ""), "artist": s.get("artist", "")})

    # user songs
    conn = _get_connection()
    cur = conn.cursor()
    like = f"%{query}%"
    cur.execute(
        f"SELECT title, genre, artist FROM Songs_User WHERE {field} LIKE ? COLLATE NOCASE ORDER BY artist COLLATE NOCASE, title COLLATE NOCASE",
        (like,),
    )
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        # r is a sqlite3.Row
        results.append({"title": r["title"], "genre": r["genre"], "artist": r["artist"]})

    return results


def check_duplicate(title: str, artist: str) -> bool:
    """Return True if a song with the same title+artist exists (case-insensitive).

    Checks both tables.
    """
    # check external predefined songs first
    title_s = title.strip().lower()
    artist_s = artist.strip().lower()
    pre = get_predefined_songs()
    for s in pre:
        if str(s.get("title", "")).strip().lower() == title_s and str(s.get("artist", "")).strip().lower() == artist_s:
            return True

    # then check user table
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM Songs_User WHERE title = ? COLLATE NOCASE AND artist = ? COLLATE NOCASE LIMIT 1",
        (title.strip(), artist.strip()),
    )
    found = cur.fetchone() is not None
    conn.close()
    return found


def add_song(title: str, artist: str, genre: str) -> int:
    """Insert a new song into Songs_User. Returns the new row id."""
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Songs_User (title, artist, genre) VALUES (?, ?, ?)",
        (title.strip(), artist.strip(), genre.strip()),
    )
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def delete_song(title: str, artist: str) -> int:
    """Delete a user-added song by title and artist (case-insensitive).

    Returns the number of rows deleted (0 if not found).
    """
    conn = _get_connection()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM Songs_User WHERE title = ? COLLATE NOCASE AND artist = ? COLLATE NOCASE",
        (title.strip(), artist.strip()),
    )
    conn.commit()
    # sqlite3's cursor.rowcount reflects the number of rows modified by the last execute
    deleted = cur.rowcount
    conn.close()
    return deleted
