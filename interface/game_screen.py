import threading
import time

import pygame

from ai.minimax import AISearchStats, find_best_move
from game.board import BLACK, EMPTY, WHITE, Board
from game.rules import check_draw, check_winner_at, switch_turn
from interface.drawing import (
    ACCENT_DANGER,
    ACCENT_DANGER_HOVER,
    ACCENT_GOLD,
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_HOVER,
    ACCENT_SUCCESS,
    BG_COLOR,
    BOARD_WOOD,
    BOARD_WOOD_BORDER,
    BTN_DEFAULT,
    BTN_HOVER,
    GRID_LINE,
    PANEL_BORDER,
    PANEL_COLOR,
    STAR_POINT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    Button,
    draw_stone,
    get_font,
    get_star_points,
)


class GameScreen:
    """Gameplay screen with wooden board, turn info, AI stats, and controls."""

    def __init__(self, screen, board_size=15, difficulty="Medium"):
        self.screen = screen
        self.board_size = board_size
        self.difficulty = difficulty

        self.board = Board(board_size)
        self.current_player = BLACK
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.is_draw = False

        self.ai_thinking = False
        self._ai_result = None
        self._ai_thread = None
        self.last_stats = AISearchStats(difficulty=difficulty, search_depth=0)
        self.show_ai_stats = True

        self.stone_anim_times = {}

        self.header_font = get_font(26, bold=True)
        self.section_font = get_font(18, bold=True)
        self.body_font = get_font(16)
        self.small_font = get_font(14)
        self.btn_font = get_font(17, bold=True)
        self.modal_title_font = get_font(32, bold=True)

        self._compute_geometry()
        self._build_buttons()

    def _compute_geometry(self):
        win_w, win_h = self.screen.get_size()
        sidebar_w = 290
        available_board_area = min(win_w - sidebar_w - 60, win_h - 60)

        self.board_margin = 34
        grid_span = available_board_area - 2 * self.board_margin
        self.cell_size = max(18, grid_span // (self.board_size - 1))

        actual_grid_span = self.cell_size * (self.board_size - 1)
        self.board_pixel_size = actual_grid_span + 2 * self.board_margin

        left_area_w = win_w - sidebar_w
        self.board_x = (left_area_w - self.board_pixel_size) // 2
        self.board_y = (win_h - self.board_pixel_size) // 2

        self.grid_origin_x = self.board_x + self.board_margin
        self.grid_origin_y = self.board_y + self.board_margin
        self.stone_radius = max(7, int(self.cell_size * 0.43))

        self.sidebar_x = win_w - sidebar_w - 16
        self.sidebar_w = sidebar_w

    def _build_buttons(self):
        bx = self.sidebar_x + 20
        bw = self.sidebar_w - 40

        self.stats_toggle_btn = Button(
            rect=(bx, 488, bw, 36),
            text="Hide AI Stats",
            font=self.small_font,
            base_color=BTN_DEFAULT,
            hover_color=BTN_HOVER,
            border_radius=8,
        )
        self.restart_btn = Button(
            rect=(bx, 560, bw, 44),
            text="Restart Game",
            font=self.btn_font,
            base_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            border_radius=10,
        )
        self.menu_btn = Button(
            rect=(bx, 616, bw, 44),
            text="Main Menu",
            font=self.btn_font,
            base_color=ACCENT_DANGER,
            hover_color=ACCENT_DANGER_HOVER,
            border_radius=10,
        )

        board_cx = self.board_x + self.board_pixel_size // 2
        board_cy = self.board_y + self.board_pixel_size // 2
        self.play_again_btn = Button(
            rect=(board_cx - 145, board_cy + 25, 135, 44),
            text="Play Again",
            font=self.btn_font,
            base_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            border_radius=10,
        )
        self.modal_menu_btn = Button(
            rect=(board_cx + 10, board_cy + 25, 135, 44),
            text="Main Menu",
            font=self.btn_font,
            base_color=BTN_DEFAULT,
            hover_color=BTN_HOVER,
            border_radius=10,
        )

    def reset_game(self):
        if self.ai_thinking:
            return

        self.board.reset()
        self.current_player = BLACK
        self.game_over = False
        self.winner = None
        self.winning_cells = []
        self.is_draw = False
        self._ai_result = None
        self.stone_anim_times.clear()
        self.last_stats = AISearchStats(difficulty=self.difficulty, search_depth=0)

    def _pixel_to_board(self, pos):
        mx, my = pos
        rel_x = mx - self.grid_origin_x
        rel_y = my - self.grid_origin_y

        col = round(rel_x / self.cell_size)
        row = round(rel_y / self.cell_size)

        if not self.board.is_within_bounds(row, col):
            return None

        inter_x = self.grid_origin_x + col * self.cell_size
        inter_y = self.grid_origin_y + row * self.cell_size
        dist_sq = (mx - inter_x) ** 2 + (my - inter_y) ** 2
        if dist_sq <= (self.cell_size * 0.48) ** 2:
            return (row, col)
        return None

    def _apply_move(self, row, col, player):
        if not self.board.place_stone(row, col, player):
            return False

        self.stone_anim_times[(row, col)] = time.perf_counter()

        winner, cells = check_winner_at(self.board, row, col)
        if winner is not None:
            self.game_over = True
            self.winner = winner
            if cells is not None:
                self.winning_cells = cells
            else:
                self.winning_cells = []
        elif check_draw(self.board):
            self.game_over = True
            self.is_draw = True
        else:
            self.current_player = switch_turn(self.current_player)

        return True

    def _run_ai_worker(self, board_snapshot):
        move, stats = find_best_move(
            board_snapshot,
            ai_player=WHITE,
            difficulty=self.difficulty,
        )
        self._ai_result = (move, stats)

    def _start_ai_turn(self):
        # Run AI search in a background thread so the window stays responsive.
        self.ai_thinking = True
        self._ai_result = None
        board_snapshot = self.board.copy()

        self._ai_thread = threading.Thread(
            target=self._run_ai_worker,
            args=(board_snapshot,),
            daemon=True,
        )
        self._ai_thread.start()

    def update(self):
        if self.ai_thinking and self._ai_result is not None:
            move, stats = self._ai_result
            self.last_stats = stats
            self.ai_thinking = False
            self._ai_result = None

            if move is not None and not self.game_over:
                self._apply_move(move[0], move[1], WHITE)

    def handle_event(self, event):
        if self.stats_toggle_btn.is_clicked(event):
            self.show_ai_stats = not self.show_ai_stats
            if self.show_ai_stats:
                self.stats_toggle_btn.text = "Hide AI Stats"
            else:
                self.stats_toggle_btn.text = "Show AI Stats"
            return None

        if self.restart_btn.is_clicked(event):
            self.reset_game()
            return None

        if self.menu_btn.is_clicked(event):
            if not self.ai_thinking:
                return "menu"
            return None

        if self.game_over:
            if self.play_again_btn.is_clicked(event):
                self.reset_game()
                return None
            if self.modal_menu_btn.is_clicked(event):
                return "menu"
            return None

        if (
            self.current_player == BLACK
            and not self.ai_thinking
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):
            cell = self._pixel_to_board(event.pos)
            if cell is not None:
                row, col = cell
                if self._apply_move(row, col, BLACK):
                    if not self.game_over and self.current_player == WHITE:
                        self._start_ai_turn()

        return None

    def _draw_board(self, mouse_pos):
        board_rect = pygame.Rect(
            self.board_x,
            self.board_y,
            self.board_pixel_size,
            self.board_pixel_size,
        )
        pygame.draw.rect(self.screen, BOARD_WOOD, board_rect, border_radius=12)
        pygame.draw.rect(
            self.screen, BOARD_WOOD_BORDER, board_rect, width=4, border_radius=12
        )

        end_x = self.grid_origin_x + (self.board_size - 1) * self.cell_size
        end_y = self.grid_origin_y + (self.board_size - 1) * self.cell_size

        for i in range(self.board_size):
            x = self.grid_origin_x + i * self.cell_size
            y = self.grid_origin_y + i * self.cell_size
            pygame.draw.line(
                self.screen, GRID_LINE, (self.grid_origin_x, y), (end_x, y), 1
            )
            pygame.draw.line(
                self.screen, GRID_LINE, (x, self.grid_origin_y), (x, end_y), 1
            )

        for r, c in get_star_points(self.board_size):
            sx = self.grid_origin_x + c * self.cell_size
            sy = self.grid_origin_y + r * self.cell_size
            pygame.draw.circle(self.screen, STAR_POINT, (sx, sy), 4)

        if not self.game_over and self.current_player == BLACK and not self.ai_thinking:
            hover_cell = self._pixel_to_board(mouse_pos)
            if hover_cell is not None:
                hr, hc = hover_cell
                if self.board.is_valid_move(hr, hc):
                    hx = self.grid_origin_x + hc * self.cell_size
                    hy = self.grid_origin_y + hr * self.cell_size
                    draw_stone(
                        self.screen, hx, hy, self.stone_radius, BLACK, alpha=110
                    )

        now = time.perf_counter()
        for row in range(self.board_size):
            for col in range(self.board_size):
                stone = self.board.grid[row][col]
                if stone != EMPTY:
                    sx = self.grid_origin_x + col * self.cell_size
                    sy = self.grid_origin_y + row * self.cell_size

                    scale = 1.0
                    anim_start = self.stone_anim_times.get((row, col))
                    if anim_start is not None:
                        elapsed = now - anim_start
                        if elapsed < 0.12:
                            scale = 0.6 + 0.4 * (elapsed / 0.12)

                    draw_stone(
                        self.screen, sx, sy, self.stone_radius, stone, scale=scale
                    )

        last_move = self.board.get_last_move()
        if last_move is not None:
            lr, lc, lplayer = last_move
            lx = self.grid_origin_x + lc * self.cell_size
            ly = self.grid_origin_y + lr * self.cell_size
            if lplayer == BLACK:
                dot_color = ACCENT_GOLD
            else:
                dot_color = ACCENT_PRIMARY
            pygame.draw.circle(self.screen, dot_color, (lx, ly), 4)

        for wr, wc in self.winning_cells:
            wx = self.grid_origin_x + wc * self.cell_size
            wy = self.grid_origin_y + wr * self.cell_size
            pygame.draw.circle(
                self.screen, ACCENT_SUCCESS, (wx, wy), self.stone_radius + 3, width=3
            )

    def _draw_sidebar(self, mouse_pos):
        panel_rect = pygame.Rect(self.sidebar_x, 20, self.sidebar_w, 680)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect, border_radius=14)
        pygame.draw.rect(
            self.screen, PANEL_BORDER, panel_rect, width=2, border_radius=14
        )

        x = self.sidebar_x + 20
        title = self.header_font.render("Gomoku AI", True, TEXT_PRIMARY)
        self.screen.blit(title, (x, 38))

        status_rect = pygame.Rect(x, 86, self.sidebar_w - 40, 92)
        pygame.draw.rect(self.screen, BG_COLOR, status_rect, border_radius=10)
        pygame.draw.rect(
            self.screen, PANEL_BORDER, status_rect, width=1, border_radius=10
        )

        turn_label = self.small_font.render("CURRENT STATUS", True, TEXT_MUTED)
        self.screen.blit(turn_label, (x + 14, 98))

        if self.game_over:
            if self.is_draw:
                status_text = "Draw! Board Full"
                status_color = ACCENT_GOLD
            elif self.winner == BLACK:
                status_text = "You Win! (Black)"
                status_color = ACCENT_SUCCESS
            else:
                status_text = "AI Wins! (White)"
                status_color = ACCENT_DANGER
            text_surf = self.section_font.render(status_text, True, status_color)
            self.screen.blit(text_surf, (x + 14, 130))
        elif self.ai_thinking:
            dots = "." * (int(time.perf_counter() * 3) % 4)
            draw_stone(self.screen, x + 28, 142, 12, WHITE)
            text_surf = self.section_font.render(
                f"AI Thinking{dots}", True, ACCENT_GOLD
            )
            self.screen.blit(text_surf, (x + 50, 130))
        else:
            draw_stone(self.screen, x + 28, 142, 12, BLACK)
            text_surf = self.section_font.render(
                "Your Turn (Black)", True, TEXT_PRIMARY
            )
            self.screen.blit(text_surf, (x + 50, 130))

        info_y = 200
        info_items = [
            ("Board Size:", f"{self.board_size} × {self.board_size}"),
            ("Difficulty:", self.difficulty),
            ("Moves Played:", str(self.board.stone_count)),
        ]
        for label_text, val_text in info_items:
            lbl = self.body_font.render(label_text, True, TEXT_MUTED)
            val = self.body_font.render(val_text, True, TEXT_PRIMARY)
            self.screen.blit(lbl, (x, info_y))
            self.screen.blit(
                val, (self.sidebar_x + self.sidebar_w - 20 - val.get_width(), info_y)
            )
            info_y += 30

        if self.show_ai_stats:
            stats_rect = pygame.Rect(x, 306, self.sidebar_w - 40, 168)
            pygame.draw.rect(self.screen, BG_COLOR, stats_rect, border_radius=10)
            pygame.draw.rect(
                self.screen, PANEL_BORDER, stats_rect, width=1, border_radius=10
            )

            stats_title = self.small_font.render(
                "AI SEARCH STATISTICS", True, ACCENT_PRIMARY
            )
            self.screen.blit(stats_title, (x + 14, 318))

            stat_rows = [
                ("Search Depth:", str(self.last_stats.search_depth)),
                ("Nodes Evaluated:", f"{self.last_stats.nodes_evaluated:,}"),
                ("Branches Pruned:", f"{self.last_stats.pruned_branches:,}"),
                (
                    "Thinking Time:",
                    f"{self.last_stats.thinking_time * 1000:.1f} ms",
                ),
            ]
            sy = 350
            for s_lbl, s_val in stat_rows:
                l_surf = self.small_font.render(s_lbl, True, TEXT_MUTED)
                v_surf = self.small_font.render(s_val, True, TEXT_PRIMARY)
                self.screen.blit(l_surf, (x + 14, sy))
                self.screen.blit(
                    v_surf,
                    (
                        self.sidebar_x + self.sidebar_w - 34 - v_surf.get_width(),
                        sy,
                    ),
                )
                sy += 28

        self.stats_toggle_btn.draw(self.screen, mouse_pos)
        self.restart_btn.draw(self.screen, mouse_pos)
        self.menu_btn.draw(self.screen, mouse_pos)

    def _draw_game_over_modal(self, mouse_pos):
        board_cx = self.board_x + self.board_pixel_size // 2
        board_cy = self.board_y + self.board_pixel_size // 2

        modal_w, modal_h = 340, 175
        modal_rect = pygame.Rect(
            board_cx - modal_w // 2, board_cy - modal_h // 2, modal_w, modal_h
        )

        overlay = pygame.Surface(
            (self.board_pixel_size, self.board_pixel_size), pygame.SRCALPHA
        )
        overlay.fill((15, 18, 24, 115))
        self.screen.blit(overlay, (self.board_x, self.board_y))

        pygame.draw.rect(self.screen, PANEL_COLOR, modal_rect, border_radius=14)
        pygame.draw.rect(
            self.screen, PANEL_BORDER, modal_rect, width=2, border_radius=14
        )

        if self.is_draw:
            title_text = "Game Draw!"
            sub_text = "The board is completely full."
            title_color = ACCENT_GOLD
        elif self.winner == BLACK:
            title_text = "You Win!"
            sub_text = "Five in a row with Black stones."
            title_color = ACCENT_SUCCESS
        else:
            title_text = "AI Wins!"
            sub_text = "Five in a row with White stones."
            title_color = ACCENT_DANGER

        t_surf = self.modal_title_font.render(title_text, True, title_color)
        s_surf = self.body_font.render(sub_text, True, TEXT_MUTED)
        self.screen.blit(t_surf, t_surf.get_rect(center=(board_cx, board_cy - 45)))
        self.screen.blit(s_surf, s_surf.get_rect(center=(board_cx, board_cy - 10)))

        self.play_again_btn.draw(self.screen, mouse_pos)
        self.modal_menu_btn.draw(self.screen, mouse_pos)

    def draw(self):
        self.screen.fill(BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()

        self._draw_board(mouse_pos)
        self._draw_sidebar(mouse_pos)

        if self.game_over:
            self._draw_game_over_modal(mouse_pos)
