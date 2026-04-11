from tkinter import Button, Frame, Label, Tk

import settings
from cell import Cell
from database import Database


class GameWindow:
    def __init__(self, user_id):
        self.user_id = user_id
        self.elapsed_time = 0
        self.root = None
        self.time_label = None
        self.setup_game()

    def setup_game(self):
        Cell.current_user_id = self.user_id
        Cell.game_active = True

        self.root = Tk()
        self.root.configure(bg="black")
        self.root.title("Minesweeper Game")
        self.root.resizable(False, False)

        # Let columns/rows share space: col 1 (center) and row 1 (game area) expand
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

        self.create_top_frame()
        self.create_left_frame()
        self.create_center_frame()

        Cell.game_root = self.root
        Cell.game_timer = lambda: self.elapsed_time

        self.root.after(1000, self.update_timer)
        self.root.mainloop()

    def create_top_frame(self):
        top_frame = Frame(self.root, bg="black")
        top_frame.grid(
            row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5)
        )
        top_frame.columnconfigure(0, weight=1)

        Label(
            top_frame, bg="black", fg="white", text="Minesweeper Game", font=("", 30)
        ).grid(row=0, column=0, sticky="w", padx=20)

        self.time_label = Label(
            top_frame, bg="black", fg="white", text="Time: 0", font=("", 20)
        )
        self.time_label.grid(row=0, column=1, sticky="e", padx=20)

    def create_left_frame(self):
        left_frame = Frame(self.root, bg="black")
        left_frame.grid(row=1, column=0, sticky="ns", padx=(10, 5), pady=(0, 10))

        # Display username
        db = Database()
        cursor = db.conn.cursor()
        cursor.execute("SELECT username FROM users WHERE id=?", (self.user_id,))
        username = cursor.fetchone()[0]
        db.close()
        username_label = Label(
            left_frame,
            text=f"Player: {username}",
            bg="black",
            fg="white",
            font=("", 16),
        )
        username_label.pack(pady=(10, 0))
        Cell.username_label = username_label

        # Cell count label
        Cell.cell_count = settings.CELL_COUNT  # reset here
        Cell.create_cell_count_label(left_frame)
        Cell.cell_count_label_object.pack(pady=5)  # use pack instead of place

        Button(
            left_frame, text="My Stats", command=Cell.show_stats, font=("", 14)
        ).pack(pady=5)

    def create_center_frame(self):
        center_frame = Frame(self.root, bg="black")
        center_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=(0, 10))

        Cell.all.clear()
        for x in range(settings.GRID_SIZE):
            for y in range(settings.GRID_SIZE):
                c = Cell(x, y)
                c.create_btn_object(center_frame)
                c.cell_btn_object.grid(column=x, row=y)

        if Cell.cell_count_label_object:
            Cell.cell_count_label_object.config(text=f"Cells Left: {Cell.cell_count}")

    def update_timer(self):
        if Cell.game_active:
            self.elapsed_time += 1
            self.time_label.config(text=f"Time: {self.elapsed_time}")
        self.root.after(1000, self.update_timer)


def start_game(user_id):
    GameWindow(user_id)


if __name__ == "__main__":
    from tkinter import messagebox

    messagebox.showinfo("Info", "Please run login_window.py first")
