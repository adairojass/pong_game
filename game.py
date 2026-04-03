"""Main game coordinator and loop."""

from array import array
import math
import os

import pygame

from ball import Ball
from config import (
    BALL_MAX_SPEED,
    BALL_RADIUS,
    BALL_SPEED_INCREMENT,
    BALL_START_SPEED,
    BUTTON_HEIGHT,
    BUTTON_WIDTH,
    CENTER_DASH_GAP,
    CENTER_DASH_HEIGHT,
    CENTER_DASH_WIDTH,
    COLOR_ACCENT,
    COLOR_ACCENT_SOFT,
    COLOR_BALL,
    COLOR_BG_BOTTOM,
    COLOR_BG_TOP,
    COLOR_OVERLAY,
    COLOR_PADDLE_1,
    COLOR_PADDLE_2,
    COLOR_TEXT,
    COLOR_TEXT_MUTED,
    CPU_DIFFICULTY_DEFAULT,
    CPU_DIFFICULTY_MAX,
    CPU_DIFFICULTY_MIN,
    CPU_DIFFICULTY_STEP,
    FPS,
    HEIGHT,
    PADDLE_HEIGHT,
    PADDLE_SPEED,
    PADDLE_WIDTH,
    SCORE_TO_WIN,
    WIDTH,
)
from input_handler import InputHandler
from paddle import Paddle
from score import Score


