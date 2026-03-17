"""bird.py – Player-controlled bird."""
import pygame
from src.constants import (
    GRAVITY, FLAP_STRENGTH, MAX_FALL_SPEED,
    BIRD_W, BIRD_H,
)

# animation frame indices
_MID, _UP, _DOWN = "mid", "up", "down"
_CYCLE = [_MID, _UP, _MID, _DOWN]   # 4-frame wing cycle

_ANIM_FRAME_MS = 120     # ms per animation frame
_ROT_SPEED     = 5       # degrees per frame toward target
_ROT_UP        = -28     # max upward tilt (degrees)
_ROT_DOWN      = 85      # max downward tilt (degrees)


class Bird:
    def __init__(self, x: float, y: float,
                 char_idx: int, assets):
        self.x      = float(x)
        self.y      = float(y)
        self.vel_y  = 0.0
        self.angle  = 0.0          # visual rotation (+ = nose-down)
        self.alive  = True

        # Animation
        self._anim_step  = 0       # index into _CYCLE
        self._anim_timer = 0       # accumulated ms
        self._frames = {
            _MID:  assets.images[f"bird_{char_idx}_mid"],
            _UP:   assets.images[f"bird_{char_idx}_up"],
            _DOWN: assets.images[f"bird_{char_idx}_down"],
        }
        self._assets = assets

        # Collision rect (built once, updated each frame)
        self.rect = pygame.Rect(0, 0, BIRD_W, BIRD_H)
        self._update_rect()

    # ─── Public API ───────────────────────────────────────────────────────────
    def flap(self):
        self.vel_y = FLAP_STRENGTH
        self._assets.play_sound("flap")

    def update(self, dt: int):
        """Physics & animation. dt in ms."""
        # Physics (frame-based; called once per frame at ~60 fps)
        self.vel_y = min(self.vel_y + GRAVITY, MAX_FALL_SPEED)
        self.y    += self.vel_y

        # Rotation
        target = _ROT_UP if self.vel_y < 0 else _ROT_DOWN
        if self.angle < target:
            self.angle = min(self.angle + _ROT_SPEED, target)
        else:
            self.angle = max(self.angle - _ROT_SPEED, target)

        # Wing animation (only when alive)
        if self.alive:
            self._anim_timer += dt
            if self._anim_timer >= _ANIM_FRAME_MS:
                self._anim_timer  = 0
                self._anim_step   = (self._anim_step + 1) % len(_CYCLE)

        self._update_rect()

    def draw(self, surf: pygame.Surface):
        frame   = self._frames[_CYCLE[self._anim_step]]
        rotated = pygame.transform.rotate(frame, -self.angle)
        r       = rotated.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(rotated, r)

    def get_collision_rect(self) -> pygame.Rect:
        """A slightly inset rect for fairer hit-detection."""
        m = 5
        return pygame.Rect(self.rect.x + m, self.rect.y + m,
                           self.rect.width - m * 2, self.rect.height - m * 2)

    # ─── Private ──────────────────────────────────────────────────────────────
    def _update_rect(self):
        self.rect.center = (int(self.x), int(self.y))
