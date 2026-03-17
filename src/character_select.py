"""character_select.py – Arrow-carousel character chooser."""
import math
import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GOLD_COLOR,
    CHARACTERS,
)
from src.ui_button import Button

_CARD_W   = 280
_CARD_H   = 360
_PREV_MAX = 220   # max px for the bird image inside the card
_CARD_TOP = 100   # y position of card top edge


class CharacterSelect:
    def __init__(self, screen: pygame.Surface, assets, game_data: dict):
        self._screen    = screen
        self._assets    = assets
        self._game_data = game_data
        self._selected  = game_data.get("selected_character", 0)
        self._time      = 0

        cx     = SCREEN_WIDTH // 2
        fsml   = assets.fonts["small"]
        flrg   = assets.fonts["large"]
        fmed   = assets.fonts["medium"]

        # Arrow buttons on the left and right of the card
        arrow_y = _CARD_TOP + _CARD_H // 2
        self._btn_left  = Button(44,  arrow_y, 68, 80, "<", fmed,
                                 (60, 60, 130), (100, 100, 210))
        self._btn_right = Button(436, arrow_y, 68, 80, ">", fmed,
                                 (60, 60, 130), (100, 100, 210))

        # Confirm / back buttons
        self._btn_select = Button(cx, SCREEN_HEIGHT - 75, 220, 54,
                                  "SELECT", flrg,
                                  (50, 180, 80), (70, 220, 100))
        self._btn_back   = Button(cx, SCREEN_HEIGHT - 20, 160, 38,
                                  "< BACK", fsml,
                                  (80, 80, 120), (110, 110, 160))

    # ─── update ───────────────────────────────────────────────────────────────
    def update(self, events: list, dt: int) -> str | None:
        self._time += dt
        mouse = pygame.mouse.get_pos()
        n = len(CHARACTERS)

        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return "menu"
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._commit_and_go()
                    return "menu"
                if ev.key == pygame.K_LEFT:
                    self._selected = (self._selected - 1) % n
                if ev.key == pygame.K_RIGHT:
                    self._selected = (self._selected + 1) % n

        if self._btn_left.update(events, mouse):
            self._selected = (self._selected - 1) % n
        if self._btn_right.update(events, mouse):
            self._selected = (self._selected + 1) % n
        if self._btn_select.update(events, mouse):
            self._commit_and_go()
            return "menu"
        if self._btn_back.update(events, mouse):
            return "menu"
        return None

    def _commit_and_go(self):
        self._game_data["selected_character"] = self._selected

    # ─── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        s  = self._screen
        bg = self._assets.get_character_background(self._selected)
        s.blit(bg, (0, 0))

        # Title
        font_l = self._assets.fonts["large"]
        title  = font_l.render("SELECT YOUR BIRD", True, WHITE)
        shad   = font_l.render("SELECT YOUR BIRD", True, (0, 0, 0))
        shad.set_alpha(140)
        tx = SCREEN_WIDTH // 2 - title.get_width() // 2
        s.blit(shad, (tx + 3, 53))
        s.blit(title, (tx,     50))

        self._draw_card(s)
        self._draw_dots(s)

        self._btn_left  .draw(s)
        self._btn_right .draw(s)
        self._btn_select.draw(s)
        self._btn_back  .draw(s)

    # ─── helpers ──────────────────────────────────────────────────────────────
    def _draw_dots(self, surf: pygame.Surface):
        """Row of indicator dots showing current position."""
        n     = len(CHARACTERS)
        r     = 5
        gap   = 14
        total = n * r * 2 + (n - 1) * gap
        ox    = SCREEN_WIDTH // 2 - total // 2 + r
        y     = _CARD_TOP + _CARD_H + 16
        for i in range(n):
            cx = ox + i * (r * 2 + gap)
            col = GOLD_COLOR if i == self._selected else (80, 80, 140)
            pygame.draw.circle(surf, col, (cx, y), r)

    def _draw_card(self, surf: pygame.Surface):
        idx  = self._selected
        char = CHARACTERS[idx]
        t    = self._time
        cx   = SCREEN_WIDTH // 2

        # Pulsing gold glow
        pulse = 0.5 + 0.5 * math.sin(t / 400)
        gw, gh = _CARD_W + 28, _CARD_H + 28
        glow   = pygame.Surface((gw, gh), pygame.SRCALPHA)
        pygame.draw.rect(glow, (255, 200, 30, int(50 + 50 * pulse)),
                         glow.get_rect(), border_radius=26)
        surf.blit(glow, (cx - gw // 2, _CARD_TOP - 14))

        # Card body
        card_s = pygame.Surface((_CARD_W, _CARD_H), pygame.SRCALPHA)
        pygame.draw.rect(card_s, (70, 50, 10, 235), card_s.get_rect(), border_radius=20)
        pygame.draw.rect(card_s, GOLD_COLOR, card_s.get_rect(), 3, border_radius=20)
        surf.blit(card_s, (cx - _CARD_W // 2, _CARD_TOP))

        # Bird image – proportional fit within _PREV_MAX × _PREV_MAX
        bob   = int(9 * math.sin(t / 280))
        bsurf = self._assets.images.get(f"bird_{idx}_mid")
        if bsurf:
            bw, bh = bsurf.get_size()
            fit    = min(_PREV_MAX / bw, _PREV_MAX / bh)
            nw     = max(1, int(bw * fit))
            nh     = max(1, int(bh * fit))
            scaled = pygame.transform.smoothscale(bsurf, (nw, nh))
            surf.blit(scaled, (cx - nw // 2, _CARD_TOP + 18 + bob))

        # Name
        font_m = self._assets.fonts["medium"]
        name_s = font_m.render(char["name"], True, GOLD_COLOR)
        surf.blit(name_s, (cx - name_s.get_width() // 2,
                           _CARD_TOP + _CARD_H - 80))

        # Description
        font_t = self._assets.fonts["tiny"]
        desc_s = font_t.render(char["description"], True, (200, 220, 255))
        surf.blit(desc_s, (cx - desc_s.get_width() // 2,
                           _CARD_TOP + _CARD_H - 52))

        # Counter  e.g. "3 / 9"
        ctr = self._assets.fonts["small"].render(
            f"{idx + 1} / {len(CHARACTERS)}", True, (160, 160, 210))
        surf.blit(ctr, (cx - ctr.get_width() // 2,
                        _CARD_TOP + _CARD_H - 28))
