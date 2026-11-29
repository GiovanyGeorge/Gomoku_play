"""Unit tests for game/board.py."""

import unittest

from game.board import BLACK, EMPTY, SUPPORTED_BOARD_SIZES, WHITE, Board, create_board


class TestBoard(unittest.TestCase):
    """Tests for board creation, bounds checking, and move placement."""

    def test_create_boards_of_different_sizes(self):
        for size in SUPPORTED_BOARD_SIZES:
            board = create_board(size)
            self.assertEqual(board.size, size)
            self.assertEqual(len(board.grid), size)
            self.assertEqual(len(board.grid[0]), size)
            self.assertTrue(board.is_empty())
            self.assertFalse(board.is_full())

    def test_invalid_board_size_raises_error(self):
        with self.assertRaises(ValueError):
            Board(4)

    def test_valid_moves(self):
        board = Board(15)
        self.assertTrue(board.is_valid_move(0, 0))
        self.assertTrue(board.is_valid_move(7, 7))
        self.assertTrue(board.is_valid_move(14, 14))

        placed = board.place_stone(7, 7, BLACK)
        self.assertTrue(placed)
        self.assertEqual(board.get_stone(7, 7), BLACK)
        self.assertEqual(board.stone_count, 1)
        self.assertEqual(board.get_last_move(), (7, 7, BLACK))

    def test_invalid_moves(self):
        board = Board(9)
        board.place_stone(4, 4, BLACK)

        # Cannot place on an occupied intersection
        self.assertFalse(board.is_valid_move(4, 4))
        self.assertFalse(board.place_stone(4, 4, WHITE))

        # Cannot place outside the board boundaries
        self.assertFalse(board.is_valid_move(-1, 0))
        self.assertFalse(board.is_valid_move(0, 9))
        self.assertFalse(board.place_stone(9, 9, WHITE))

    def test_remove_stone_and_reset(self):
        board = Board(9)
        board.place_stone(2, 3, BLACK)
        board.place_stone(2, 4, WHITE)
        self.assertEqual(board.stone_count, 2)

        self.assertTrue(board.remove_stone(2, 4))
        self.assertEqual(board.get_stone(2, 4), EMPTY)
        self.assertEqual(board.stone_count, 1)

        board.reset()
        self.assertTrue(board.is_empty())
        self.assertEqual(board.get_stone(2, 3), EMPTY)
        self.assertIsNone(board.get_last_move())


if __name__ == "__main__":
    unittest.main()
