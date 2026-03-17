"""ground.py – Infinitely scrolling ground strip."""
import pygame
from src.constants import SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_HEIGHT, GROUND_SPEED


class Ground:
    def __init__(self, assets):
        self._img  = assets.images["ground"]   # 2× wide tile
        self._x    = 0.0
        self.y     = SCREEN_HEIGHT - GROUND_HEIGHT
        self._tile = SCREEN_WIDTH              # tile width = half of image

    # ─── top boundary for collision ───────────────────────────────────────────
    @property
    def top(self) -> int:
        return self.y

    def reset(self):
        self._x = 0.0

    def update(self, dt: int):
        self._x -= GROUND_SPEED
        if self._x <= -self._tile:
            self._x += self._tile

    def draw(self, surf: pygame.Surface):
        x = int(self._x)
        surf.blit(self._img, (x,          self.y))
        surf.blit(self._img, (x + self._tile, self.y))