class Game:
    def __init__(self, screen, toggle_fullscreen_callback=None):
        self.screen = screen
        self.toggle_fullscreen_callback = toggle_fullscreen_callback
        self.clock = pygame.time.Clock()
        self.running = True

        self.font_ui = pygame.font.Font(None, 34)
        self.font_score = pygame.font.Font(None, 84)
        self.font_title = pygame.font.Font(None, 92)

        self.state = "INICIO"
        self.cpu_enabled = False
        self.cpu_difficulty = CPU_DIFFICULTY_DEFAULT

        self.paddle1 = Paddle(36, HEIGHT / 2 - PADDLE_HEIGHT / 2, PADDLE_WIDTH, PADDLE_HEIGHT, PADDLE_SPEED)
        self.paddle2 = Paddle(
            WIDTH - 36 - PADDLE_WIDTH,
            HEIGHT / 2 - PADDLE_HEIGHT / 2,
            PADDLE_WIDTH,
            PADDLE_HEIGHT,
            PADDLE_SPEED,
        )
        self.ball = Ball(WIDTH / 2, HEIGHT / 2, BALL_RADIUS, BALL_START_SPEED)
        self.score = Score()
        self.input_handler = InputHandler()

        self.winner = None
        self.ball_trail = []

        self.restart_button = pygame.Rect(
            WIDTH // 2 - BUTTON_WIDTH // 2,
            HEIGHT // 2 + 70,
            BUTTON_WIDTH,
            BUTTON_HEIGHT,
        )

        self.sounds = self._load_sounds()

    def _load_sounds(self):
        sounds = {"hit": None, "score": None}

        if not pygame.mixer.get_init():
            return sounds

        hit_path = os.path.join("assets", "sounds", "hit.wav")
        score_path = os.path.join("assets", "sounds", "score.wav")

        if os.path.exists(hit_path):
            sounds["hit"] = pygame.mixer.Sound(hit_path)
        else:
            sounds["hit"] = self._generate_tone(660, 0.08, 0.35)

        if os.path.exists(score_path):
            sounds["score"] = pygame.mixer.Sound(score_path)
        else:
            sounds["score"] = self._generate_tone(320, 0.18, 0.42)

        return sounds

    def _generate_tone(self, frequency, duration, volume):
        sample_rate = 44100
        sample_count = int(sample_rate * duration)
        amplitude = int(32767 * max(0.0, min(1.0, volume)))

        audio = array("h")
        for i in range(sample_count):
            envelope = 1.0 - (i / sample_count)
            sample = int(amplitude * envelope * math.sin((2.0 * math.pi * frequency * i) / sample_rate))
            audio.append(sample)

        try:
            return pygame.mixer.Sound(buffer=audio.tobytes())
        except pygame.error:
            return None

    def _play_sound(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    def _start_new_match(self, cpu_enabled):
        self.cpu_enabled = cpu_enabled
        self.score = Score()
        self.winner = None
        self.paddle1.y = HEIGHT / 2 - self.paddle1.height / 2
        self.paddle2.y = HEIGHT / 2 - self.paddle2.height / 2
        self.ball = Ball(WIDTH / 2, HEIGHT / 2, BALL_RADIUS, BALL_START_SPEED)
        self.ball_trail.clear()
        self.state = "JUGANDO"

    def _reset_ball_after_point(self, serve_to):
        self.ball_trail.clear()
        self.ball.reset((WIDTH / 2, HEIGHT / 2), serve_to=serve_to)

    def _draw_background(self):
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(COLOR_BG_TOP[0] * (1 - t) + COLOR_BG_BOTTOM[0] * t)
            g = int(COLOR_BG_TOP[1] * (1 - t) + COLOR_BG_BOTTOM[1] * t)
            b = int(COLOR_BG_TOP[2] * (1 - t) + COLOR_BG_BOTTOM[2] * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (WIDTH, y))

        for y in range(0, HEIGHT, CENTER_DASH_HEIGHT + CENTER_DASH_GAP):
            dash = pygame.Rect(
                WIDTH // 2 - CENTER_DASH_WIDTH // 2,
                y,
                CENTER_DASH_WIDTH,
                CENTER_DASH_HEIGHT,
            )
            pygame.draw.rect(self.screen, COLOR_ACCENT_SOFT, dash, border_radius=3)

    def _draw_trail(self):
        for i, (x, y) in enumerate(self.ball_trail):
            alpha = int(180 * ((i + 1) / max(1, len(self.ball_trail))))
            radius = max(2, self.ball.radius - 5 + i // 2)
            trail_surface = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surface, (255, 206, 86, alpha // 3), (radius + 1, radius + 1), radius)
            self.screen.blit(trail_surface, (x - radius - 1, y - radius - 1))

    def _draw_overlay(self, lines):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLOR_OVERLAY)
        self.screen.blit(overlay, (0, 0))

        y = HEIGHT // 2 - (len(lines) * 20)
        for line, color, font in lines:
            text = font.render(line, True, color)
            self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, y))
            y += 44

    def _draw_start_menu(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((4, 8, 16, 185))
        self.screen.blit(overlay, (0, 0))

        t = pygame.time.get_ticks() * 0.002
        pulse = (math.sin(t) + 1.0) * 0.5

        for i in range(5):
            orb_x = int((i + 1) * WIDTH / 6 + math.sin(t + i * 0.7) * 28)
            orb_y = int(120 + math.cos(t * 1.3 + i) * 20)
            orb_r = 14 + i
            orb = pygame.Surface((orb_r * 4, orb_r * 4), pygame.SRCALPHA)
            pygame.draw.circle(orb, (59, 225, 204, 26), (orb_r * 2, orb_r * 2), orb_r)
            self.screen.blit(orb, (orb_x - orb_r * 2, orb_y - orb_r * 2))

        shadow = self.font_title.render("PONG", True, (0, 0, 0))
        title = self.font_title.render("PONG", True, COLOR_TEXT)
        self.screen.blit(shadow, (WIDTH // 2 - shadow.get_width() // 2 + 3, 70 + 3))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 70))

        subtitle = self.font_ui.render("EDICION ARCADE", True, COLOR_ACCENT)
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 154))

        line_width = int(180 + pulse * 120)
        pygame.draw.rect(
            self.screen,
            COLOR_ACCENT_SOFT,
            pygame.Rect(WIDTH // 2 - line_width // 2, 194, line_width, 4),
            border_radius=4,
        )

        card_w = 300
        card_h = 110
        gap = 24
        top = 244
        left = WIDTH // 2 - card_w - gap // 2
        right = WIDTH // 2 + gap // 2
        cards = [
            (pygame.Rect(left, top, card_w, card_h), "1", "DOS JUGADORES", "W/S vs Flechas"),
            (pygame.Rect(right, top, card_w, card_h), "2", "JUGAR VS CPU", "Dificultad ajustable"),
        ]

        for idx, (rect, key_label, mode_label, desc) in enumerate(cards):
            glow = pygame.Surface((rect.width + 14, rect.height + 14), pygame.SRCALPHA)
            glow_color = (83, 170, 255, 80) if idx == 0 else (255, 113, 157, 80)
            pygame.draw.rect(glow, glow_color, glow.get_rect(), border_radius=16)
            self.screen.blit(glow, (rect.x - 7, rect.y - 7))

            pygame.draw.rect(self.screen, (16, 24, 42), rect, border_radius=14)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, width=2, border_radius=14)

            key_badge = pygame.Rect(rect.x + 16, rect.y + 16, 32, 32)
            pygame.draw.rect(self.screen, COLOR_ACCENT, key_badge, border_radius=8)
            key_text = self.font_ui.render(key_label, True, (7, 12, 24))
            self.screen.blit(
                key_text,
                (
                    key_badge.centerx - key_text.get_width() // 2,
                    key_badge.centery - key_text.get_height() // 2,
                ),
            )

            mode_text = self.font_ui.render(mode_label, True, COLOR_TEXT)
            desc_text = self.font_ui.render(desc, True, COLOR_TEXT_MUTED)
            self.screen.blit(mode_text, (rect.x + 58, rect.y + 18))
            self.screen.blit(desc_text, (rect.x + 58, rect.y + 58))

        hint_alpha = 150 + int(95 * pulse)
        hint_surface = self.font_ui.render("Presiona 1 o 2 para comenzar", True, (235, 240, 255))
        hint = pygame.Surface((hint_surface.get_width(), hint_surface.get_height()), pygame.SRCALPHA)
        hint.blit(hint_surface, (0, 0))
        hint.set_alpha(hint_alpha)
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 412))

        controls = self.font_ui.render("P: Pausa  |  ESC: Menu  |  [ ]: Dificultad CPU", True, COLOR_TEXT_MUTED)
        self.screen.blit(controls, (WIDTH // 2 - controls.get_width() // 2, 460))

    def _dynamic_paddle_bounce(self, paddle, is_left):
        paddle_center = paddle.y + paddle.height / 2
        relative_intersection = (self.ball.y - paddle_center) / (paddle.height / 2)
        relative_intersection = max(-1.0, min(1.0, relative_intersection))

        max_angle = math.radians(60)
        bounce_angle = relative_intersection * max_angle

        speed = math.hypot(self.ball.speedX, self.ball.speedY)
        speed = min(BALL_MAX_SPEED, speed * BALL_SPEED_INCREMENT)

        direction = 1 if is_left else -1
        self.ball.speedX = direction * speed * math.cos(bounce_angle)
        self.ball.speedY = speed * math.sin(bounce_angle)

    def _paddle_collision(self, prev_x):
        ball_rect = self.ball.get_rect()

        left_rect = self.paddle1.get_rect()
        if self.ball.speedX < 0:
            crossed = (prev_x - self.ball.radius) >= left_rect.right and (self.ball.x - self.ball.radius) <= left_rect.right
            overlapping = ball_rect.colliderect(left_rect)
            vertical_overlap = ball_rect.bottom >= left_rect.top and ball_rect.top <= left_rect.bottom
            if overlapping or (crossed and vertical_overlap):
                self.ball.x = left_rect.right + self.ball.radius
                self._dynamic_paddle_bounce(self.paddle1, is_left=True)
                self._play_sound("hit")

        right_rect = self.paddle2.get_rect()
        if self.ball.speedX > 0:
            crossed = (prev_x + self.ball.radius) <= right_rect.left and (self.ball.x + self.ball.radius) >= right_rect.left
            overlapping = ball_rect.colliderect(right_rect)
            vertical_overlap = ball_rect.bottom >= right_rect.top and ball_rect.top <= right_rect.bottom
            if overlapping or (crossed and vertical_overlap):
                self.ball.x = right_rect.left - self.ball.radius
                self._dynamic_paddle_bounce(self.paddle2, is_left=False)
                self._play_sound("hit")

    def update(self):
        dir1, dir2 = self.input_handler.get_paddle_directions(
            self.cpu_enabled,
            self.ball,
            self.paddle2,
            self.cpu_difficulty,
        )

        self.paddle1.dir_y = dir1
        self.paddle2.dir_y = dir2

        self.paddle1.move(HEIGHT)
        self.paddle2.move(HEIGHT)

        prev_x = self.ball.x
        self.ball.move()

        self.ball_trail.append((self.ball.x, self.ball.y))
        if len(self.ball_trail) > 8:
            self.ball_trail.pop(0)

        if self.ball.y - self.ball.radius <= 0:
            self.ball.y = self.ball.radius
            self.ball.bounce(invert_y=True)
            self._play_sound("hit")
        elif self.ball.y + self.ball.radius >= HEIGHT:
            self.ball.y = HEIGHT - self.ball.radius
            self.ball.bounce(invert_y=True)
            self._play_sound("hit")

        self._paddle_collision(prev_x)

        if self.ball.x + self.ball.radius < 0:
            self.score.update(2)
            self._play_sound("score")
            if self.score.score2 >= SCORE_TO_WIN:
                self.winner = 2
                self.state = "FIN"
            else:
                self._reset_ball_after_point(serve_to=1)
        elif self.ball.x - self.ball.radius > WIDTH:
            self.score.update(1)
            self._play_sound("score")
            if self.score.score1 >= SCORE_TO_WIN:
                self.winner = 1
                self.state = "FIN"
            else:
                self._reset_ball_after_point(serve_to=2)

    def draw(self):
        self._draw_background()
        self.score.draw(self.screen, self.font_score, WIDTH)

        self._draw_trail()
        self.paddle1.draw(self.screen, COLOR_PADDLE_1)
        self.paddle2.draw(self.screen, COLOR_PADDLE_2)
        self.ball.draw(self.screen, COLOR_BALL)

        mode_text = "CPU" if self.cpu_enabled else "2 JUGADORES"
        info_text = self.font_ui.render(
            f"Modo: {mode_text}  |  Pausa: P  |  Dificultad CPU: {self.cpu_difficulty:.2f}",
            True,
            COLOR_TEXT_MUTED,
        )
        self.screen.blit(info_text, (WIDTH // 2 - info_text.get_width() // 2, HEIGHT - 34))

        if self.state == "INICIO":
            self._draw_start_menu()
        elif self.state == "PAUSA":
            self._draw_overlay(
                [
                    ("PAUSA", COLOR_TEXT, self.font_title),
                    ("Pulsa P para continuar", COLOR_TEXT, self.font_ui),
                    ("ESC para volver al inicio", COLOR_TEXT_MUTED, self.font_ui),
                ]
            )
        elif self.state == "FIN":
            winner_label = "Jugador 1" if self.winner == 1 else ("CPU" if self.cpu_enabled else "Jugador 2")
            self._draw_overlay(
                [
                    (f"Gana {winner_label}", COLOR_TEXT, self.font_title),
                    ("Pulsa R para reiniciar", COLOR_TEXT, self.font_ui),
                    ("ESC para volver al inicio", COLOR_TEXT_MUTED, self.font_ui),
                ]
            )

            pygame.draw.rect(self.screen, COLOR_ACCENT, self.restart_button, border_radius=12)
            pygame.draw.rect(self.screen, (255, 255, 255), self.restart_button, width=2, border_radius=12)
            btn_text = self.font_ui.render("Reiniciar partida", True, (7, 12, 24))
            self.screen.blit(
                btn_text,
                (
                    self.restart_button.centerx - btn_text.get_width() // 2,
                    self.restart_button.centery - btn_text.get_height() // 2,
                ),
            )

    def _handle_actions(self, actions):
        if actions["quit"]:
            self.running = False
            return

        if actions["toggle_fullscreen"] and self.toggle_fullscreen_callback is not None:
            self.screen = self.toggle_fullscreen_callback()

        if actions["cpu_difficulty_delta"] != 0:
            self.cpu_difficulty += actions["cpu_difficulty_delta"] * CPU_DIFFICULTY_STEP
            self.cpu_difficulty = max(CPU_DIFFICULTY_MIN, min(CPU_DIFFICULTY_MAX, self.cpu_difficulty))

        if self.state == "INICIO":
            if actions["start_1v1"]:
                self._start_new_match(cpu_enabled=False)
            elif actions["start_cpu"]:
                self._start_new_match(cpu_enabled=True)
            return

        if actions["toggle_pause"] and self.state in {"JUGANDO", "PAUSA"}:
            self.state = "PAUSA" if self.state == "JUGANDO" else "JUGANDO"

        if actions["restart"] and self.state == "FIN":
            self._start_new_match(cpu_enabled=self.cpu_enabled)

        if actions["back_to_menu"] and self.state in {"PAUSA", "FIN", "JUGANDO"}:
            self.state = "INICIO"

        if self.state == "FIN" and actions["mouse_click"] is not None:
            if self.restart_button.collidepoint(actions["mouse_click"]):
                self._start_new_match(cpu_enabled=self.cpu_enabled)

    def run(self):
        while self.running:
            actions = self.input_handler.process_events()
            self._handle_actions(actions)

            if self.state == "JUGANDO":
                self.update()

            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
