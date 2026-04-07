from tkinter import Tk, Frame, Label, Button
import settings
import utils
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
        self.root.configure(bg='black')
        self.root.geometry(f'{settings.WIDTH}x{settings.HEIGHT}')
        self.root.title('Minesweeper Game')
        self.root.resizable(False, False)

        self.create_top_frame()
        self.create_left_frame()
        self.create_center_frame()

        Cell.game_root = self.root
        Cell.game_timer = lambda: self.elapsed_time

        self.root.after(1000, self.update_timer)
        self.root.mainloop()

    def create_top_frame(self):
        top_frame = Frame(self.root, bg='black', width=settings.WIDTH, height=utils.height_prct(25))
        top_frame.place(x=0, y=0)

        Label(top_frame, bg='black', fg='white', text='Minesweeper Game', font=('', 30))\
            .place(x=utils.width_prct(25), y=0)

        self.time_label = Label(top_frame, bg='black', fg='white', text='Time: 0', font=('', 20))
        self.time_label.place(x=utils.width_prct(70), y=0)

    def create_left_frame(self):
        left_frame = Frame(self.root, bg='black', width=utils.width_prct(25), height=utils.height_prct(75))
        left_frame.place(x=0, y=utils.height_prct(25))

        # Display username
        db = Database()
        cursor = db.conn.cursor()
        cursor.execute("SELECT username FROM users WHERE id=?", (self.user_id,))
        username = cursor.fetchone()[0]
        db.close()
        username_label = Label(left_frame, text=f"Player: {username}", bg='black', fg='white', font=('', 16))
        username_label.pack(pady=(10, 0))
        Cell.username_label = username_label

        # Cell count label (FIX BUG 3: create AFTER resetting cell count)
        Cell.cell_count = settings.CELL_COUNT   # reset here
        Cell.create_cell_count_label(left_frame)
        Cell.cell_count_label_object.pack(pady=5)   # FIX BUG 5: use pack instead of place

        Button(left_frame, text='My Stats', command=Cell.show_stats, font=('', 14)).pack(pady=5)

    def create_center_frame(self):
        center_frame = Frame(self.root, bg='black', width=utils.width_prct(75), height=utils.height_prct(75))
        center_frame.place(x=utils.width_prct(25), y=utils.height_prct(25))

        Cell.all.clear()
        for x in range(settings.GRID_SIZE):
            for y in range(settings.GRID_SIZE):
                c = Cell(x, y)
                c.create_btn_object(center_frame)
                c.cell_btn_object.grid(column=x, row=y)

        Cell.randomize_mines()
        if Cell.cell_count_label_object:
            Cell.cell_count_label_object.config(text=f"Cells Left: {Cell.cell_count}")

    def update_timer(self):
        if Cell.game_active:
            self.elapsed_time += 1
            self.time_label.config(text=f'Time: {self.elapsed_time}')
        self.root.after(1000, self.update_timer)


def start_game(user_id):
    GameWindow(user_id)

if __name__ == "__main__":
    from tkinter import messagebox
    messagebox.showinfo("Info", "Please run login_window.py first")