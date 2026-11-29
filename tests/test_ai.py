"""Unit tests for the AI modules (heuristic, move_generator, minimax)."""

import math
import unittest

from ai.heuristic import evaluate_board
from ai.minimax import DIFFICULTY_CONFIGS, AISearchStats, find_best_move, minimax
from ai.move_generator import generate_candidate_moves
from game.board import BLACK, WHITE, Board


class TestAI(unittest.TestCase):
    """Tests for AI move selection, threat detection, and Alpha-Beta consistency."""

    def test_empty_board_picks_center(self):
        for size in (9, 15, 19):
            board = Board(size)
            candidates = generate_candidate_moves(board, WHITE)
            self.assertEqual(candidates, [(size // 2, size // 2)])

    def test_immediate_ai_winning_move(self):
        board = Board(15)
        # AI (WHITE) has 4 in a row horizontally at row 7, cols 5..8
        for col in range(5, 9):
            board.place_stone(7, col, WHITE)
        # Human (BLACK) has some stones elsewhere
        board.place_stone(5, 5, BLACK)
        board.place_stone(5, 6, BLACK)

        for difficulty in DIFFICULTY_CONFIGS:
            move, _ = find_best_move(board, ai_player=WHITE, difficulty=difficulty)
            self.assertIn(move, [(7, 4), (7, 9)])

    def test_ai_blocks_opponent_immediate_win(self):
        board = Board(15)
        # Human (BLACK) has 4 in a row vertically at col 6, rows 4..7
        for row in range(4, 8):
            board.place_stone(row, 6, BLACK)
        # AI (WHITE) has a couple of stones
        board.place_stone(10, 10, WHITE)
        board.place_stone(10, 11, WHITE)

        for difficulty in DIFFICULTY_CONFIGS:
            move, _ = find_best_move(board, ai_player=WHITE, difficulty=difficulty)
            self.assertIn(move, [(3, 6), (8, 6)])

    def test_ai_blocks_open_three(self):
        board = Board(11)
        # Human (BLACK) has an open three: _ B B B _ at row 5, cols 4..6
        board.place_stone(5, 4, BLACK)
        board.place_stone(5, 5, BLACK)
        board.place_stone(5, 6, BLACK)
        board.place_stone(3, 3, WHITE)
        board.place_stone(3, 4, WHITE)

        move, _ = find_best_move(board, ai_player=WHITE, difficulty="Medium")
        self.assertIn(move, [(5, 3), (5, 7)])

    def test_alpha_beta_matches_minimax_exactly(self):
        # Small 7x7 board with a few stones so plain Minimax finishes quickly
        board = Board(7)
        board.place_stone(3, 3, BLACK)
        board.place_stone(3, 4, WHITE)
        board.place_stone(2, 3, BLACK)
        board.place_stone(4, 2, WHITE)

        stats_plain = AISearchStats(difficulty="Test", search_depth=2)
        score_plain = minimax(
            board=board.copy(),
            depth=2,
            is_maximizing=True,
            ai_player=WHITE,
            alpha=-math.inf,
            beta=math.inf,
            stats=stats_plain,
            max_candidates=8,
            search_radius=1,
            use_alpha_beta=False,
        )

        stats_ab = AISearchStats(difficulty="Test", search_depth=2)
        score_ab = minimax(
            board=board.copy(),
            depth=2,
            is_maximizing=True,
            ai_player=WHITE,
            alpha=-math.inf,
            beta=math.inf,
            stats=stats_ab,
            max_candidates=8,
            search_radius=1,
            use_alpha_beta=True,
        )

        # Alpha-Beta Pruning must produce the exact same score as plain Minimax
        self.assertEqual(score_ab, score_plain)
        # Alpha-Beta should evaluate fewer or equal nodes
        self.assertLessEqual(stats_ab.nodes_evaluated, stats_plain.nodes_evaluated)

    def test_all_difficulties_and_board_sizes(self):
        for size in (9, 15, 19):
            board = Board(size)
            center = size // 2
            board.place_stone(center, center, BLACK)
            for difficulty in DIFFICULTY_CONFIGS:
                move, stats = find_best_move(board, ai_player=WHITE, difficulty=difficulty)
                self.assertIsNotNone(move)
                self.assertTrue(board.is_valid_move(*move))
                self.assertGreaterEqual(stats.nodes_evaluated, 1)
                self.assertGreaterEqual(stats.thinking_time, 0.0)

    def test_heuristic_prefers_winning_position(self):
        board = Board(9)
        for col in range(1, 5):
            board.place_stone(4, col, WHITE)
        score_before = evaluate_board(board, WHITE)

        board.place_stone(4, 5, WHITE)
        score_after = evaluate_board(board, WHITE)
        self.assertGreater(score_after, score_before)


if __name__ == "__main__":
    unittest.main()
