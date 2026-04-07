import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name="minesweeper.db"):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(script_dir, db_name)
        self.conn = sqlite3.connect(self.db_path)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                created_at TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                difficulty TEXT,
                time_seconds INTEGER,
                result TEXT,
                board_size INTEGER,
                mines_count INTEGER,
                played_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        self.conn.commit()

    def get_or_create_user(self, username):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username=?", (username,))
        row = cursor.fetchone()
        if row:
            return row[0]
        else:
            cursor.execute(
                "INSERT INTO users (username, created_at) VALUES (?, ?)",
                (username, datetime.now().isoformat())
            )
            self.conn.commit()
            return cursor.lastrowid

    def save_game_result(self, user_id, difficulty, time_seconds, result, board_size, mines_count):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO game_stats 
            (user_id, difficulty, time_seconds, result, board_size, mines_count, played_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, difficulty, time_seconds, result, board_size, mines_count, datetime.now().isoformat()))
        self.conn.commit()

    def get_user_stats(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM game_stats WHERE user_id=? ORDER BY played_at DESC", (user_id,))
        return cursor.fetchall()

    def get_all_stats(self):
        """Return all game stats from all users, with username"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT users.username, game_stats.difficulty, game_stats.time_seconds, 
                   game_stats.result, game_stats.board_size, game_stats.mines_count, 
                   game_stats.played_at
            FROM game_stats
            JOIN users ON game_stats.user_id = users.id
            ORDER BY game_stats.played_at DESC
        ''')
        return cursor.fetchall()

    def update_username(self, user_id, new_username):
        cursor = self.conn.cursor()
        try:
            cursor.execute("UPDATE users SET username=? WHERE id=?", (new_username, user_id))
            self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False

    def delete_game_record(self, record_id, user_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM game_stats WHERE id=? AND user_id=?", (record_id, user_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_user_account(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def close(self):
        if self.conn:
            self.conn.close()