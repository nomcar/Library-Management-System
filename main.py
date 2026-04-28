import tkinter as tk
from tkinter import ttk

import database
import sqlite3
from ui import VaultView, SearchView, AddSongView
from ui.welcome_view import WelcomeView


WINDOW_WIDTH = 900
WINDOW_HEIGHT = 620


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Song Vault")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(False, False)
        self._setup_style()
        database.init_db()
        # Quick test: try opening the external default_songs DB and run a small query.
        # This is intentionally forgiving — any failure is printed but won't stop the app.
        try:
            ext = getattr(database, "EXTERNAL_DB_PATH", None)
            print(f"Testing external DB path: {ext}")
            if ext and __import__("os").path.exists(ext):
                conn = sqlite3.connect(ext)
                cursor = conn.cursor()
                # User-provided test query — table name may differ; wrap in try/except.
                try:
                    cursor.execute("SELECT * FROM default_songs LIMIT 5")
                    rows = cursor.fetchall()
                    for row in rows:
                        print(row)
                except Exception as _e:
                    print("Query against 'default_songs' failed:", _e)
                finally:
                    conn.close()
            else:
                print("External default_songs.db not found; skipping test.")
        except Exception as e:
            print("Error while testing external DB:", e)
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        # Light neutral styling with purplish accents
        style.configure("TFrame", background="#f3eef9")
        style.configure("TLabel", background="#f3eef9", foreground="#2b1b4a")
        style.configure("TButton", background="#e6d8ff", foreground="#2b1b4a")
        style.configure("Treeview", background="#ffffff", foreground="#000000", fieldbackground="#ffffff")

    def _build_ui(self):
        # We'll show a welcome page first. After Next, show the main UI with nav.
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.welcome = WelcomeView(self.container, on_next=self._show_main_ui)
        self.welcome.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)
        self.welcome.lift()

        # main views (created lazily in _show_main_ui)
        self.vault_view = None
        self.search_view = None
        self.add_view = None
        self.topbar = None

    def _show_main_ui(self):
        # destroy welcome and build the main UI
        self.welcome.destroy()
        self.topbar = ttk.Frame(self)
        # Pack the topbar above the main container so navigation is at the top
        try:
            self.topbar.pack(fill="x", before=self.container)
        except Exception:
            # fallback if 'before' isn't supported for some reason
            self.topbar.pack(fill="x")

        self.vault_view = VaultView(self.container)
        self.search_view = SearchView(self.container, switch_to_add=self.show_add)
        self.add_view = AddSongView(self.container, on_added=self._on_song_added)

        # Navigation buttons
        btn_vault = ttk.Button(self.topbar, text="🎵 Song Vault", command=self.show_vault)
        btn_search = ttk.Button(self.topbar, text="🔍 Search", command=self.show_search)
        btn_add = ttk.Button(self.topbar, text="➕ Add Song", command=self.show_add)
        btn_delete = ttk.Button(self.topbar, text="🗑️ Delete Song", command=self._on_delete_song)
        btn_vault.pack(side="left", padx=6, pady=8)
        btn_search.pack(side="left", padx=6, pady=8)
        btn_add.pack(side="left", padx=6, pady=8)
        btn_delete.pack(side="left", padx=6, pady=8)

        for v in (self.vault_view, self.search_view, self.add_view):
            v.place(in_=self.container, x=0, y=0, relwidth=1, relheight=1)

        self.show_vault()

    def show_vault(self):
        self.vault_view.lift()
        self.vault_view.load_songs()

    def show_search(self):
        self.search_view.lift()

    def show_add(self):
        self.add_view.lift()

    def _on_delete_song(self):
        # Interactive flow: ask for title, artist, then require typing CONFIRM
        from tkinter import simpledialog, messagebox

        # ensure the app window is focused so dialogs don't lag or lose focus
        try:
            self.lift()
            self.focus_force()
            self.update()
        except Exception:
            pass

        title = simpledialog.askstring("Delete Song", "Enter the song title to delete:", parent=self)
        if not title:
            return
        artist = simpledialog.askstring("Delete Song", "Enter the artist name for the song:", parent=self)
        if not artist:
            return

        confirm = simpledialog.askstring(
            "Confirm Delete",
            "Type CONFIRM to permanently delete the song:\nTitle: %s\nArtist: %s" % (title, artist),
            parent=self,
        )
        if confirm != "CONFIRM":
            messagebox.showinfo("Cancelled", "Deletion cancelled. Type CONFIRM to delete.")
            return

        try:
            deleted = database.delete_song(title, artist)
            if deleted:
                messagebox.showinfo("Deleted", f"Deleted {deleted} song(s) matching the provided title and artist.")
                # refresh vault view if visible
                try:
                    if self.vault_view:
                        self.vault_view.load_songs()
                except Exception:
                    pass
            else:
                messagebox.showwarning("Not Found", "No matching user-added song found to delete.")
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting song: {e}")

    def _on_song_added(self):
        # After adding a song, refresh the vault view
        self.vault_view.load_songs()


if __name__ == "__main__":
    app = App()
    app.mainloop()
