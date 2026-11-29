import pygame

BG_COLOR = (28, 33, 42)
PANEL_COLOR = (38, 44, 56)
PANEL_BORDER = (58, 66, 82)

BOARD_WOOD = (222, 184, 112)
BOARD_WOOD_BORDER = (166, 126, 62)
GRID_LINE = (72, 52, 24)
STAR_POINT = (56, 40, 18)

TEXT_PRIMARY = (242, 244, 248)
TEXT_MUTED = (168, 178, 196)

ACCENT_PRIMARY = (76, 158, 255)
ACCENT_PRIMARY_HOVER = (102, 174, 255)
ACCENT_SUCCESS = (64, 196, 126)
ACCENT_DANGER = (224, 92, 92)
ACCENT_DANGER_HOVER = (238, 114, 114)
ACCENT_GOLD = (245, 198, 72)

BTN_DEFAULT = (52, 60, 76)
BTN_HOVER = (68, 78, 98)
BTN_SELECTED = (76, 158, 255)

STONE_BLACK = (24, 26, 30)
STONE_BLACK_HIGHLIGHT = (78, 82, 92)
STONE_WHITE = (244, 244, 240)
STONE_WHITE_SHADOW = (196, 196, 190)


class Button:
    """Clickable rectangular button with hover and selected states."""

    def __init__(
        self,
        rect,
        text,
        font,
        base_color=BTN_DEFAULT,
        hover_color=BTN_HOVER,
        text_color=TEXT_PRIMARY,
        selected=False,
        border_radius=10,
    ):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.base_color = base_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.selected = selected
        self.border_radius = border_radius

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return False
        if event.button != 1:
            return False
        return self.rect.collidepoint(event.pos)

    def draw(self, surface, mouse_pos):
        hovered = self.is_hovered(mouse_pos)
        if self.selected:
            bg = BTN_SELECTED
        elif hovered:
            bg = self.hover_color
        else:
            bg = self.base_color

        pygame.draw.rect(surface, bg, self.rect, border_radius=self.border_radius)

        if self.selected or hovered:
            if self.selected:
                border_color = ACCENT_PRIMARY_HOVER
            else:
                border_color = PANEL_BORDER
            pygame.draw.rect(
                surface,
                border_color,
                self.rect,
                width=2,
                border_radius=self.border_radius,
            )

        label = self.font.render(self.text, True, self.text_color)
        label_rect = label.get_rect(center=self.rect.center)
        surface.blit(label, label_rect)


def get_font(size, bold=False):
    return pygame.font.SysFont("segoeui,arial,helvetica", size, bold=bold)


def draw_stone(surface, center_x, center_y, radius, player, alpha=255, scale=1.0):
    r = max(2, int(radius * scale))
    diameter = r * 2 + 6
    stone_surf = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
    cx = diameter // 2
    cy = diameter // 2

    if alpha == 255:
        pygame.draw.circle(stone_surf, (40, 28, 12, 85), (cx + 2, cy + 3), r)

    if player == 1:
        color = (STONE_BLACK[0], STONE_BLACK[1], STONE_BLACK[2], alpha)
        pygame.draw.circle(stone_surf, color, (cx, cy), r)

        hl_r = max(2, r // 3)
        hl_alpha = min(alpha, 160)
        hl_color = (
            STONE_BLACK_HIGHLIGHT[0],
            STONE_BLACK_HIGHLIGHT[1],
            STONE_BLACK_HIGHLIGHT[2],
            hl_alpha,
        )
        pygame.draw.circle(stone_surf, hl_color, (cx - r // 3, cy - r // 3), hl_r)
    else:
        color = (STONE_WHITE[0], STONE_WHITE[1], STONE_WHITE[2], alpha)
        pygame.draw.circle(stone_surf, color, (cx, cy), r)

        rim_color = (
            STONE_WHITE_SHADOW[0],
            STONE_WHITE_SHADOW[1],
            STONE_WHITE_SHADOW[2],
            alpha,
        )
        pygame.draw.circle(stone_surf, rim_color, (cx, cy), r, width=max(1, r // 8))

        hl_r = max(2, r // 4)
        hl_alpha = min(alpha, 210)
        pygame.draw.circle(
            stone_surf,
            (255, 255, 255, hl_alpha),
            (cx - r // 3, cy - r // 3),
            hl_r,
        )

    surface.blit(stone_surf, (center_x - cx, center_y - cy))


def get_star_points(board_size):
    center = board_size // 2
    points = [(center, center)]

    if board_size >= 13:
        offset = 3
        far = board_size - 1 - offset
        points.append((offset, offset))
        points.append((offset, far))
        points.append((far, offset))
        points.append((far, far))
    elif board_size >= 9:
        offset = 2
        far = board_size - 1 - offset
        points.append((offset, offset))
        points.append((offset, far))
        points.append((far, offset))
        points.append((far, far))

    return points
