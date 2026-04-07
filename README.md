# 💣 Minesweeper Game

A classic Minesweeper game with user login, difficulty levels, and game history.

## Features
- User accounts (automatically created)
- Three difficulties: Beginner (6x6), Intermediate (10x10), Expert (16x16)
- Timer and remaining cells counter
- Game results saved in SQLite database
- Statistics window: view, delete, change username, see all players

## How to Run
1. Install Python 3
2. Run `python login_window.py`
3. Enter a username, select difficulty, click Play

## Files
- `login_window.py` – start here
- `main.py` – game window
- `cell.py` – game logic and stats
- `database.py` – SQLite handling
- `settings.py` – game settings
- `utils.py` – layout helpers

## License
MIT