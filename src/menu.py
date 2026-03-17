"""menu.py – Main menu screen."""
import math
import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GOLD_COLOR,
)
from src.ui_button import Button


class Menu:
    def __init__(self, screen: pygame.Surface, assets, game_data: dict):
        self._screen     = screen
        self._assets     = assets
        self._game_data  = game_data

        fmed  = assets.fonts["medium"]
        flrg  = assets.fonts["large"]

        cx = SCREEN_WIDTH // 2
        self._btn_play   = Button(cx, 400, 220, 58, "PLAY",       flrg,
                                  (50, 180, 80),  (70, 220, 100))
        self._btn_chars  = Button(cx, 478, 220, 50, "CHARACTERS", fmed,
                                  (60, 100, 200), (80, 130, 240))
        self._btn_quit   = Button(cx, 545, 220, 50, "QUIT",       fmed,
                                  (190, 50, 50),  (230, 80, 80))

        self._time    = 0
        self._bg_bird_x = float(SCREEN_WIDTH + 80)
        self._bg_bird_y = float(SCREEN_HEIGHT * 0.55)

    # ─── update ───────────────────────────────────────────────────────────────
    def update(self, events: list, dt: int) -> str | None:
        self._time += dt
        mouse = pygame.mouse.get_pos()

        # Background decorative bird
        self._bg_bird_x -= 1.5
        if self._bg_bird_x < -80:
            self._bg_bird_x = float(SCREEN_WIDTH + 80)

        for ev in events:
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                return "quit"

        if self._btn_play .update(events, mouse): return "playing"
        if self._btn_chars.update(events, mouse): return "character_select"
        if self._btn_quit .update(events, mouse): return "quit"
        return None

    # ─── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        s = self._screen
        cidx = self._game_data.get("selected_character", 0)

        # Background
        s.blit(self._assets.get_character_background(cidx), (0, 0))

        # Semi-transparent panel
        panel_h = 340
        panel   = pygame.Surface((300, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 20, 50, 180), panel.get_rect(), border_radius=22)
        pygame.draw.rect(panel, (255, 255, 255, 40), panel.get_rect(), 2, border_radius=22)
        s.blit(panel, (SCREEN_WIDTH // 2 - 150, 310))

        # Logo
        logo = self._assets.images["logo"]
        lx   = SCREEN_WIDTH  // 2 - logo.get_width()  // 2
        ly   = int(130 + 6 * math.sin(self._time / 600))
        s.blit(logo, (lx, ly))

        # Subtitle
        font_s = self._assets.fonts["small"]
        sub    = font_s.render("Tap  SPACE  or  click  to  flap!", True, (200, 230, 255))
        s.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, ly + logo.get_height() + 6))

        # High score badge
        hs = self._game_data.get("high_score", 0)
        if hs > 0:
            badge_font = self._assets.fonts["small"]
            hs_txt = badge_font.render(f"BEST  {hs}", True, GOLD_COLOR)
            hsx = SCREEN_WIDTH // 2 - hs_txt.get_width() // 2
            s.blit(hs_txt, (hsx, ly + logo.get_height() + 28))

        # Buttons
        self._btn_play .draw(s)
        self._btn_chars.draw(s)
        self._btn_quit .draw(s)

        # Currently selected character preview (small, proportional)
        bsurf = self._assets.images.get(f"bird_{cidx}_mid")
        if bsurf:
            bw, bh  = bsurf.get_size()
            prev_h  = 48
            prev_w  = max(1, int(bw * prev_h / bh))
            scaled  = pygame.transform.smoothscale(bsurf, (prev_w, prev_h))
            s.blit(scaled, (SCREEN_WIDTH // 2 + 120 - prev_w // 2,
                            400 - prev_h // 2 + int(4 * math.sin(self._time / 300))))

