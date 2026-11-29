"""Unit tests for game/rules.py."""

import unittest

import game.rules as rules
from game.board import BLACK, WHITE, Board


class TestRules(unittest.TestCase):
    """Tests for turn switching, win conditions, draw detection, and rule variants."""

    def test_switch_turn(self):
        self.assertEqual(rules.switch_turn(BLACK), WHITE)
        self.assertEqual(rules.switch_turn(WHITE), BLACK)

    def test_horizontal_win(self):
        board = Board(15)
        for col in range(3, 8):
            board.place_stone(5, col, BLACK)

        winner, cells = rules.check_winner_at(board, 5, 5)
        self.assertEqual(winner, BLACK)
        self.assertEqual(len(cells), 5)

    def test_vertical_win(self):
        board = Board(15)
        for row in range(2, 7):
            board.place_stone(row, 10, WHITE)

        winner, cells = rules.check_winner_at(board, 6, 10)
        self.assertEqual(winner, WHITE)
        self.assertEqual(len(cells), 5)

    def test_main_diagonal_win(self):
        board = Board(15)
        for offset in range(5):
            board.place_stone(1 + offset, 2 + offset, BLACK)

        winner, cells = rules.check_winner_at(board, 3, 4)
        self.assertEqual(winner, BLACK)
        self.assertEqual(len(cells), 5)

    def test_anti_diagonal_win(self):
        board = Board(15)
        for offset in range(5):
            board.place_stone(2 + offset, 10 - offset, WHITE)

        winner, cells = rules.check_winner_at(board, 4, 8)
        self.assertEqual(winner, WHITE)
        self.assertEqual(len(cells), 5)

    def test_draw_detection(self):
        # Fill a 5x5 board with a pattern that has no 5-in-a-row.
        # Repeating 2-black, 2-white blocks shifted by 2 per row avoids 5 in any direction.
        board = Board(5)
        pattern = [
            [BLACK, BLACK, WHITE, WHITE, BLACK],
            [WHITE, WHITE, BLACK, BLACK, WHITE],
            [BLACK, BLACK, WHITE, WHITE, BLACK],
            [WHITE, BLACK, BLACK, WHITE, WHITE],
            [WHITE, WHITE, BLACK, BLACK, WHITE],
        ]
        for r in range(5):
            for c in range(5):
                board.place_stone(r, c, pattern[r][c])

        self.assertTrue(board.is_full())
        self.assertTrue(rules.check_draw(board))
        is_term, winner, cells = rules.is_terminal_state(board)
        self.assertTrue(is_term)
        self.assertIsNone(winner)
        self.assertIsNone(cells)

    def test_overline_rule_toggle(self):
        board = Board(15)
        for col in range(6):
            board.place_stone(0, col, BLACK)

        original_setting = rules.EXACT_FIVE_ONLY
        try:
            rules.EXACT_FIVE_ONLY = False
            winner, _ = rules.check_winner_at(board, 0, 2)
            self.assertEqual(winner, BLACK)

            rules.EXACT_FIVE_ONLY = True
            winner, _ = rules.check_winner_at(board, 0, 2)
            self.assertIsNone(winner)
        finally:
            rules.EXACT_FIVE_ONLY = original_setting


if __name__ == "__main__":
    unittest.main()
