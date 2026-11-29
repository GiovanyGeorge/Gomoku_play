from ai.heuristic import evaluate_move_impact
from game.board import EMPTY


def generate_candidate_moves(board, ai_player, max_candidates=None, search_radius=2):
    if board.is_empty():
        center = board.size // 2
        return [(center, center)]

    candidates = set()
    size = board.size
    grid = board.grid

    # Only check empty cells near existing stones to keep the search fast.
    for row in range(size):
        for col in range(size):
            if grid[row][col] != EMPTY:
                r_min = max(0, row - search_radius)
                r_max = min(size - 1, row + search_radius)
                c_min = max(0, col - search_radius)
                c_max = min(size - 1, col + search_radius)

                for nr in range(r_min, r_max + 1):
                    for nc in range(c_min, c_max + 1):
                        if grid[nr][nc] == EMPTY:
                            candidates.add((nr, nc))

    if len(candidates) == 0:
        for row in range(size):
            for col in range(size):
                if grid[row][col] == EMPTY:
                    candidates.add((row, col))

    # Order moves from strongest to weakest so Alpha-Beta prunes more branches.
    scored_moves = []
    for move in candidates:
        row, col = move
        score = evaluate_move_impact(board, row, col, ai_player)
        scored_moves.append((score, move))

    scored_moves.sort(reverse=True)

    ordered_moves = []
    for item in scored_moves:
        ordered_moves.append(item[1])

    if max_candidates is not None and len(ordered_moves) > max_candidates:
        return ordered_moves[:max_candidates]

    return ordered_moves
