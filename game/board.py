EMPTY = 0
BLACK = 1
WHITE = 2

DEFAULT_BOARD_SIZE = 15
SUPPORTED_BOARD_SIZES = [9, 11, 13, 15, 17, 19]


class Board:
    """Stores the N x N Gomoku grid and move history."""

    def __init__(self, size=DEFAULT_BOARD_SIZE):
        if size < 5:
            raise ValueError("Board size must be at least 5x5.")

        self.size = size
        self.grid = self._create_empty_grid(size)
        self.move_history = []
        self.stone_count = 0

    def _create_empty_grid(self, size):
        grid = []
        for _ in range(size):
            row = []
            for _ in range(size):
                row.append(EMPTY)
            grid.append(row)
        return grid

    def is_within_bounds(self, row, col):
        return 0 <= row < self.size and 0 <= col < self.size

    def is_empty_cell(self, row, col):
        if not self.is_within_bounds(row, col):
            return False
        return self.grid[row][col] == EMPTY

    def is_valid_move(self, row, col):
        return self.is_empty_cell(row, col)

    def get_stone(self, row, col):
        if not self.is_within_bounds(row, col):
            return None
        return self.grid[row][col]

    def place_stone(self, row, col, player):
        if player != BLACK and player != WHITE:
            raise ValueError("Invalid player.")

        if not self.is_valid_move(row, col):
            return False

        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        self.stone_count += 1
        return True

    def remove_stone(self, row, col):
        if not self.is_within_bounds(row, col):
            return False

        if self.grid[row][col] == EMPTY:
            return False

        self.grid[row][col] = EMPTY
        self.stone_count -= 1

        if len(self.move_history) > 0:
            last_move = self.move_history[-1]
            if last_move[0] == row and last_move[1] == col:
                self.move_history.pop()
        return True

    def is_empty(self):
        return self.stone_count == 0

    def is_full(self):
        return self.stone_count >= self.size * self.size

    def get_last_move(self):
        if len(self.move_history) == 0:
            return None
        return self.move_history[-1]

    def reset(self):
        self.grid = self._create_empty_grid(self.size)
        self.move_history = []
        self.stone_count = 0

    def copy(self):
        new_board = Board(self.size)
        for r in range(self.size):
            for c in range(self.size):
                new_board.grid[r][c] = self.grid[r][c]
        new_board.move_history = list(self.move_history)
        new_board.stone_count = self.stone_count
        return new_board


def create_board(size=DEFAULT_BOARD_SIZE):
    return Board(size)
