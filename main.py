import sys

import pygame

from interface.game_screen import GameScreen
from interface.menu import MainMenu

WINDOW_WIDTH = 1020
WINDOW_HEIGHT = 720
FPS = 60


def main():
    pygame.init()
    pygame.display.set_caption("Gomoku AI — Minimax & Alpha-Beta Pruning")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    current_screen_name = "menu"
    menu_screen = MainMenu(screen)
    game_screen = None

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if current_screen_name == "menu":
                action = menu_screen.handle_event(event)
                if action is not None:
                    cmd, board_size, difficulty = action
                    if cmd == "play":
                        game_screen = GameScreen(
                            screen,
                            board_size=board_size,
                            difficulty=difficulty,
                        )
                        current_screen_name = "game"
                    elif cmd == "exit":
                        running = False
                        break

            elif current_screen_name == "game" and game_screen is not None:
                result = game_screen.handle_event(event)
                if result == "menu":
                    current_screen_name = "menu"
                    game_screen = None

        if not running:
            break

        if current_screen_name == "menu":
            menu_screen.draw()
        elif current_screen_name == "game" and game_screen is not None:
            game_screen.update()
            game_screen.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
