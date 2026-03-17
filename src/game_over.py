"""game_over.py – Game-over screen with score, high-score, medal & buttons."""
import math
import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GOLD_COLOR,
    MEDAL_BRONZE, MEDAL_SILVER, MEDAL_GOLD, MEDAL_PLATINUM,
    BRONZE, SILVER,
)
from src.ui_button import Button

_PLATINUM = (210, 230, 255)   # platinum colour


class GameOver:
    def __init__(self, screen: pygame.Surface, assets, game_data: dict):
        self._screen  = screen
        self._assets  = assets
        self._data    = game_data

        score = game_data.get("score", 0)

        # Save / update high score
        sm = game_data.get("score_manager")
        if sm:
            prev_best        = sm.high_score
            self._is_new_best = sm.save(score)
            game_data["high_score"] = sm.high_score
        else:
            self._is_new_best = score > 0 and score >= game_data.get("high_score", 0)

        self._score     = score
        self._best      = game_data.get("high_score", 0)
        self._medal     = self._get_medal(score)
        self._time      = 0
        self._show_ms   = 0        # delay before showing score (dramatic reveal)
        self._score_shown = False

        # Slide-in panel
        self._panel_y   = -300.0
        self._panel_target = SCREEN_HEIGHT // 2 - 160

        cx = SCREEN_WIDTH // 2
        self._btn_again = Button(cx, SCREEN_HEIGHT // 2 + 190, 210, 54,
                                 "PLAY AGAIN", assets.fonts["large"],
                                 (50, 180, 80), (70, 220, 100))
        self._btn_menu  = Button(cx, SCREEN_HEIGHT // 2 + 255, 180, 46,
                                 "MENU", assets.fonts["medium"],
                                 (60, 100, 200), (80, 130, 240))

        assets.play_sound("die")

    # ─── update ───────────────────────────────────────────────────────────────
    def update(self, events: list, dt: int) -> str | None:
        self._time    += dt
        self._show_ms += dt

        # Panel slide-in
        self._panel_y += (self._panel_target - self._panel_y) * 0.12
        if self._show_ms > 700:
            self._score_shown = True

        mouse = pygame.mouse.get_pos()

        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return "menu"
                if ev.key == pygame.K_SPACE:
                    return "playing"
                if ev.key == pygame.K_RETURN:
                    return "playing"

        # Wait a minimum time before accepting clicks (prevent misclicks)
        if self._show_ms < 800:
            return None

        if self._btn_again.update(events, mouse): return "playing"
        if self._btn_menu .update(events, mouse): return "menu"
        return None

    # ─── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        s  = self._screen
        cx = SCREEN_WIDTH // 2

        # Background (reuse the background image)
        cidx = self._data.get("selected_character", 0)
        s.blit(self._assets.get_character_background(cidx), (0, 0))

        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 140), overlay.get_rect())
        s.blit(overlay, (0, 0))

        py = int(self._panel_y)

        # ── "GAME OVER" banner ────────────────────────────────────────────────
        font_t = self._assets.fonts["title"]
        gover  = font_t.render("GAME OVER", True, (240, 60, 60))
        shadow = font_t.render("GAME OVER", True, (0, 0, 0))
        shadow.set_alpha(160)
        gx = cx - gover.get_width() // 2
        s.blit(shadow, (gx + 4,  py + 4))
        s.blit(gover,  (gx,      py))

        # ── Score panel ───────────────────────────────────────────────────────
        pw, ph = 320, 200
        panel  = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(panel, (25, 25, 60, 220), panel.get_rect(), border_radius=20)
        pygame.draw.rect(panel, (255, 255, 255, 50), panel.get_rect(), 2, border_radius=20)
        s.blit(panel, (cx - pw // 2, py + 100))

        if self._score_shown:
            self._draw_score_panel(s, cx, py + 100, pw, ph)

        # ── Medal ─────────────────────────────────────────────────────────────
        if self._medal and self._score_shown:
            self._draw_medal(s, cx, py + 108)

        # ── New best! ─────────────────────────────────────────────────────────
        if self._is_new_best and self._score_shown:
            pulse = 1.0 + 0.06 * math.sin(self._time / 200)
            nb_f  = self._assets.fonts["medium"]
            nb_s  = nb_f.render("✦  NEW BEST!  ✦", True, GOLD_COLOR)
            nb_sc = pygame.transform.scale(
                nb_s, (int(nb_s.get_width() * pulse),
                        int(nb_s.get_height() * pulse)))
            s.blit(nb_sc, (cx - nb_sc.get_width() // 2, py + 310))

        # ── Buttons ───────────────────────────────────────────────────────────
        if self._show_ms > 800:
            self._btn_again.draw(s)
            self._btn_menu .draw(s)

    def _draw_score_panel(self, surf: pygame.Surface,
                          cx: int, panel_y: int, pw: int, ph: int):
        font_l = self._assets.fonts["large"]
        font_s = self._assets.fonts["small"]

        # Score value
        score_val = font_l.render(str(self._score), True, WHITE)
        surf.blit(score_val, (cx - score_val.get_width() // 2,
                               panel_y + 20))

        # "SCORE" label
        label = font_s.render("SCORE", True, (160, 180, 220))
        surf.blit(label, (cx - label.get_width() // 2, panel_y + 70))

        # Divider
        pygame.draw.line(surf, (80, 90, 140),
                         (cx - pw // 2 + 20, panel_y + 100),
                         (cx + pw // 2 - 20, panel_y + 100), 1)

        # Best score
        best_val  = font_l.render(str(self._best), True, GOLD_COLOR)
        best_lbl  = font_s.render("BEST", True, (160, 180, 220))
        surf.blit(best_val, (cx - best_val.get_width() // 2,
                              panel_y + 112))
        surf.blit(best_lbl, (cx - best_lbl.get_width() // 2,
                              panel_y + 162))

    def _draw_medal(self, surf: pygame.Surface, cx: int, top_y: int):
        """Draw a coloured medal circle in top-right corner of panel."""
        name, color, ring = self._medal
        mx, my = cx + 120, top_y + 50
        r      = 28
        glow   = 1.0 + 0.08 * math.sin(self._time / 250)

        # Glow
        for gr in range(int(r * 1.6), r - 1, -2):
            alpha = int(60 * (1 - (gr - r) / (r * 0.6)))
            glow_s = pygame.Surface((gr * 2, gr * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_s, (*color, alpha), (gr, gr), gr)
            surf.blit(glow_s, (mx - gr, my - gr))

        pygame.draw.circle(surf, color,           (mx, my), r)
        pygame.draw.circle(surf, (255, 255, 255), (mx, my), r, 3)
        pygame.draw.circle(surf, ring,            (mx, my), r - 5, 2)

        # Label
        mf = self._assets.fonts["tiny"]
        mt = mf.render(name, True, (30, 30, 10))
        surf.blit(mt, (mx - mt.get_width() // 2, my - mt.get_height() // 2))

    @staticmethod
    def _get_medal(score: int) -> tuple | None:
        if   score >= MEDAL_PLATINUM: return ("PLAT",  _PLATINUM,            (180, 210, 255))
        elif score >= MEDAL_GOLD:     return ("GOLD",  GOLD_COLOR,           (200, 140,  10))
        elif score >= MEDAL_SILVER:   return ("SILV",  SILVER,               (150, 155, 165))
        elif score >= MEDAL_BRONZE:   return ("BRNZ",  BRONZE,               (155,  90,  30))
        return None
