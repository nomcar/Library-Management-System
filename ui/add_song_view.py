import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable

import database


GENRES = [
    "Pop",
    "Rock",
    "Hip-Hop",
    "R&B",
    "Jazz",
    "Classical",
    "Electronic",
    "Country",
    "Metal",
    "Indie",
    "Folk",
    "Reggae",
    "Blues",
    "Latin",
    "K-Pop",
    "Other",
]


class AddSongView(ttk.Frame):
    def __init__(self, master, on_added: Callable[[], None] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_added = on_added
        self._build_ui()

    def _build_ui(self):
        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True, padx=12, pady=12)

        # Title
        ttk.Label(frm, text="Title:").grid(row=0, column=0, sticky="w")
        self.title_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.title_var, width=50).grid(row=0, column=1, sticky="w", pady=4)

        # Artist
        ttk.Label(frm, text="Artist:").grid(row=1, column=0, sticky="w")
        self.artist_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.artist_var, width=50).grid(row=1, column=1, sticky="w", pady=4)

        # Genre
        ttk.Label(frm, text="Genre:").grid(row=2, column=0, sticky="w")
        self.genre_var = tk.StringVar()
        self.genre_cb = ttk.Combobox(frm, values=GENRES, state="readonly", textvariable=self.genre_var)
        self.genre_cb.grid(row=2, column=1, sticky="w", pady=4)
        self.genre_cb.bind("<<ComboboxSelected>>", self._on_genre_change)

        # Custom genre entry (hidden by default)
        self.custom_genre_var = tk.StringVar()
        self.custom_entry = ttk.Entry(frm, textvariable=self.custom_genre_var, width=30)

        # Validation label
        self.validation = ttk.Label(frm, text="", foreground="red")
        self.validation.grid(row=4, column=0, columnspan=2, sticky="w", pady=(4, 0))

        add_btn = ttk.Button(frm, text="Add Song", command=self.add_song)
        add_btn.grid(row=5, column=0, columnspan=2, pady=(12, 0))

    def _on_genre_change(self, event=None):
        if self.genre_var.get() == "Other":
            # show custom entry
            self.custom_entry.grid(row=3, column=1, sticky="w", pady=4)
        else:
            self.custom_entry.grid_forget()

    def add_song(self):
        title = self.title_var.get().strip()
        artist = self.artist_var.get().strip()
        genre = self.genre_var.get().strip()
        if genre == "Other":
            genre = self.custom_genre_var.get().strip()

        if not title or not artist or not genre:
            self.validation.config(text="All fields are required.")
            return

        if database.check_duplicate(title, artist):
            messagebox.showerror("Duplicate Song", "This song already exists in the library.")
            return

        database.add_song(title, artist, genre)
        messagebox.showinfo("Success", "Song added successfully!")
        self.title_var.set("")
        self.artist_var.set("")
        self.genre_var.set("")
        self.custom_genre_var.set("")
        self._on_genre_change()
        self.validation.config(text="")
        if callable(self.on_added):
            self.on_added()
