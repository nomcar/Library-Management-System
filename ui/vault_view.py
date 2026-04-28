import tkinter as tk
from tkinter import ttk
from typing import Callable

import database


class VaultView(ttk.Frame):
    def __init__(self, master, on_refresh: Callable[[], None] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_refresh = on_refresh
        self._build_ui()

    def _build_ui(self):
        # Toolbar with a small status and refresh button
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", padx=8, pady=6)

        # Show total songs as a single-line status instead of a numeric column
        self.total_label = ttk.Label(toolbar, text="Total songs: 0")
        self.total_label.pack(side="left")

        # View mode: Total (predefined + user) or Added (user only)
        self.view_mode = tk.StringVar(value="total")
        rb_total = ttk.Radiobutton(toolbar, text="Total Songs", variable=self.view_mode, value="total", command=self.load_songs)
        rb_added = ttk.Radiobutton(toolbar, text="Added Songs", variable=self.view_mode, value="added", command=self.load_songs)
        rb_total.pack(side="left", padx=(8, 0))
        rb_added.pack(side="left", padx=(4, 0))

        refresh_btn = ttk.Button(toolbar, text="Refresh", command=self.load_songs)
        refresh_btn.pack(side="right")

        # Treeview
        # Column order: title, genre, artist
        columns = ("title", "genre", "artist")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=18)
        self.tree.heading("title", text="Title")
        self.tree.heading("genre", text="Genre")
        self.tree.heading("artist", text="Artist")
        self.tree.column("title", width=420)
        self.tree.column("genre", width=160)
        self.tree.column("artist", width=220)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def load_songs(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        count = 0
        mode = getattr(self, "view_mode", None)
        mode_val = mode.get() if mode is not None else "total"

        if mode_val == "total":
            # Load predefined songs first
            pre = database.get_predefined_songs()
            for s in pre:
                self.tree.insert("", "end", values=(s.get("title", ""), s.get("genre", ""), s.get("artist", "")))
                count += 1

            # Then append user-added songs
            songs = database.get_all_songs()
            for s in songs:
                self.tree.insert("", "end", values=(s["title"], s["genre"], s["artist"]))
                count += 1
        else:
            # Added songs view: only user-added songs
            songs = database.get_all_songs()
            for s in songs:
                self.tree.insert("", "end", values=(s["title"], s["genre"], s["artist"]))
                count += 1

        # Update total label
        try:
            self.total_label.config(text=f"Total songs: {count}")
        except Exception:
            pass

        if callable(self.on_refresh):
            self.on_refresh()
