"""particle.py – Lightweight particle for visual effects."""
import random
import pygame


class Particle:
    """A small coloured circle that fades and falls."""

    __slots__ = ("x", "y", "vx", "vy", "color", "size",
                 "_init_size", "lifetime", "_max_life", "alive")

    def __init__(self, x: float, y: float,
                 color: tuple,
                 vx: float = 0.0, vy: float = 0.0,
                 size: float = 6.0,
                 lifetime: int = 600):            # ms
        self.x, self.y      = float(x), float(y)
        self.vx, self.vy    = vx, vy
        self.color          = color
        self.size           = float(size)
        self._init_size     = float(size)
        self.lifetime       = lifetime
        self._max_life      = lifetime
        self.alive          = True

    def update(self, dt: int):
        self.vy      += 0.25              # gravity
        self.x       += self.vx
        self.y       += self.vy
        self.lifetime -= dt
        ratio         = max(0.0, self.lifetime / self._max_life)
        self.size     = self._init_size * ratio
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surf: pygame.Surface):
        if not self.alive or self.size < 1:
            return
        r = int(self.size)
        alpha = int(255 * max(0.0, self.lifetime / self._max_life))
        tmp = pygame.Surface((r * 2 + 1, r * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(tmp, (*self.color[:3], alpha), (r, r), r)
        surf.blit(tmp, (int(self.x) - r, int(self.y) - r))


# ─── Factory helpers ──────────────────────────────────────────────────────────

def burst(x: float, y: float, color: tuple, count: int = 12) -> list[Particle]:
    """Radial particle burst (e.g. death explosion)."""
    particles = []
    for _ in range(count):
        angle  = random.uniform(0, 6.2832)
        speed  = random.uniform(2.5, 7.0)
        vx     = speed * __import__("math").cos(angle)
        vy     = speed * __import__("math").sin(angle) - 2
        size   = random.uniform(4, 9)
        life   = random.randint(400, 800)
        # Colour variation
        c = tuple(min(255, max(0, v + random.randint(-30, 30)))
                  for v in color[:3])
        particles.append(Particle(x, y, c, vx, vy, size, life))
    return particles


def score_sparkles(x: float, y: float) -> list[Particle]:
    """Small gold sparkles when a point is scored."""
    particles = []
    for _ in range(8):
        vx   = random.uniform(-2, 2)
        vy   = random.uniform(-4, -1)
        size = random.uniform(3, 6)
        life = random.randint(250, 450)
        particles.append(Particle(x, y, (255, 220, 50), vx, vy, size, life))
    return particles
