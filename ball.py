"""Ball entity and physics helpers."""

import math
import random

import pygame


class Ball:
    def __init__(self, x, y, radius, start_speed):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.start_speed = float(start_speed)
        self.speedX = 0.0
        self.speedY = 0.0
        self.reset((x, y))

    def move(self):
        self.x += self.speedX
        self.y += self.speedY

    def bounce(self, invert_x=False, invert_y=False):
        if invert_x:
            self.speedX *= -1
        if invert_y:
            self.speedY *= -1

    def reset(self, center, serve_to=None):
        self.x, self.y = float(center[0]), float(center[1])

        if serve_to == 1:
            horizontal = -1
        elif serve_to == 2:
            horizontal = 1
        else:
            horizontal = random.choice([-1, 1])

        angle = math.radians(random.uniform(-32, 32))
        self.speedX = horizontal * self.start_speed * math.cos(angle)
        self.speedY = self.start_speed * math.sin(angle)

    def draw(self, screen, color):
        center = (int(self.x), int(self.y))
        pygame.draw.circle(screen, color, center, self.radius)
        pygame.draw.circle(screen, (255, 255, 255), center, self.radius, width=2)

    def get_rect(self):
        return pygame.Rect(
            int(self.x - self.radius),
            int(self.y - self.radius),
            self.radius * 2,
            self.radius * 2,
        )
