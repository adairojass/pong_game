"""Keyboard and event handling."""

import pygame


class InputHandler:
    def process_events(self):
        actions = {
            "quit": False,
            "toggle_fullscreen": False,
            "toggle_pause": False,
            "start_1v1": False,
            "start_cpu": False,
            "restart": False,
            "back_to_menu": False,
            "cpu_difficulty_delta": 0,
            "mouse_click": None,
        }

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                actions["quit"] = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    actions["toggle_pause"] = True
                elif event.key == pygame.K_F11:
                    actions["toggle_fullscreen"] = True
                elif event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT):
                    actions["toggle_fullscreen"] = True
                elif event.key == pygame.K_1:
                    actions["start_1v1"] = True
                elif event.key == pygame.K_2:
                    actions["start_cpu"] = True
                elif event.key == pygame.K_r:
                    actions["restart"] = True
                elif event.key == pygame.K_ESCAPE:
                    actions["back_to_menu"] = True
                elif event.key == pygame.K_LEFTBRACKET:
                    actions["cpu_difficulty_delta"] = -1
                elif event.key == pygame.K_RIGHTBRACKET:
                    actions["cpu_difficulty_delta"] = 1
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                actions["mouse_click"] = event.pos

        return actions

    def get_paddle_directions(self, cpu_mode, ball, paddle2, cpu_difficulty):
        keys = pygame.key.get_pressed()

        dir1 = 0
        if keys[pygame.K_w]:
            dir1 -= 1
        if keys[pygame.K_s]:
            dir1 += 1

        if cpu_mode:
            paddle_center = paddle2.y + paddle2.height / 2
            target = ball.y
            deadzone = 18
            if paddle_center < target - deadzone:
                dir2 = 1
            elif paddle_center > target + deadzone:
                dir2 = -1
            else:
                dir2 = 0

            # Difficulty scales the effective movement decision.
            if abs(paddle_center - target) < (80 - int(cpu_difficulty * 200)):
                dir2 = 0
        else:
            dir2 = 0
            if keys[pygame.K_UP]:
                dir2 -= 1
            if keys[pygame.K_DOWN]:
                dir2 += 1

        return dir1, dir2
