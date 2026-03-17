"""ui_button.py – Reusable animated button widget."""
import pygame


class Button:
    def __init__(self, cx: int, cy: int, w: int, h: int,
                 text: str, font: pygame.font.Font,
                 color: tuple  = (60, 120, 220),
                 hover_color: tuple = (90, 160, 255),
                 text_color: tuple  = (255, 255, 255)):
        self._base_rect  = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
        self._text       = text
        self._font       = font
        self._color      = color
        self._hover_color= hover_color
        self._text_color = text_color
        self._scale      = 1.0
        self._hovered    = False

    # ─── returns True if clicked this frame ───────────────────────────────────
    def update(self, events: list, mouse_pos: tuple) -> bool:
        self._hovered = self._base_rect.collidepoint(mouse_pos)
        target = 1.06 if self._hovered else 1.0
        self._scale += (target - self._scale) * 0.18

        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self._base_rect.collidepoint(ev.pos):
                    return True
        return False

    def draw(self, surf: pygame.Surface):
        r   = self._base_rect
        sw  = int(r.width  * self._scale)
        sh  = int(r.height * self._scale)
        sr  = pygame.Rect(r.centerx - sw // 2, r.centery - sh // 2, sw, sh)

        # Drop shadow
        shadow_r = sr.move(4, 6)
        shadow_s = pygame.Surface((shadow_r.width, shadow_r.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_s, (0, 0, 0, 90), shadow_s.get_rect(), border_radius=14)
        surf.blit(shadow_s, shadow_r.topleft)

        # Body
        col = self._hover_color if self._hovered else self._color
        pygame.draw.rect(surf, col, sr, border_radius=14)

        # Top highlight
        hi_r = pygame.Rect(sr.x + 4, sr.y + 3, sr.width - 8, sr.height // 2 - 2)
        hi_s = pygame.Surface((hi_r.width, hi_r.height), pygame.SRCALPHA)
        pygame.draw.rect(hi_s, (255, 255, 255, 45), hi_s.get_rect(), border_radius=10)
        surf.blit(hi_s, hi_r.topleft)

        # Outline
        pygame.draw.rect(surf, (255, 255, 255, 60), sr, 2, border_radius=14)

        # Text shadow
        ts    = self._font.render(self._text, True, (0, 0, 0))
        max_w = sr.width - 16
        if ts.get_width() > max_w:
            ts = pygame.transform.smoothscale(
                ts, (max_w, int(ts.get_height() * max_w / ts.get_width())))
        tr = ts.get_rect(center=(sr.centerx + 2, sr.centery + 2))
        ts.set_alpha(120)
        surf.blit(ts, tr)

        # Text
        t = self._font.render(self._text, True, self._text_color)
        if t.get_width() > max_w:
            t = pygame.transform.smoothscale(
                t, (max_w, int(t.get_height() * max_w / t.get_width())))
        surf.blit(t, t.get_rect(center=sr.center))
