# Project Explanation & University Discussion Guide

This guide explains **exactly how our Gomoku AI project works** in plain, beginner-friendly language so you can confidently explain and defend every file and algorithm during your university discussion.

---

## 1. How the Game Works (Big Picture)

The project is split into three clean layers:
1. **`game/` (Rules & Board):** Knows nothing about graphics or AI. It only stores where stones are and checks if someone won or drew.
2. **`ai/` (The Brain):** Looks at the `Board`, generates promising candidate moves, evaluates patterns, and uses Minimax + Alpha-Beta Pruning to pick the best move.
3. **`interface/` + `main.py` (The Screen):** Draws the wooden board, stones, menus, and buttons with Pygame, and sends human clicks to `Board` and AI turns to `find_best_move()`.

---

## 2. How the Board Is Represented in Python (`game/board.py`)

In `Board`, the grid is a simple **2D Python list** (`self.grid`) of size `N × N` (for example, `15 × 15`):
- `0` (`EMPTY`): No stone
- `1` (`BLACK`): Human player
- `2` (`WHITE`): AI player

For example, on a small 5×5 slice:
```text
[
  [0, 0, 0, 0, 0],
  [0, 0, 1, 0, 0],   # Black stone at row 1, col 2
  [0, 0, 2, 0, 0],   # White stone at row 2, col 2
  [0, 0, 0, 0, 0],
  [0, 0, 0, 0, 0],
]
```

We also track:
- `self.stone_count`: Incremented on `place_stone()` and decremented on `remove_stone()`. This lets `is_full()` and `is_empty()` run instantly without looping over the whole board.
- `self.move_history`: A list of `(row, col, player)` tuples so the UI can highlight the most recent move.

**Why `remove_stone(row, col)` exists:**  
During Minimax, the AI tries thousands of temporary moves. Instead of copying the entire 2D list on every recursive call, it does:
1. `board.place_stone(r, c, player)`
2. Call `minimax(...)`
3. `board.remove_stone(r, c)` (undo!)

---

## 3. How the Game Detects a Winner (`game/rules.py`)

When a stone is placed at `(row, col)`, `check_winner_at(board, row, col)` checks **4 axes**:
1. **Horizontal:** `(0, 1)` — left and right
2. **Vertical:** `(1, 0)` — up and down
3. **Main Diagonal:** `(1, 1)` — top-left to bottom-right
4. **Anti-Diagonal:** `(1, -1)` — top-right to bottom-left

For each axis, `_collect_line_stones()` walks forward (`+d_row, +d_col`) and backward (`-d_row, -d_col`) from `(row, col)` as long as it sees the same player's stones.

Then `is_winning_length(count)` checks if the line wins:
- If `EXACT_FIVE_ONLY = False` (default): `count >= 5` wins.
- If `EXACT_FIVE_ONLY = True`: `count == 5` wins (6+ stones do not win).

If `board.is_full()` is `True` and `check_winner(board)` returns `None`, `check_draw(board)` returns `True`.

---

## 4. How Minimax Works Step by Step (`ai/minimax.py`)

Minimax is a recursive algorithm for two-player games where one player's gain is the other player's loss.

- **Game State:** The current `Board` object.
- **Search Depth:** How many half-moves (plies) ahead the AI looks.
  - `depth = 2` means: AI tries a move (ply 1) -> Human responds (ply 2) -> Heuristic evaluates the resulting board.
- **Maximizing Player (`is_maximizing = True`):** The AI (`WHITE`). It wants the **highest** possible score.
- **Minimizing Player (`is_maximizing = False`):** The Human (`BLACK`). We assume the human is smart and will choose the move that gives the AI the **lowest** possible score.

### What Recursion Means in `minimax()`
Inside `minimax()`:
1. **Base Case 1 (Terminal State):** If someone already won or the board is full, stop recursing and return `+1,000,000 + depth` (if AI won), `-(1,000,000 + depth)` (if Human won), or `0` (draw).
2. **Base Case 2 (`depth == 0`):** We reached our lookahead limit. Stop recursing and call `evaluate_board(board, ai_player)`.
3. **Recursive Step:** For each candidate move:
   - Place the stone on the board.
   - Call `minimax(..., depth - 1, not is_maximizing, ...)` to see what score that move leads to.
   - Remove the stone to restore the board.
   - Keep the `max` score if maximizing, or the `min` score if minimizing.

---

## 5. What Alpha and Beta Mean & How Pruning Works (`ai/minimax.py`)

Alpha-Beta Pruning speeds up Minimax **without changing the final answer**:
- **`alpha`**: The best (highest) score the **Maximizing** player (AI) is already guaranteed to get along the path so far. Starts at `-infinity`.
- **`beta`**: The best (lowest) score the **Minimizing** player (Human) is already guaranteed to get along the path so far. Starts at `+infinity`.

