"""Paddle entity for player/CPU movement."""

import pygame


class Paddle:
    def __init__(self, x, y, width, height, speed):
        self.x = float(x)
        self.y = float(y)
        self.width = width
        self.height = height
        self.speed = speed
        self.dir_y = 0

    def move(self, screen_height):
        self.y += self.dir_y * self.speed
        if self.y < 0:
            self.y = 0
        if self.y + self.height > screen_height:
            self.y = screen_height - self.height

    def draw(self, screen, color):
        rect = self.get_rect()
        pygame.draw.rect(screen, color, rect, border_radius=10)

        # Small highlight line for a polished paddle look.
        highlight = rect.inflate(-8, -8)
        pygame.draw.rect(screen, (255, 255, 255, 28), highlight, width=2, border_radius=8)

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)
