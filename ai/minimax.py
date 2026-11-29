import math
import time

from ai.heuristic import SCORE_FIVE, evaluate_board
from ai.move_generator import generate_candidate_moves
from game.board import WHITE
from game.rules import check_winner_at, get_opponent, is_terminal_state

DIFFICULTY_CONFIGS = {
    "Easy": {
        "depth": 1,
        "max_candidates": 8,
        "search_radius": 1,
        "defense_weight": 1.0,
        "description": "Depth 1 lookahead, 8 candidate moves, radius 1.",
    },
    "Medium": {
        "depth": 2,
        "max_candidates": 14,
        "search_radius": 2,
        "defense_weight": 1.1,
        "description": "Depth 2 lookahead, 14 candidate moves, radius 2.",
    },
    "Hard": {
        "depth": 3,
        "max_candidates": 18,
        "search_radius": 2,
        "defense_weight": 1.25,
        "description": "Depth 3 lookahead, 18 candidate moves, radius 2, strong defense.",
    },
}


class AISearchStats:
    """Stores performance statistics for one AI move calculation."""

    def __init__(self, difficulty="Medium", search_depth=2):
        self.difficulty = difficulty
        self.search_depth = search_depth
        self.nodes_evaluated = 0
        self.pruned_branches = 0
        self.thinking_time = 0.0
        self.best_score = 0


def _find_immediate_winning_move(board, player, candidates):
    for row, col in candidates:
        board.place_stone(row, col, player)
        winner, _ = check_winner_at(board, row, col)
        board.remove_stone(row, col)
        if winner == player:
            return (row, col)
    return None


def minimax(
    board,
    depth,
    is_maximizing,
    ai_player,
    alpha,
    beta,
    stats,
    max_candidates=None,
    search_radius=2,
    defense_weight=1.1,
    use_alpha_beta=True,
):
    stats.nodes_evaluated += 1

    is_terminal, winner, _ = is_terminal_state(board)
    if is_terminal:
        if winner == ai_player:
            return SCORE_FIVE + depth
        if winner is not None:
            return -(SCORE_FIVE + depth)
        return 0

    if depth == 0:
        return evaluate_board(board, ai_player, defense_weight)

    opponent = get_opponent(ai_player)
    if is_maximizing:
        active_player = ai_player
    else:
        active_player = opponent

    candidates = generate_candidate_moves(
        board,
        ai_player=active_player,
        max_candidates=max_candidates,
        search_radius=search_radius,
    )

    if is_maximizing:
        best_score = -math.inf

        for row, col in candidates:
            board.place_stone(row, col, ai_player)
            score = minimax(
                board,
                depth - 1,
                False,
                ai_player,
                alpha,
                beta,
                stats,
                max_candidates,
                search_radius,
                defense_weight,
                use_alpha_beta,
            )
            board.remove_stone(row, col)

            if score > best_score:
                best_score = score

            if use_alpha_beta:
                if best_score > alpha:
                    alpha = best_score
                # Beta cutoff: minimizing player already has a better option.
                if beta <= alpha:
                    stats.pruned_branches += 1
                    break

        return best_score

    else:
        best_score = math.inf

        for row, col in candidates:
            board.place_stone(row, col, opponent)
            score = minimax(
                board,
                depth - 1,
                True,
                ai_player,
                alpha,
                beta,
                stats,
                max_candidates,
                search_radius,
                defense_weight,
                use_alpha_beta,
            )
            board.remove_stone(row, col)

            if score < best_score:
                best_score = score

            if use_alpha_beta:
                if best_score < beta:
                    beta = best_score
                # Alpha cutoff: maximizing player already has a better option.
                if beta <= alpha:
                    stats.pruned_branches += 1
                    break

        return best_score


def find_best_move(
    board,
    ai_player=WHITE,
    difficulty="Medium",
    use_alpha_beta=True,
    depth_override=None,
    max_candidates_override=None,
):
    if difficulty in DIFFICULTY_CONFIGS:
        config = DIFFICULTY_CONFIGS[difficulty]
    else:
        config = DIFFICULTY_CONFIGS["Medium"]

    if depth_override is not None:
        depth = depth_override
    else:
        depth = config["depth"]

    if max_candidates_override is not None:
        max_candidates = max_candidates_override
    else:
        max_candidates = config["max_candidates"]

    search_radius = config["search_radius"]
    defense_weight = config["defense_weight"]

    stats = AISearchStats(difficulty=difficulty, search_depth=depth)
    start_time = time.perf_counter()

    if board.is_full():
        stats.thinking_time = time.perf_counter() - start_time
        return None, stats

    candidates = generate_candidate_moves(
        board,
        ai_player=ai_player,
        max_candidates=max_candidates,
        search_radius=search_radius,
    )

    if len(candidates) == 0:
        stats.thinking_time = time.perf_counter() - start_time
        return None, stats

    winning_move = _find_immediate_winning_move(board, ai_player, candidates)
    if winning_move is not None:
        stats.nodes_evaluated = 1
        stats.best_score = SCORE_FIVE + depth
        stats.thinking_time = time.perf_counter() - start_time
        return winning_move, stats

    opponent = get_opponent(ai_player)
    opp_winning_move = _find_immediate_winning_move(board, opponent, candidates)
    if opp_winning_move is not None:
        stats.nodes_evaluated = 1
        stats.best_score = evaluate_board(board, ai_player, defense_weight)
        stats.thinking_time = time.perf_counter() - start_time
        return opp_winning_move, stats

    best_move = candidates[0]
    best_score = -math.inf
    alpha = -math.inf
    beta = math.inf

    for row, col in candidates:
        board.place_stone(row, col, ai_player)
        score = minimax(
            board,
            depth - 1,
            False,
            ai_player,
            alpha,
            beta,
            stats,
            max_candidates,
            search_radius,
            defense_weight,
            use_alpha_beta,
        )
        board.remove_stone(row, col)

        if score > best_score:
            best_score = score
            best_move = (row, col)

        if use_alpha_beta:
            if best_score > alpha:
                alpha = best_score

    stats.best_score = best_score
    stats.thinking_time = time.perf_counter() - start_time
    return best_move, stats
