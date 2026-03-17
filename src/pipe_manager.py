"""pipe_manager.py – Pipes (obstacles) logic and rendering."""
import random
import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_HEIGHT,
    PIPE_WIDTH, PIPE_CAP_HEIGHT, PIPE_SPEED, PIPE_GAP,
    PIPE_INTERVAL, PIPE_MIN_HEIGHT,
    PIPE_GREEN, PIPE_DARK, PIPE_LIGHT,
)

_PIPE_MAX_HEIGHT = SCREEN_HEIGHT - GROUND_HEIGHT - PIPE_GAP - PIPE_MIN_HEIGHT


class PipePair:
    """One top + one bottom pipe obstacle."""

    def __init__(self, x: float, top_height: int):
        self.x          = float(x)
        self.top_height = top_height          # visible height of upper pipe
        self.bottom_y   = top_height + PIPE_GAP
        self.scored     = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surf: pygame.Surface, pipe_img=None):
        xi = int(self.x)

        if pipe_img is not None:
            tw = pipe_img.get_width()
            th = pipe_img.get_height()
            top_flipped = pygame.transform.flip(pipe_img, False, True)
            # Draw top column from the gap edge upward so full tiles are at the
            # gap side; any partial tile is clipped at the screen-top edge.
            y = self.top_height - th
            while y + th > 0:
                if y >= 0:
                    surf.blit(top_flipped, (xi, y))
                else:
                    cut = -y  # pixels that extend above the screen
                    surf.blit(top_flipped, (xi, 0),
                              pygame.Rect(0, cut, tw, th - cut))
                y -= th
            bottom_end = SCREEN_HEIGHT - GROUND_HEIGHT
            y = self.bottom_y
            while y < bottom_end:
                remaining = bottom_end - y
                if remaining >= th:
                    surf.blit(pipe_img, (xi, y))
                else:
                    surf.blit(pipe_img, (xi, y),
                              pygame.Rect(0, 0, tw, remaining))
                y += th
            return

        bx = xi + 4
        bw = PIPE_WIDTH - 8
        th = self.top_height
        cap_y = th - PIPE_CAP_HEIGHT
        if cap_y > 0:
            pygame.draw.rect(surf, PIPE_GREEN, (bx, 0, bw, cap_y))
            pygame.draw.rect(surf, PIPE_LIGHT, (bx + 3, 0, 8, cap_y))
        pygame.draw.rect(surf, PIPE_GREEN, (xi, cap_y, PIPE_WIDTH, PIPE_CAP_HEIGHT))
        pygame.draw.rect(surf, PIPE_LIGHT, (xi + 3, cap_y, 10, PIPE_CAP_HEIGHT))
        pygame.draw.rect(surf, PIPE_DARK,  (xi, cap_y, PIPE_WIDTH, PIPE_CAP_HEIGHT), 2)
        by     = self.bottom_y
        rest_h = SCREEN_HEIGHT - by - GROUND_HEIGHT
        pygame.draw.rect(surf, PIPE_GREEN, (xi, by, PIPE_WIDTH, PIPE_CAP_HEIGHT))
        pygame.draw.rect(surf, PIPE_LIGHT, (xi + 3, by, 10, PIPE_CAP_HEIGHT))
        pygame.draw.rect(surf, PIPE_DARK,  (xi, by, PIPE_WIDTH, PIPE_CAP_HEIGHT), 2)
        body_y = by + PIPE_CAP_HEIGHT
        if rest_h > 0:
            pygame.draw.rect(surf, PIPE_GREEN, (bx, body_y, bw, rest_h))
            pygame.draw.rect(surf, PIPE_LIGHT, (bx + 3, body_y, 8, rest_h))

    def check_collision(self, bird_rect: pygame.Rect,
                        hit_x_offset: int, hit_width: int) -> bool:
        xi = int(self.x)
        top_r    = pygame.Rect(xi + hit_x_offset, 0,          hit_width, self.top_height)
        bottom_r = pygame.Rect(xi + hit_x_offset, self.bottom_y, hit_width,
                               SCREEN_HEIGHT - self.bottom_y)
        return bird_rect.colliderect(top_r) or bird_rect.colliderect(bottom_r)

    def off_screen(self, draw_width: int) -> bool:
        return self.x + draw_width < -10

    def right_edge(self, hit_x_offset: int, hit_width: int) -> float:
        return self.x + hit_x_offset + hit_width


class PipeManager:
    def __init__(self, assets=None, character_index: int = 0):
        self._pipes: list[PipePair] = []
        self._timer   = PIPE_INTERVAL * 0.6   # first pipe appears quickly
        self._pipe_img = assets.get_character_pipe(character_index) if assets else None
        self._draw_width = PIPE_WIDTH
        self._hit_x_offset = 0
        self._hit_width = PIPE_WIDTH

        if self._pipe_img is not None:
            self._draw_width = self._pipe_img.get_width()
            opaque = self._pipe_img.get_bounding_rect(min_alpha=12)
            if opaque.width > 0:
                self._hit_x_offset = opaque.x
                self._hit_width = opaque.width

    def reset(self):
        self._pipes.clear()
        self._timer = PIPE_INTERVAL * 0.6

    def update(self, dt: int):
        self._timer += dt
        if self._timer >= PIPE_INTERVAL:
            self._timer -= PIPE_INTERVAL
            self._spawn()

        for p in self._pipes:
            p.update()
        self._pipes = [p for p in self._pipes if not p.off_screen(self._draw_width)]

    def draw(self, surf: pygame.Surface):
        for p in self._pipes:
            p.draw(surf, self._pipe_img)

    def check_collision(self, bird_rect: pygame.Rect) -> bool:
        return any(
            p.check_collision(bird_rect, self._hit_x_offset, self._hit_width)
            for p in self._pipes
        )

    def check_score(self, bird_x: float) -> bool:
        """Returns True (once) when the bird passes a pipe pair."""
        for p in self._pipes:
            if not p.scored and p.right_edge(self._hit_x_offset, self._hit_width) < bird_x:
                p.scored = True
                return True
        return False

    def _spawn(self):
        top_h = random.randint(PIPE_MIN_HEIGHT, _PIPE_MAX_HEIGHT)
        self._pipes.append(PipePair(SCREEN_WIDTH + 10, top_h))
