# N-Queens Backtracking Visualizer

A Python project that solves the classic **N-Queens problem** using
backtracking, with a graphical interface that animates the algorithm
step by step so you can actually watch it search, reject, and backtrack
in real time.

---

## What's in this project

| File | Description |
|---|---|
| `nqueens_pygame.py` | Main app (Pygame GUI), fully commented line-by-line. |
| `nqueens_pygame_nocomments.py` | Same app, comments stripped — clean copy for reference. |
| `nqueens.py` | Earlier Tkinter version (simpler, no sound/board-resize, uses only the standard library). |
| `pygame_smoketest.py` | Tiny script to confirm Pygame can open a window on your machine. |
| `diff_check.py` | Utility to line-by-line compare two Python files (useful if your copy of a file misbehaves). |

The Pygame version (`nqueens_pygame.py`) is the "upgraded" one with all
four features below.

---

## Features

- **Animated backtracking** — watch the algorithm try a cell (yellow),
  place a queen (green), reject a cell (red), and backtrack, one step
  at a time.
- **Adjustable board size** — `+` / `-` buttons let you resize the
  board from 4×4 up to 12×12.
- **Jump to Next Solution** — skip the animation and fast-forward
  straight to the next full solution.
- **Sound effects** — short synthesized tones play on try / place /
  reject / solution events (auto-disables gracefully if no audio
  device is available).
- **Live stats panel** — shows nodes visited (cells tested so far) and
  current recursion depth while the search runs.
- **Speed control** — `Faster` / `Slower` buttons adjust the delay
  between animation steps.

---

## Requirements

- Python 3.8+
- [Pygame](https://www.pygame.org/) — the only external dependency

---

## Setup

```bash
# 1. (Recommended) create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 2. Install the dependency
pip install pygame
```

> **Tip:** Avoid spaces, apostrophes, or other special characters in
> your project folder name (e.g. use `N-Queens` instead of
> `N-Queen's`). Characters like `'` can confuse shells such as
> PowerShell when running commands.

---

## Running it

```bash
python nqueens_pygame.py
```

A window will open showing the chessboard and a control panel on the
right.

---

## Controls

| Button | Action |
|---|---|
| **Start / Resume** | Begin or continue animating the backtracking search. |
| **Pause** | Stop auto-animation (state is preserved). |
| **Step Once** | Advance exactly one algorithm event. |
| **Next Solution** | Fast-forward silently to the next full solution. |
| **Reset** | Clear the board and restart the search from scratch. |
| **- / +** | Decrease / increase board size (N = 4 to 12). |
| **Faster / Slower** | Adjust the delay between animation steps. |

---

## How the algorithm works

The board is represented as a list `board[row] = col`, where `col` is
the column of the queen placed in that row (or `-1` if empty).

The solver places queens row by row:

1. Try each column in the current row.
2. Check `is_safe()` — no other queen shares that column or diagonal.
3. If safe, place the queen and recurse into the next row.
4. If a full board is filled (all rows have a queen), that's a
   solution.
5. If no column works in a row, backtrack: undo the previous row's
   queen and try the next column there instead.

Instead of returning only the final answer, `solve_generator()` is
written as a **generator** that `yield`s an event for every decision
it makes (`try`, `place`, `reject`, `remove`, `solution`). That's what
allows the GUI to animate the algorithm one decision at a time instead
of only showing the finished result.

---

## Troubleshooting

- **Window doesn't open, no error shown** — usually means the file
  got cut off or altered during copy/paste. Run `pygame_smoketest.py`
  first to confirm Pygame itself works, then use `diff_check.py` to
  compare your file against a known-working copy.
- **PowerShell says a path/command "is not recognized"** — wrap file
  paths in double quotes, especially if your folder name contains an
  apostrophe or spaces:
  ```powershell
  & "C:\path\to\.venv\Scripts\python.exe" "C:\path\to\nqueens_pygame.py"
  ```
- **No sound** — the app checks for an audio device on startup and
  silently disables sound if none is found; everything else still
  works normally.
