"""loading_screen.py – Animated loading screen with progress bar."""
import math
import pygame
from src.constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GOLD_COLOR


_BG_TOP    = (15,  15,  40)
_BG_BOTTOM = (30,  30,  80)
_BAR_BG    = (50,  50, 100)
_BAR_FILL  = (255, 200,  30)
_BAR_SHINE = (255, 240, 150)


def _gradient_rect(surf: pygame.Surface,
                   c1: tuple, c2: tuple, rect: pygame.Rect):
    """Vertical gradient fill in a rect."""
    for y in range(rect.height):
        t = y / max(1, rect.height - 1)
        col = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
        pygame.draw.line(surf, col,
                         (rect.x, rect.y + y),
                         (rect.right - 1, rect.y + y))


class LoadingScreen:
    def __init__(self, screen: pygame.Surface, assets):
        self._screen   = screen
        self._assets   = assets
        self._gen      = None          # will be set on first update
        self._progress = 0.0
        self._label    = "Initialising …"
        self._done     = False
        self._done_ms  = 0
        self._logo_alpha = 0           # fade-in
        self._dots     = 0
        self._dot_ms   = 0
        self._bird_x   = -60.0        # demo bird flying across
        self._bird_y   = SCREEN_HEIGHT * 0.38
        self._bird_frame = 0
        self._bird_ms  = 0

        # Pre-generate a background surface
        self._bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            t   = y / SCREEN_HEIGHT
            col = tuple(int(_BG_TOP[i] + (_BG_BOTTOM[i] - _BG_TOP[i]) * t) for i in range(3))
            pygame.draw.line(self._bg, col, (0, y), (SCREEN_WIDTH, y))

        # Dummy yellow bird surface for the loading screen
        self._bird_surf = self._make_loading_bird()

    # ─── update ───────────────────────────────────────────────────────────────
    def update(self, events: list, dt: int) -> str | None:
        # Kick off load generator on first call
        if self._gen is None:
            self._gen = self._assets.load_generator()

        if not self._done:
            # Advance one step per frame
            try:
                self._progress, self._label = next(self._gen)
            except StopIteration:
                self._done = True
                # Switch loading-bird to the real character image
                real_bird = self._assets.images.get("bird_0_mid")
                if real_bird is not None:
                    self._bird_surf = real_bird
        else:
            self._done_ms += dt
            if self._done_ms >= 600:
                return "menu"

        # Logo fade-in
        if self._logo_alpha < 255:
            self._logo_alpha = min(255, self._logo_alpha + 6)

        # Animated dots ("Loading …")
        self._dot_ms += dt
        if self._dot_ms >= 400:
            self._dot_ms = 0
            self._dots   = (self._dots + 1) % 4

        # Flying demo bird
        self._bird_x += 2.8
        self._bird_ms += dt
        if self._bird_ms >= 120:
            self._bird_ms   = 0
            self._bird_frame = (self._bird_frame + 1) % 3
        if self._bird_x > SCREEN_WIDTH + 80:
            self._bird_x = -80.0

        return None

    # ─── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        screen = self._screen
        screen.blit(self._bg, (0, 0))

        # Stars / sparkles
        import random as _r
        rng = _r.Random(42)
        for _ in range(60):
            sx = rng.randint(0, SCREEN_WIDTH)
            sy = rng.randint(0, int(SCREEN_HEIGHT * 0.6))
            a  = int(150 + 105 * math.sin(pygame.time.get_ticks() / 400 + rng.random() * 10))
            pygame.draw.circle(screen, (255, 255, 255, a), (sx, sy), 1)

        # Logo
        if "logo" in self._assets.images:
            logo = self._assets.images["logo"].copy()
            logo.set_alpha(self._logo_alpha)
            lx   = SCREEN_WIDTH  // 2 - logo.get_width()  // 2
            ly   = SCREEN_HEIGHT // 2 - 180
            screen.blit(logo, (lx, ly))

        # Demo bird (centred on its actual size)
        frame_surf = self._bird_surf
        bob = int(6 * math.sin(pygame.time.get_ticks() / 200))
        screen.blit(frame_surf, (int(self._bird_x) - frame_surf.get_width() // 2,
                                 int(self._bird_y) - frame_surf.get_height() // 2 + bob))

        # Progress bar
        bar_w, bar_h = 320, 22
        bx = SCREEN_WIDTH  // 2 - bar_w // 2
        by = SCREEN_HEIGHT // 2 + 60

        # Background track
        pygame.draw.rect(screen, _BAR_BG, (bx - 2, by - 2, bar_w + 4, bar_h + 4),
                         border_radius=12)
        pygame.draw.rect(screen, (30, 30, 70), (bx, by, bar_w, bar_h),
                         border_radius=10)

        # Fill
        fill_w = max(0, int(bar_w * self._progress))
        if fill_w > 0:
            _gradient_rect(screen, _BAR_FILL, (220, 140, 0),
                           pygame.Rect(bx, by, fill_w, bar_h))
            # Shine stripe
            pygame.draw.rect(screen, _BAR_SHINE,
                             (bx + 2, by + 2, fill_w - 4, bar_h // 3),
                             border_radius=6)
        # Outline
        pygame.draw.rect(screen, GOLD_COLOR, (bx - 2, by - 2, bar_w + 4, bar_h + 4),
                         2, border_radius=12)

        # Percentage text
        font   = self._assets.fonts.get("small") or pygame.font.Font(None, 22)
        pct    = int(self._progress * 100)
        pts    = "." * self._dots
        label  = f"{self._label}{pts}"
        txt    = font.render(label, True, (200, 200, 220))
        screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, by + bar_h + 12))

        pct_txt = font.render(f"{pct}%", True, WHITE)
        screen.blit(pct_txt, (SCREEN_WIDTH // 2 - pct_txt.get_width() // 2, by - 30))

    # ─── helpers ──────────────────────────────────────────────────────────────
    @staticmethod
    def _make_loading_bird() -> pygame.Surface:
        w, h = 60, 48
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        # Simple yellow blob
        pygame.draw.ellipse(surf, (255, 220, 0),  (6, 5, w - 14, h - 10))
        pygame.draw.ellipse(surf, (255, 180, 0),  (8, 9, 18, 14))    # wing
        pygame.draw.circle(surf, (255, 255, 255), (42, 17), 7)
        pygame.draw.circle(surf, (20,  20,  20),  (43, 18), 4)
        pygame.draw.circle(surf, (255, 255, 255), (42, 15), 2)
        beak = [(44, 20), (w - 1, 22), (44, 27)]
        pygame.draw.polygon(surf, (255, 135, 0), beak)
        return surf
