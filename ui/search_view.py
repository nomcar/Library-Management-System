import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable

import database


class SearchView(ttk.Frame):
    def __init__(self, master, switch_to_add: Callable[[], None] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.switch_to_add = switch_to_add
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=8, pady=8)

        self.mode = tk.StringVar(value="artist")
        rb1 = ttk.Radiobutton(top, text="By Artist", variable=self.mode, value="artist")
        rb2 = ttk.Radiobutton(top, text="By Genre", variable=self.mode, value="genre")
        rb1.pack(side="left")
        rb2.pack(side="left", padx=(6, 0))

        self.query = tk.StringVar()
        entry = ttk.Entry(top, textvariable=self.query)
        entry.pack(side="left", fill="x", expand=True, padx=(8, 4))

        search_btn = ttk.Button(top, text="Search", command=self.do_search)
        search_btn.pack(side="left")

        # Results Treeview
        # Columns: title, genre, artist (exclude sr_no in search results)
        columns = ("title", "genre", "artist")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=16)
        for col, title, width in [("title", "Title", 420), ("genre", "Genre", 160), ("artist", "Artist", 260)]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.message = ttk.Label(self, text="")
        self.message.pack(padx=8, pady=(0, 8))

    def do_search(self):
        q = self.query.get().strip()
        if not q:
            messagebox.showwarning("Empty Query", "Please enter a search term.")
            return
        field = self.mode.get()
        results = database.search_songs(field, q)
        for i in self.tree.get_children():
            self.tree.delete(i)
        if not results:
            self.message.config(text="Song not found in library")
            # show add song shortcut if provided
            if callable(self.switch_to_add):
                btn = ttk.Button(self, text="Add Song", command=self.switch_to_add)
                btn.pack(padx=8, pady=(0, 8))
        else:
            self.message.config(text="")
            # remove any existing Add Song buttons (naive)
            for w in list(self.pack_slaves()):
                if isinstance(w, ttk.Button) and w.cget("text") == "Add Song":
                    w.destroy()
            for s in results:
                self.tree.insert("", "end", values=(s.get("title", ""), s.get("genre", ""), s.get("artist", "")))
