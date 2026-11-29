import pygame

from ai.minimax import DIFFICULTY_CONFIGS
from game.board import DEFAULT_BOARD_SIZE, SUPPORTED_BOARD_SIZES
from interface.drawing import (
    ACCENT_DANGER,
    ACCENT_DANGER_HOVER,
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_HOVER,
    BG_COLOR,
    PANEL_BORDER,
    PANEL_COLOR,
    TEXT_MUTED,
    TEXT_PRIMARY,
    Button,
    draw_stone,
    get_font,
)


class MainMenu:
    """Main menu for selecting board size, difficulty, and starting a game."""

    def __init__(self, screen):
        self.screen = screen
        self.selected_size = DEFAULT_BOARD_SIZE
        self.selected_difficulty = "Medium"

        self.title_font = get_font(48, bold=True)
        self.subtitle_font = get_font(18)
        self.section_font = get_font(20, bold=True)
        self.btn_font = get_font(18, bold=True)
        self.small_font = get_font(15)

        self.size_buttons = []
        self.difficulty_buttons = []
        self.play_button = None
        self.exit_button = None

        self._build_layout()

    def _build_layout(self):
        width, _ = self.screen.get_size()
        center_x = width // 2

        self.size_buttons = []
        btn_w = 88
        btn_h = 44
        gap = 12
        count = len(SUPPORTED_BOARD_SIZES)
        total_w = count * btn_w + (count - 1) * gap
        start_x = center_x - total_w // 2
        size_y = 275

        for idx, size in enumerate(SUPPORTED_BOARD_SIZES):
            x = start_x + idx * (btn_w + gap)
            is_selected = size == self.selected_size
            btn = Button(
                rect=(x, size_y, btn_w, btn_h),
                text=f"{size}×{size}",
                font=self.btn_font,
                selected=is_selected,
            )
            self.size_buttons.append((size, btn))

        self.difficulty_buttons = []
        difficulties = ["Easy", "Medium", "Hard"]
        diff_w = 150
        diff_h = 46
        diff_gap = 18
        total_diff_w = len(difficulties) * diff_w + (len(difficulties) - 1) * diff_gap
        diff_start_x = center_x - total_diff_w // 2
        diff_y = 390

        for idx, diff in enumerate(difficulties):
            x = diff_start_x + idx * (diff_w + diff_gap)
            is_selected = diff == self.selected_difficulty
            btn = Button(
                rect=(x, diff_y, diff_w, diff_h),
                text=diff,
                font=self.btn_font,
                selected=is_selected,
            )
            self.difficulty_buttons.append((diff, btn))

        self.play_button = Button(
            rect=(center_x - 160, 520, 320, 54),
            text="Play Human vs AI",
            font=get_font(22, bold=True),
            base_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            border_radius=12,
        )
        self.exit_button = Button(
            rect=(center_x - 100, 592, 200, 44),
            text="Exit",
            font=self.btn_font,
            base_color=ACCENT_DANGER,
            hover_color=ACCENT_DANGER_HOVER,
            border_radius=10,
        )

    def handle_event(self, event):
        for size, btn in self.size_buttons:
            if btn.is_clicked(event):
                self.selected_size = size
                for s, b in self.size_buttons:
                    b.selected = s == size
                return None

        for diff, btn in self.difficulty_buttons:
            if btn.is_clicked(event):
                self.selected_difficulty = diff
                for d, b in self.difficulty_buttons:
                    b.selected = d == diff
                return None

        if self.play_button.is_clicked(event):
            return ("play", self.selected_size, self.selected_difficulty)

        if self.exit_button.is_clicked(event):
            return ("exit", None, None)

        return None

    def draw(self):
        self.screen.fill(BG_COLOR)
        width, _ = self.screen.get_size()
        center_x = width // 2
        mouse_pos = pygame.mouse.get_pos()

        card_rect = pygame.Rect(center_x - 360, 55, 720, 610)
        pygame.draw.rect(self.screen, PANEL_COLOR, card_rect, border_radius=18)
        pygame.draw.rect(self.screen, PANEL_BORDER, card_rect, width=2, border_radius=18)

        draw_stone(self.screen, center_x - 175, 118, 18, player=1)
        draw_stone(self.screen, center_x + 175, 118, 18, player=2)

        title_surf = self.title_font.render("Gomoku AI", True, TEXT_PRIMARY)
        self.screen.blit(title_surf, title_surf.get_rect(center=(center_x, 118)))

        sub_surf = self.subtitle_font.render(
            "Human (Black) vs AI (White)  •  Minimax & Alpha-Beta Pruning",
            True,
            TEXT_MUTED,
        )
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(center_x, 165)))

        size_label = self.section_font.render("Select Board Size", True, TEXT_PRIMARY)
        self.screen.blit(size_label, size_label.get_rect(center=(center_x, 242)))
        for _, btn in self.size_buttons:
            btn.draw(self.screen, mouse_pos)

        diff_label = self.section_font.render("Select AI Difficulty", True, TEXT_PRIMARY)
        self.screen.blit(diff_label, diff_label.get_rect(center=(center_x, 358)))
        for _, btn in self.difficulty_buttons:
            btn.draw(self.screen, mouse_pos)

        desc = DIFFICULTY_CONFIGS[self.selected_difficulty]["description"]
        desc_surf = self.small_font.render(desc, True, TEXT_MUTED)
        self.screen.blit(desc_surf, desc_surf.get_rect(center=(center_x, 462)))

        self.play_button.draw(self.screen, mouse_pos)
        self.exit_button.draw(self.screen, mouse_pos)
