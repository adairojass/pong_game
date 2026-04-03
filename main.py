"""Entry point for the Pong game."""

import pygame

from config import HEIGHT, TITLE, WIDTH
from game import Game


class DisplayManager:
    def __init__(self):
        self.fullscreen = False

    def build_screen(self):
        flags = pygame.SCALED
        if self.fullscreen:
            flags |= pygame.FULLSCREEN
        return pygame.display.set_mode((WIDTH, HEIGHT), flags)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        return self.build_screen()


def main():
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()

    try:
        pygame.mixer.init()
    except pygame.error:
        # Audio is optional: game keeps running even if mixer init fails.
        pass

    display_manager = DisplayManager()
    screen = display_manager.build_screen()
    pygame.display.set_caption(TITLE)

    game = Game(screen, toggle_fullscreen_callback=display_manager.toggle_fullscreen)
    game.run()

    pygame.quit()


if __name__ == "__main__":
    main()
