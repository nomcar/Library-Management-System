import tkinter as tk
from tkinter import ttk


class WelcomeView(ttk.Frame):
    def __init__(self, master, on_next, **kwargs):
        super().__init__(master, **kwargs)
        self.on_next = on_next
        self._build_ui()

    def _build_ui(self):
        # Create a canvas with a soft purplish/blue faded background
        c = tk.Canvas(self, highlightthickness=0)
        c.pack(fill="both", expand=True)
        w = 900
        h = 620
        # draw simple faded ovals to create a wavy background effect
        c.create_rectangle(0, 0, w, h, fill="#efe9f6", outline="")
        c.create_oval(-200, -100, 700, 300, fill="#e6d8ff", outline="", stipple="gray25")
        c.create_oval(200, 200, 1100, 700, fill="#dfeaff", outline="", stipple="gray25")

        # Centered welcome text and next button
        frame = ttk.Frame(self)
        frame.place(relx=0.5, rely=0.45, anchor="center")
        title = ttk.Label(frame, text="Welcome to Songs Museum", font=("Helvetica", 22, "bold"))
        subtitle = ttk.Label(frame, text="A small Song Vault to browse, search and add songs", font=("Helvetica", 12))
        title.pack()
        subtitle.pack(pady=(4, 12))
        next_btn = ttk.Button(frame, text="Next", command=self.on_next)
        next_btn.pack()
