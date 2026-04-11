import random
from tkinter import Button, Entry, Frame, Label, Listbox, Toplevel, messagebox, filedialog
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from turtle import width

import settings
from database import Database
from utils import height_prct, width_prct


class Cell:
    all = []
    cell_count = settings.CELL_COUNT
    cell_count_label_object = None
    current_user_id = None
    game_root = None
    game_timer = None
    game_active = True
    username_label = None
    first_click = False

    def __init__(
        self,
        x,
        y,
        is_mine=False,
    ):
        self.is_mine = is_mine
        self.is_opened = False
        self.is_mine_candidate = False
        self.cell_btn_object = None
        self.x = x
        self.y = y
        Cell.all.append(self)

    def create_btn_object(self, location):
        btn = Button(
            location,
            width=4,
            height=2
        )
        btn.bind("<Button-1>", self.left_click_actions)
        btn.bind("<Button-3>", self.right_click_actions)
        self.cell_btn_object = btn

    @staticmethod
    def create_cell_count_label(location):
        lbl = Label(
            location,
            bg="black",
            fg="white",
            text=f"Cells Left: {Cell.cell_count}",
            font=("", 30),
        )
        Cell.cell_count_label_object = lbl

    # GAME LOGIC
    def left_click_actions(self, _):
        if not Cell.first_click:
            Cell.randomize_mines(self)
            Cell.first_click = True

        if not Cell.game_active:
            return
        if self.is_mine:
            self.show_mine()
        else:
            self.reveal_cell()
        self.cell_btn_object.unbind("<Button-1>")
        self.cell_btn_object.unbind("<Button-3>")

    def reveal_cell(self):
        """Recursively reveal cells, handling zero‑mine cascades safely."""
        if not Cell.game_active or self.is_opened or self.is_mine:
            return
        self.is_opened = True
        Cell.cell_count -= 1
        self.cell_btn_object.configure(
            text=self.surrounded_cells_mines_length,
            bg="black"
            if self.surrounded_cells_mines_length == 0
            else "SystemButtonFace",
        )
        if Cell.cell_count_label_object:
            Cell.cell_count_label_object.configure(
                text=f"Cells Left: {Cell.cell_count}"
            )
        # Win check
        if Cell.cell_count == settings.MINES_COUNT:
            self.save_game_result("win")
            Cell.end_game(won=True)
            return
        # If this cell has zero surrounding mines, reveal all safe neighbours
        if self.surrounded_cells_mines_length == 0:
            for cell in self.surrounding_cells:
                if not cell.is_mine and not cell.is_opened:
                    cell.reveal_cell()  # recursive call for zero‑mine neighbours

    def show_mine(self):
        # Reveal all mines on loss
        self.cell_btn_object.configure(bg="red")
        for cell in Cell.all:
            if cell.is_mine and cell.cell_btn_object:
                cell.cell_btn_object.configure(bg="red")
        self.save_game_result("loss")
        Cell.end_game(won=False)

    def right_click_actions(self, _):
        if not Cell.game_active:
            return
        if not self.is_mine_candidate:
            self.cell_btn_object.configure(bg="blue")
            self.is_mine_candidate = True
        else:
            self.cell_btn_object.configure(bg="SystemButtonFace")
            self.is_mine_candidate = False

    @staticmethod
    def end_game(won):
        Cell.game_active = False
        for cell in Cell.all:
            if cell.cell_btn_object:
                cell.cell_btn_object.unbind("<Button-1>")
                cell.cell_btn_object.unbind("<Button-3>")
                cell.cell_btn_object.config(state="disabled")
        msg = "Congratulations! You won!" if won else "You hit a mine! Game Over."
        messagebox.showinfo("Game Over", msg)

    #  DATABASE SAVE
    def save_game_result(self, result):
        if Cell.current_user_id is None:
            return
        db = Database()
        time_taken = Cell.game_timer() if Cell.game_timer else 0

        # derive difficulty from settings
        if settings.GRID_SIZE == 6:
            difficulty = "Beginner"
        elif settings.GRID_SIZE == 10:
            difficulty = "Intermediate"
        else:
            difficulty = "Expert"

        db.save_game_result(
            user_id=Cell.current_user_id,
            difficulty=difficulty,
            time_seconds=time_taken,
            result=result,
            board_size=settings.GRID_SIZE,
            mines_count=settings.MINES_COUNT,
        )
        db.close()

    # SURROUNDING CELLS HELPERS
    def get_cell_by_axis(self, x, y):
        for cell in Cell.all:
            if cell.x == x and cell.y == y:
                return cell
        return None

    @property  # read only attribute
    def surrounding_cells(self):
        cells = [
            self.get_cell_by_axis(self.x - 1, self.y - 1),
            self.get_cell_by_axis(self.x - 1, self.y),
            self.get_cell_by_axis(self.x - 1, self.y + 1),
            self.get_cell_by_axis(self.x, self.y - 1),
            self.get_cell_by_axis(self.x, self.y + 1),
            self.get_cell_by_axis(self.x + 1, self.y - 1),
            self.get_cell_by_axis(self.x + 1, self.y),
            self.get_cell_by_axis(self.x + 1, self.y + 1),
        ]
        return [c for c in cells if c is not None]

    @property
    def surrounded_cells_mines_length(self):
        return sum(1 for cell in self.surrounding_cells if cell.is_mine)

    # ---------- STATS WINDOW moved to its own class ----------
    @staticmethod
    def show_stats():
        StatsWindow()

    # ---------- MINE PLACEMENT ----------
    @staticmethod
    def randomize_mines(clicked_cell):
        filtered = filter(
            lambda cell: cell.x != clicked_cell.x and cell.y != clicked_cell.y, Cell.all
        )
        picked = random.sample(list(filtered), settings.MINES_COUNT)
        for cell in picked:
            cell.is_mine = True

    def __repr__(self):
        return f"Cell({self.x},{self.y})"


