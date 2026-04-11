import tkinter as tk
from tkinter import IntVar, Radiobutton, messagebox

import settings
from database import Database
from main import start_game


class LoginWindow:
    def __init__(self):
        self.db = Database()
        self.window = tk.Tk()
        self.window.title("Minesweeper - Login")
        self.window.resizable(False, False)

        tk.Label(self.window, text="Minesweeper", font=("Arial", 24, "bold")).pack(
            pady=15
        )
        tk.Label(
            self.window, text="Enter your username to start", font=("Arial", 12)
        ).pack(pady=5)

        tk.Label(self.window, text="Username:", font=("Arial", 12)).pack(pady=(20, 0))
        self.username_entry = tk.Entry(self.window, font=("Arial", 12), width=25)
        self.username_entry.pack(pady=5)
        self.username_entry.focus()
        self.username_entry.bind("<Return>", lambda e: self.login())

        # Difficulty selection
        self.difficulty_var = IntVar(value=0)  # 0=Beginner, 1=Intermediate, 2=Expert
        tk.Label(self.window, text="Difficulty:", font=("Arial", 12)).pack(pady=(10, 0))
        frame_diff = tk.Frame(self.window)
        frame_diff.pack(pady=5)
        Radiobutton(
            frame_diff,
            text="Beginner (6x6)",
            variable=self.difficulty_var,
            value=0,
            command=self.set_difficulty,
        ).pack(side="left", padx=10)
        Radiobutton(
            frame_diff,
            text="Intermediate (10x10)",
            variable=self.difficulty_var,
            value=1,
            command=self.set_difficulty,
        ).pack(side="left", padx=10)
        Radiobutton(
            frame_diff,
            text="Expert (16x16)",
            variable=self.difficulty_var,
            value=2,
            command=self.set_difficulty,
        ).pack(side="left", padx=10)

        tk.Button(
            self.window,
            text="Play",
            command=self.login,
            bg="lightblue",
            font=("Arial", 14),
        ).pack(pady=20, ipadx=20, ipady=8)

        tk.Label(
            self.window,
            text="New users will be created automatically",
            font=("Arial", 9),
            fg="gray",
        ).pack(side="bottom", pady=10)

        self.window.mainloop()

    def set_difficulty(self):
        val = self.difficulty_var.get()
        if val == 0:
            settings.GRID_SIZE = 6
        elif val == 1:
            settings.GRID_SIZE = 10
        else:
            settings.GRID_SIZE = 16
        settings.CELL_COUNT = settings.GRID_SIZE ** 2
        settings.MINES_COUNT = settings.CELL_COUNT // 4
        settings.WIDTH = settings.GRID_SIZE * 140
        settings.HEIGHT = settings.GRID_SIZE * 120

    def login(self):
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showerror("Error", "Please enter a username")
            return
        user_id = self.db.get_or_create_user(username)
        self.window.destroy()
        start_game(user_id)

    def __del__(self):
        if hasattr(self, "db"):
            self.db.close()


if __name__ == "__main__":
    app = LoginWindow()
