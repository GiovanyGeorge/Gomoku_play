# Gomoku AI – Intelligent Five in a Row Player

A desktop Gomoku (Five in a Row) application built with Python and Pygame where a human player competes against an intelligent AI opponent powered by Minimax, Alpha-Beta Pruning, and a pattern-based heuristic evaluation function.

## Table of Contents

- [Team Members](#team-members)
- [Project Overview](#project-overview)
- [AI Algorithms](#ai-algorithms)
- [Game Features](#game-features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation and Running](#installation-and-running)
- [How to Play](#how-to-play)
- [Testing](#testing)
- [Academic Context](#academic-context)

---

## Team Members

1. Giovany George
2. Tomas Nageh
3. Barthina
4. Jolie
5. Youssef Micheal
6. Belal

---

## Project Overview

**Gomoku** (also known as Five in a Row) is a two-player strategy board game played on a square grid of intersections.

- **Players:** The human player uses **Black** stones and always moves first. The AI opponent uses **White** stones.
- **Turns:** Players take turns placing one stone on any empty intersection on the board.
- **Objective:** The first player to form **five consecutive stones** horizontally, vertically, or diagonally (top-left to bottom-right or top-right to bottom-left) wins the game.
- **Draw:** If every intersection on the board is filled without either player forming five in a row, the match ends in a draw.
- **Overline Rule Configuration:** By default, `EXACT_FIVE_ONLY = False` in `game/rules.py`, meaning five or more consecutive stones win. Setting `EXACT_FIVE_ONLY = True` switches to the exact-five variation where lines longer than five do not count as a win.

---

## AI Algorithms

The AI decision-making engine is implemented from scratch in the `ai/` package:

### Minimax Algorithm (`ai/minimax.py`)
`minimax()` explores future board states recursively up to a configured search depth:
- **Maximizing level (AI):** Selects the move that leads to the highest evaluation score.
- **Minimizing level (Human):** Assumes the human player selects the move that produces the lowest score for the AI.
- **Terminal checks:** Stops immediately when a win or draw is detected, adjusting terminal scores by `depth` so the AI prefers winning sooner and delaying losses.

### Alpha-Beta Pruning (`ai/minimax.py`)
Alpha-Beta Pruning is integrated directly into `minimax()`:
- `alpha` stores the best (highest) score guaranteed for the maximizing player.
- `beta` stores the best (lowest) score guaranteed for the minimizing player.
- Whenever `beta <= alpha`, the remaining moves in the current branch cannot change the final decision and are skipped (`pruned_branches` is incremented). This produces the exact same result as plain Minimax while evaluating fewer nodes.

### Heuristic Evaluation Function (`ai/heuristic.py`)
When the search reaches `depth == 0`, `evaluate_board()` scans all rows, columns, and diagonals for consecutive stone runs and whether their ends are open or blocked:
- `FIVE`: `1,000,000`
- `OPEN_FOUR` (four in a row with both ends empty): `100,000`
- `BLOCKED_FOUR` (four in a row with one end empty): `10,000`
- `OPEN_THREE`: `5,000`
- `BLOCKED_THREE`: `500`
- `OPEN_TWO`: `200`
- `BLOCKED_TWO`: `50`
- `OPEN_ONE` / `BLOCKED_ONE`: `10` / `3`

It also adds a small center-control bonus and computes `ai_score - int(opp_score * defense_weight)` so the AI balances attacking opportunities with blocking opponent threats.

### Move Generation and Optimization (`ai/move_generator.py`, `ai/minimax.py`)
- **Empty Board Center:** Returns the center intersection when the board is empty.
- **Neighbor Filtering:** Collects only empty intersections within `search_radius` of existing stones using a `set` to avoid duplicates.
- **Move Ordering:** Scores each candidate with `evaluate_move_impact()` (combining offensive and defensive local line scores) and sorts moves from strongest to weakest so Alpha-Beta Pruning cuts off weak branches early.
- **Immediate Win and Block Checks:** Before running the full tree search, `find_best_move()` checks if the AI can win in one move or must block an opponent's immediate winning move.

#### Difficulty Levels (`DIFFICULTY_CONFIGS` in `ai/minimax.py`)

| Difficulty | Search Depth | Max Candidates | Search Radius | Defense Weight |
| :--- | :---: | :---: | :---: | :---: |
| **Easy** | 1 | 8 | 1 | 1.0 |
| **Medium** | 2 | 14 | 2 | 1.1 |
| **Hard** | 3 | 18 | 2 | 1.25 |

---

## Game Features

- **Desktop Graphical Interface:** Built with Pygame featuring a warm wooden board, star points, and 3D-shaded black and white stones.
- **Human vs AI Mode:** Smooth turn-based play against the Minimax + Alpha-Beta AI.
- **Selectable Board Sizes:** `9×9`, `11×11`, `13×13`, `15×15` (default), `17×17`, and `19×19`.
- **Three Difficulty Levels:** `Easy`, `Medium`, and `Hard`.
- **Visual Feedback:** Hover stone preview on valid intersections, stone placement animation, last-move indicator dot, and green highlight rings around the winning line.
- **Non-Blocking AI Turns:** AI search runs in a background thread (`threading.Thread`) so the window stays responsive and animates the `AI Thinking...` indicator.
- **AI Search Statistics Panel:** Toggleable sidebar panel showing Search Depth, Nodes Evaluated, Branches Pruned, and Thinking Time (ms).
- **Win and Draw Detection:** Automatic end-of-game detection with a Game Over modal offering `Play Again` and `Main Menu` buttons.

---

## Technologies Used

- **Python 3** (tested with Python 3.11.9)
- **Pygame** (`pygame>=2.5.0`, tested with Pygame 2.6.1)
- **Python Standard Library:** `math`, `time`, `threading`, `sys`, `unittest`

---

## Project Structure

```text
Ai_project/
├── main.py                  # Application entry point and main Pygame loop
├── requirements.txt         # External package dependencies (pygame)
├── README.md                # Project documentation
├── PROJECT_EXPLANATION.md   # Detailed beginner-friendly walkthrough of the code
│
├── game/                    # Pure game logic (independent of Pygame)
│   ├── __init__.py
│   ├── board.py             # Board class, 2D grid, move validation, move history
│   └── rules.py             # Turn switching, 4-direction win checks, draw check
│
├── ai/                      # Artificial Intelligence engine
│   ├── __init__.py
│   ├── heuristic.py         # Pattern-based board and move scoring
│   ├── move_generator.py    # Neighbor candidate generation and move ordering
│   └── minimax.py           # Minimax, Alpha-Beta Pruning, difficulty configs
│
├── interface/               # Pygame graphical interface
│   ├── __init__.py
│   ├── drawing.py           # Color palette, Button helper, stone rendering
│   ├── menu.py              # MainMenu screen (board size, difficulty, play/exit)
│   └── game_screen.py       # GameScreen (board display, AI thread, stats, modal)
│
└── tests/                   # Unit test suite
    ├── test_board.py        # Board creation and move placement/removal tests
    ├── test_rules.py        # Win direction, draw, and overline rule tests
    └── test_ai.py           # Threat detection, Alpha-Beta consistency, sizes
```

---

## Installation and Running

1. **Install Python:** Make sure Python 3.8 or newer is installed on your system.
2. **Open the Project Folder:** Open a terminal in the project root directory (`Ai_project`).
3. **Create a Virtual Environment (Optional):**
   ```bash
   python -m venv .venv
   ```
   Activate it on Windows:
   ```bash
   .venv\Scripts\activate
   ```
   Or on macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```
4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
5. **Run the Game:**
   ```bash
   python main.py
   ```

---

## How to Play

1. **Start from the Main Menu:**
   - Choose a **Board Size** (`9×9`, `11×11`, `13×13`, `15×15`, `17×17`, or `19×19`).
   - Choose an **AI Difficulty** (`Easy`, `Medium`, or `Hard`).
   - Click **Play Human vs AI** to begin, or **Exit** to close the application.
2. **Place Stones:**
   - Hover over any empty intersection to preview your Black stone, then **left-click** to place it.
   - Wait briefly while the AI calculates and places its White stone.
3. **Win or Draw:**
   - Connect five stones horizontally, vertically, or diagonally to win.
   - When the game ends, click **Play Again** to start a new match with the same settings or **Main Menu** to change settings.
4. **In-Game Controls:**
   - **Hide AI Stats / Show AI Stats:** Toggle the AI search statistics panel in the sidebar.
   - **Restart Game:** Reset the current board and start over.
   - **Main Menu:** Return to the main menu (available when the AI is not mid-turn).

---

## Testing

The project includes unit tests using Python's built-in `unittest` framework across three files:
- `tests/test_board.py` – Board sizes, valid/invalid moves, stone removal, and reset.
- `tests/test_rules.py` – Turn switching, horizontal/vertical/diagonal wins, draw detection, and the `EXACT_FIVE_ONLY` rule toggle.
- `tests/test_ai.py` – Center opening, immediate win/block detection, open-three blocking, Alpha-Beta score consistency with plain Minimax, and all difficulty/board-size combinations.

Run the full test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

All 19 unit tests passed on execution (`0.806s`).

---

## Academic Context

This project was developed for an Artificial Intelligence course to demonstrate adversarial search algorithms (Minimax with Alpha-Beta Pruning), domain-specific heuristic evaluation, and search-space optimization in a two-player strategy game environment.