# ---------- NEW CLASS: StatsWindow (single responsibility) ----------
class StatsWindow:
    def __init__(self):
        if Cell.current_user_id is None:
            messagebox.showerror("Error", "No user logged in")
            return

        self.user_id = Cell.current_user_id
        self.db = Database()
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT username FROM users WHERE id=?", (self.user_id,))
        username_row = cursor.fetchone()
        self.username = username_row[0] if username_row else "Unknown"
        self.stats = self.db.get_user_stats(self.user_id)
        self.win = None
        self.create_window()

    def create_window(self):
        self.win = Toplevel()
        self.win.title("My Game History")
        self.win.geometry("800x500")
        self.win.resizable(False, False)

        Label(
            self.win, text=f"Games played by: {self.username}", font=("", 14, "bold")
        ).pack(pady=5)

        self.listbox = Listbox(self.win, width=100, height=12)
        self.listbox.pack(pady=10)

        self.record_ids = []
        if self.stats:
            for row in self.stats:
                self.record_ids.append(row[0])
                display = f"{row[7][:19]} | {row[2]} | {row[3]} sec | {row[4]} | Board: {row[5]}x{row[5]} | Mines: {row[6]}"
                self.listbox.insert("end", display)
        else:
            self.listbox.insert("end", "No games played yet.")

        btn_frame = Frame(self.win)
        btn_frame.pack(pady=5)
        Button(
            btn_frame, text="Delete Selected", command=self.delete_selected, bg="orange"
        ).pack(side="left", padx=5)
        Button(
            btn_frame,
            text="Change Username",
            command=self.update_username,
            bg="lightblue",
        ).pack(side="left", padx=5)
        Button(
            btn_frame,
            text="All Players History",
            command=self.show_all_history,
            bg="lightgreen",
        ).pack(side="left", padx=5)
        Button(btn_frame, text="Close", command=self.win.destroy).pack(
            side="left", padx=5
        )

    def delete_selected(self):
        if not self.stats:
            messagebox.showwarning("Warning", "No records to delete")
            return
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("Warning", "Select a record to delete")
            return
        idx = sel[0]
        if idx >= len(self.record_ids):
            return
        rid = self.record_ids[idx]
        if messagebox.askyesno("Confirm Delete", "Delete this game record?"):
            db_del = Database()
            success = db_del.delete_game_record(rid, self.user_id)
            db_del.close()
            if success:
                self.win.destroy()
                StatsWindow()
            else:
                messagebox.showerror("Error", "Failed to delete record")

    def update_username(self):
        update_win = Toplevel(self.win)
        update_win.title("Change Username")
        update_win.geometry("300x150")
        Label(update_win, text="New Username:").pack(pady=5)
        entry = Entry(update_win, width=25)
        entry.pack(pady=5)

        def apply():
            new_name = entry.get().strip()
            if not new_name:
                messagebox.showerror("Error", "Username cannot be empty")
                return
            db_up = Database()
            success = db_up.update_username(self.user_id, new_name)
            db_up.close()
            if success:
                if Cell.username_label is not None:
                    Cell.username_label.config(text=f"Player: {new_name}")
                messagebox.showinfo("Success", f"Username changed to {new_name}")
                update_win.destroy()
                self.win.destroy()
                StatsWindow()
            else:
                messagebox.showerror("Error", "Username already taken or invalid")

        Button(update_win, text="Update", command=apply).pack(pady=10)
        
    def show_all_history(self):
        db_all = Database()
        all_stats = db_all.get_all_stats()
        db_all.close()
        if not all_stats:
            messagebox.showinfo("No Data", "No game records found from any player.")
            return

        all_win = Toplevel(self.win)
        all_win.title("All Players' Game History")
        all_win.geometry("900x500")
        all_win.resizable(False, False)

        all_listbox = Listbox(all_win, width=110, height=15)
        all_listbox.pack(pady=10)
        for row in all_stats:
            display = f"{row[0]} | {row[6][:19]} | {row[1]} | {row[2]} sec | {row[3]} | Board: {row[4]}x{row[4]} | Mines: {row[5]}"
            all_listbox.insert("end", display)

        def export_to_excel():
            filepath = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel Files", "*.xlsx")],
                title="Save Game History As",
                initialfile="game_history.xlsx",
            )
            if not filepath:
                return  # User cancelled

            wb = Workbook()
            ws = wb.active
            ws.title = "Game History"

            headers = ["Player", "Result", "Time (sec)", "Difficulty", "Board Size", "Mines", "Date"]
            header_font = Font(name="Arial", bold=True, color="FFFFFF")
            header_fill = PatternFill("solid", start_color="4F81BD")
            header_alignment = Alignment(horizontal="center")

            for col, header in enumerate(headers, start=1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment

            for row in all_stats:
                ws.append([row[0], row[1], row[2], row[3], f"{row[4]}x{row[4]}", row[5], row[6][:19]])

            col_widths = [20, 10, 12, 15, 12, 8, 22]
            for col, width in enumerate(col_widths, start=1):
                ws.column_dimensions[get_column_letter(col)].width = width

            wb.save(filepath)
            messagebox.showinfo("Export Successful", f"Game history saved to:\n{filepath}")

        Button(all_win, text="Export to Excel", command=export_to_excel).pack(pady=5)
        Button(all_win, text="Close", command=all_win.destroy).pack(pady=5)
        
        