### Why Branches Can Be Skipped (`if beta <= alpha: break`)
Suppose the AI (Maximizer) already found a move that guarantees a score of **`+5000`** (`alpha = 5000`).  
Now the AI tests a second move, and in the Human's response (Minimizer), the Human finds a reply that gives the AI only **`+200`** (`beta = 200`).

Since `beta (200) <= alpha (5000)`, the Human can already force a score of `200` or worse on this branch. The AI would **never** choose this second move when it already has a guaranteed `+5000` move! So we immediately `break` out of the loop and skip checking the rest of the Human's replies in this branch.

---

## 6. How the Heuristic Function Evaluates a Position (`ai/heuristic.py`)

When `depth == 0`, the game is not over yet, so `evaluate_board()` estimates who is winning by scanning all rows, columns, and diagonals for consecutive stone runs:

| Pattern | Example | Score | Why This Score? |
| :--- | :---: | :---: | :--- |
| **Five** | `XXXXX` | `1,000,000` | Game is won |
| **Open Four** | `_XXXX_` | `100,000` | Two open ends — opponent can only block one, so AI wins next turn |
| **Blocked Four** | `OXXXX_` | `10,000` | Opponent is forced to block immediately |
| **Open Three** | `_XXX_` | `5,000` | Very dangerous — can turn into an Open Four if not blocked |
| **Blocked Three** | `OXXX_` | `500` | Moderate threat |
| **Open Two** | `_XX_` | `200` | Good early-game development |
| **Blocked Two** | `OXX_` | `50` | Minor development |

The board score is:
```python
ai_score - int(opp_score * defense_weight)
```
Using `defense_weight > 1.0` (e.g. `1.1` on Medium, `1.25` on Hard) makes the AI respect opponent threats instead of ignoring them.

---

## 7. Candidate Move Optimization & Move Ordering (`ai/move_generator.py`)

A 15×15 board has **225** intersections. Searching all 225 moves at depth 3 would mean $225^3 \approx 11.3\text{ million}$ positions!

Instead, `generate_candidate_moves()` does:
1. If the board is empty, return only the center cell `(size // 2, size // 2)`.
2. Otherwise, collect only empty cells within `search_radius` (1 or 2 steps) of existing stones using a Python `set` (so there are no duplicates).
3. Score every candidate with `evaluate_move_impact(board, r, c, ai_player)`, which checks both how strong the move is for attacking and how urgent it is for blocking.
4. Sort candidates from highest impact to lowest, and keep the top `max_candidates`.

Because immediate wins and urgent blocks score highest, **they are always at the front of the list** (never dropped by the candidate limit) and **Alpha-Beta Pruning cuts off weak moves much earlier**.

---

## 8. How Difficulty Levels Work (`DIFFICULTY_CONFIGS` in `ai/minimax.py`)

| Level | Depth | Max Candidates | Radius | Defense Weight | Behavior |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Easy** | 1 | 8 | 1 | 1.0 | Very fast, only looks 1 step ahead, smaller neighborhood |
| **Medium** | 2 | 14 | 2 | 1.1 | Looks 2 steps ahead (AI move + Human reply), balanced |
| **Hard** | 3 | 18 | 2 | 1.25 | Looks 3 steps ahead, considers more moves, prioritizes blocking threats |

---

## 9. Purpose of Every Important File

- `main.py`: Starts Pygame, manages switching between `MainMenu` and `GameScreen`, and runs the 60 FPS loop.
- `game/board.py`: `Board` class for grid state, valid move checks, `place_stone`, `remove_stone`, `reset`.
- `game/rules.py`: `check_winner_at`, `check_winner`, `check_draw`, `is_terminal_state`, and `EXACT_FIVE_ONLY`.
- `ai/heuristic.py`: `evaluate_board` and `evaluate_move_impact` for pattern scoring.
- `ai/move_generator.py`: `generate_candidate_moves` for neighbor filtering and move ordering.
- `ai/minimax.py`: `minimax`, `find_best_move`, `AISearchStats`, and `DIFFICULTY_CONFIGS`.
- `interface/drawing.py`: Colors, `Button` class, `draw_stone`, and `get_star_points`.
- `interface/menu.py`: `MainMenu` for selecting board size and difficulty.
- `interface/game_screen.py`: `GameScreen` for rendering the board, handling clicks, running the AI in a background thread, and showing the Game Over modal.
- `tests/`: Unit tests verifying board logic, all win/draw rules, threat blocking, and Alpha-Beta consistency with plain Minimax.
