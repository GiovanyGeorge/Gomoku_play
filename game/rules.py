from game.board import BLACK, EMPTY, WHITE

WIN_LENGTH = 5

# False: 5 or more consecutive stones win (standard freestyle Gomoku).
# True: exactly 5 consecutive stones win (overlines of 6+ do not count).
EXACT_FIVE_ONLY = False

DIRECTIONS = [
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
]


def get_opponent(player):
    if player == BLACK:
        return WHITE
    if player == WHITE:
        return BLACK
    raise ValueError("Invalid player.")


def switch_turn(current_player):
    return get_opponent(current_player)


def is_winning_length(consecutive_count):
    if EXACT_FIVE_ONLY:
        return consecutive_count == WIN_LENGTH
    return consecutive_count >= WIN_LENGTH


def _collect_line_stones(board, row, col, d_row, d_col, player):
    if board.get_stone(row, col) != player:
        return []

    stones = [(row, col)]

    r = row + d_row
    c = col + d_col
    while board.get_stone(r, c) == player:
        stones.append((r, c))
        r += d_row
        c += d_col

    r = row - d_row
    c = col - d_col
    while board.get_stone(r, c) == player:
        stones.insert(0, (r, c))
        r -= d_row
        c -= d_col

    return stones


def check_line_win(board, row, col, d_row, d_col, player):
    stones = _collect_line_stones(board, row, col, d_row, d_col, player)
    if is_winning_length(len(stones)):
        return stones
    return None


def check_horizontal_win(board, row, col, player):
    return check_line_win(board, row, col, 0, 1, player)


def check_vertical_win(board, row, col, player):
    return check_line_win(board, row, col, 1, 0, player)


def check_main_diagonal_win(board, row, col, player):
    return check_line_win(board, row, col, 1, 1, player)


def check_anti_diagonal_win(board, row, col, player):
    return check_line_win(board, row, col, 1, -1, player)


def check_winner_at(board, row, col):
    player = board.get_stone(row, col)
    if player != BLACK and player != WHITE:
        return None, None

    winning_cells = check_horizontal_win(board, row, col, player)
    if winning_cells is not None:
        return player, winning_cells

    winning_cells = check_vertical_win(board, row, col, player)
    if winning_cells is not None:
        return player, winning_cells

    winning_cells = check_main_diagonal_win(board, row, col, player)
    if winning_cells is not None:
        return player, winning_cells

    winning_cells = check_anti_diagonal_win(board, row, col, player)
    if winning_cells is not None:
        return player, winning_cells

    return None, None


def check_winner(board):
    for row in range(board.size):
        for col in range(board.size):
            if board.grid[row][col] != EMPTY:
                winner, winning_cells = check_winner_at(board, row, col)
                if winner is not None:
                    return winner, winning_cells
    return None, None


def check_draw(board):
    if not board.is_full():
        return False
    winner, _ = check_winner(board)
    return winner is None


def is_terminal_state(board):
    winner, winning_cells = check_winner(board)
    if winner is not None:
        return True, winner, winning_cells

    if board.is_full():
        return True, None, None

    return False, None, None
