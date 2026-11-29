from game.board import EMPTY
from game.rules import DIRECTIONS, get_opponent, is_winning_length

SCORE_FIVE = 1000000

PATTERN_SCORES = {
    "FIVE": SCORE_FIVE,
    "OPEN_FOUR": 100000,
    "BLOCKED_FOUR": 10000,
    "OPEN_THREE": 5000,
    "BLOCKED_THREE": 500,
    "OPEN_TWO": 200,
    "BLOCKED_TWO": 50,
    "OPEN_ONE": 10,
    "BLOCKED_ONE": 3,
}


def _score_pattern(length, open_ends):
    if is_winning_length(length):
        return PATTERN_SCORES["FIVE"]

    # A run shorter than 5 with both ends blocked cannot grow to 5.
    if open_ends == 0:
        return 0

    if length == 4:
        if open_ends == 2:
            return PATTERN_SCORES["OPEN_FOUR"]
        return PATTERN_SCORES["BLOCKED_FOUR"]

    if length == 3:
        if open_ends == 2:
            return PATTERN_SCORES["OPEN_THREE"]
        return PATTERN_SCORES["BLOCKED_THREE"]

    if length == 2:
        if open_ends == 2:
            return PATTERN_SCORES["OPEN_TWO"]
        return PATTERN_SCORES["BLOCKED_TWO"]

    if length == 1:
        if open_ends == 2:
            return PATTERN_SCORES["OPEN_ONE"]
        return PATTERN_SCORES["BLOCKED_ONE"]

    return 0


def _scan_line(board, start_row, start_col, d_row, d_col, player):
    size = board.size
    grid = board.grid
    line_score = 0
    r = start_row
    c = start_col

    while 0 <= r < size and 0 <= c < size:
        if grid[r][c] == player:
            run_start_r = r
            run_start_c = c
            length = 0

            while 0 <= r < size and 0 <= c < size and grid[r][c] == player:
                length += 1
                r += d_row
                c += d_col

            open_ends = 0

            prev_r = run_start_r - d_row
            prev_c = run_start_c - d_col
            if 0 <= prev_r < size and 0 <= prev_c < size:
                if grid[prev_r][prev_c] == EMPTY:
                    open_ends += 1

            if 0 <= r < size and 0 <= c < size:
                if grid[r][c] == EMPTY:
                    open_ends += 1

            line_score += _score_pattern(length, open_ends)
        else:
            r += d_row
            c += d_col

    return line_score


def _score_lines_for_player(board, player):
    size = board.size
    total_score = 0

    for row in range(size):
        total_score += _scan_line(board, row, 0, 0, 1, player)

    for col in range(size):
        total_score += _scan_line(board, 0, col, 1, 0, player)

    for col in range(size):
        total_score += _scan_line(board, 0, col, 1, 1, player)
    for row in range(1, size):
        total_score += _scan_line(board, row, 0, 1, 1, player)

    for col in range(size):
        total_score += _scan_line(board, 0, col, 1, -1, player)
    for row in range(1, size):
        total_score += _scan_line(board, row, size - 1, 1, -1, player)

    return total_score


def _center_control_bonus(board, player):
    center = board.size // 2
    bonus = 0
    for row in range(board.size):
        for col in range(board.size):
            if board.grid[row][col] == player:
                distance = abs(row - center) + abs(col - center)
                if center - distance > 0:
                    bonus += center - distance
    return bonus


def evaluate_board(board, ai_player, defense_weight=1.1):
    opponent = get_opponent(ai_player)

    ai_score = _score_lines_for_player(board, ai_player) + _center_control_bonus(board, ai_player)
    opp_score = _score_lines_for_player(board, opponent) + _center_control_bonus(board, opponent)

    # Multiply opponent score by defense_weight so the AI takes threats seriously.
    return ai_score - int(opp_score * defense_weight)


def _local_line_score(board, row, col, player):
    score = 0
    size = board.size
    grid = board.grid

    for d_row, d_col in DIRECTIONS:
        length = 1
        open_ends = 0

        r = row + d_row
        c = col + d_col
        while 0 <= r < size and 0 <= c < size and grid[r][c] == player:
            length += 1
            r += d_row
            c += d_col
        if 0 <= r < size and 0 <= c < size and grid[r][c] == EMPTY:
            open_ends += 1

        r = row - d_row
        c = col - d_col
        while 0 <= r < size and 0 <= c < size and grid[r][c] == player:
            length += 1
            r -= d_row
            c -= d_col
        if 0 <= r < size and 0 <= c < size and grid[r][c] == EMPTY:
            open_ends += 1

        score += _score_pattern(length, open_ends)

    return score


def evaluate_move_impact(board, row, col, player):
    opponent = get_opponent(player)
    attack_score = _local_line_score(board, row, col, player)
    defense_score = _local_line_score(board, row, col, opponent)

    center = board.size // 2
    distance = abs(row - center) + abs(col - center)
    center_bonus = 0
    if center - distance > 0:
        center_bonus = center - distance

    return int(attack_score * 1.1) + defense_score + center_bonus
