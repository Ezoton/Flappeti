"""
asset_manager.py
Generates all dummy assets programmatically.
Replace image/sound files in assets/ to use your own artwork.

Image slots (put files in assets/images/):
  background.jpg  – full-screen sky background
  logo.jpg        – title logo (any size, will be used as-is)
  bird1.jpg … bird4.jpg – character sprites (scaled to BIRD_W x BIRD_H)
  bird1_up.jpg … bird4_up.jpg  – optional wing-up frames
  bird1_down.jpg … bird4_down.jpg – optional wing-down frames

Sound slots (put files in assets/sounds/):
  flap.wav / flap.mp3 / flap.ogg
  score.wav / score.mp3 / score.ogg
  hit.wav  / hit.mp3  / hit.ogg
  die.wav  / die.mp3  / die.ogg
  background.mp3 / background.wav / background.ogg  – looping music
"""

import os
import io
import math
import wave
import struct
import random

import pygame

from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_HEIGHT,
    BIRD_W, BIRD_H, PIPE_WIDTH,
    CHARACTERS,
    CHARACTER_THEMES,
    SKY_TOP, SKY_BOTTOM,
    GROUND_GRASS, GROUND_DIRT,
)

# Absolute paths
_HERE       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR  = os.path.join(_HERE, "assets", "images")
SOUNDS_DIR  = os.path.join(_HERE, "assets", "sounds")
CHARS_DIR   = os.path.join(_HERE, "Characters")
CHAR_DIR    = os.path.join(CHARS_DIR, "char")
BG_DIR      = os.path.join(CHARS_DIR, "bg")
PIPE_DIR    = os.path.join(CHARS_DIR, "pipe")


class AssetManager:
    def __init__(self):
        self.images: dict[str, pygame.Surface] = {}
        self.sounds: dict[str, pygame.mixer.Sound | None] = {}
        self.fonts:  dict[str, pygame.font.Font] = {}

    # ──────────────────────────────────────────────────────────────────────────
    # Public: generator-based loading (yields progress, label each step)
    # ──────────────────────────────────────────────────────────────────────────
    def load_generator(self):
        steps = [
            ("Loading fonts …",        self._load_fonts),
            ("Painting the sky …",     self._load_background),
            ("Laying the ground …",    self._load_ground),
            ("Crafting the logo …",    self._load_logo),
        ]
        for i in range(len(CHARACTERS)):
            name = CHARACTERS[i]["name"]
            steps.append((f"Feathering {name} …", lambda idx=i: self._load_character(idx)))
            steps.append((f"Styling {name} world …", lambda idx=i: self._load_character_theme(idx)))
        steps.append(("Tuning sounds …",   self._load_sounds))
        steps.append(("Ready!",             lambda: None))

        total = len(steps)
        for idx, (label, fn) in enumerate(steps):
            fn()
            yield (idx + 1) / total, label

    # ──────────────────────────────────────────────────────────────────────────
    # Sound helper
    # ──────────────────────────────────────────────────────────────────────────
    def play_sound(self, name: str):
        snd = self.sounds.get(name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass

    def get_character_background(self, char_idx: int) -> pygame.Surface:
        return self.images.get(f"background_{char_idx}", self.images["background"])

    def get_character_pipe(self, char_idx: int) -> pygame.Surface | None:
        return self.images.get(f"pipe_{char_idx}", self.images.get("tej"))

    # ──────────────────────────────────────────────────────────────────────────
    # Private: loaders
    # ──────────────────────────────────────────────────────────────────────────
    def _load_fonts(self):
        def _f(size, bold=False):
            for family in ("Arial", "Verdana", "Helvetica"):
                try:
                    return pygame.font.SysFont(family, size, bold=bold)
                except Exception:
                    pass
            return pygame.font.Font(None, size)

        self.fonts["score"]   = _f(56, bold=True)
        self.fonts["title"]   = _f(72, bold=True)
        self.fonts["large"]   = _f(48, bold=True)
        self.fonts["medium"]  = _f(32, bold=True)
        self.fonts["small"]   = _f(22)
        self.fonts["tiny"]    = _f(17)
        self.fonts["loading"] = _f(26, bold=True)

    # ── Background ────────────────────────────────────────────────────────────
    def _load_background(self):
        # Try the Gemini generated image from Characters folder first
        gemini = os.path.join(CHARS_DIR, "Gemini_Generated_Image_micl4qmicl4qmicl.png")
        if os.path.exists(gemini):
            try:
                img = pygame.image.load(gemini).convert()
                iw, ih = img.get_size()
                # Scale proportionally to screen height; width may exceed SCREEN_WIDTH
                scale = SCREEN_HEIGHT / ih
                new_w = max(SCREEN_WIDTH, int(iw * scale))
                bg = pygame.transform.smoothscale(img, (new_w, SCREEN_HEIGHT))
                self.images["background"] = self._soft_blur(bg)
                return
            except Exception:
                pass
        # Fall back to assets/images/ or generated
        bg = self._load_img_or_gen(
            "background", self._gen_background, (SCREEN_WIDTH, SCREEN_HEIGHT)
        )
        self.images["background"] = self._soft_blur(bg)

    def _gen_background(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        sky_h = SCREEN_HEIGHT - GROUND_HEIGHT
        r1, g1, b1 = SKY_TOP
        r2, g2, b2 = SKY_BOTTOM
        for y in range(sky_h):
            t = y / sky_h
            c = (int(r1 + (r2 - r1) * t),
                 int(g1 + (g2 - g1) * t),
                 int(b1 + (b2 - b1) * t))
            pygame.draw.line(surf, c, (0, y), (SCREEN_WIDTH, y))

        # Static clouds (deterministic random)
        rng = random.Random(7)
        for _ in range(8):
            cx = rng.randint(30, SCREEN_WIDTH - 30)
            cy = rng.randint(30, sky_h // 2)
            self._draw_cloud(surf, cx, cy, rng.uniform(0.7, 1.3))

        # Ground rectangle (filled by Ground sprite at runtime, but good fallback)
        pygame.draw.rect(surf, GROUND_DIRTY := (180, 140, 80),
                         (0, sky_h, SCREEN_WIDTH, GROUND_HEIGHT))
        return surf

    @staticmethod
    def _draw_cloud(surf: pygame.Surface, cx: int, cy: int, scale: float):
        tmp = pygame.Surface((160, 80), pygame.SRCALPHA)
        blobs = [(30, 40, 28), (60, 28, 33), (95, 40, 28), (48, 48, 20), (75, 48, 20)]
        for bx, by, br in blobs:
            pygame.draw.circle(tmp, (255, 255, 255, 210),
                               (bx, by), int(br * scale))
        surf.blit(tmp, (cx - 80, cy - 40))

    # ── Ground ────────────────────────────────────────────────────────────────
    def _load_ground(self):
        self.images["ground"] = self._load_img_or_gen(
            "ground", self._gen_ground, (SCREEN_WIDTH * 2, GROUND_HEIGHT)
        )

    def _gen_ground(self) -> pygame.Surface:
        """Church-style stone floor with Gothic arch tops."""
        w, h       = SCREEN_WIDTH * 2, GROUND_HEIGHT
        ARCH_ZONE  = 30          # top pixels reserved for arch decorations
        PILLAR_W   = 14
        ARCH_SPAN  = 70
        surf       = pygame.Surface((w, h))
        surf.fill((82, 77, 73))  # dark aged stone

        # ── Stone tile floor (below arch zone) ───────────────────────────────
        tile_w, tile_h = 48, 20
        stone      = (148, 142, 135)
        stone_hi   = (162, 156, 148)
        row = 0
        for ty in range(ARCH_ZONE + 2, h, tile_h + 2):
            offset = (tile_w // 2) if row % 2 else 0
            for tx in range(-offset, w + tile_w, tile_w + 2):
                pygame.draw.rect(surf, stone, (tx, ty, tile_w, tile_h))
                pygame.draw.rect(surf, stone_hi, (tx + 2, ty + 2, tile_w - 4, 5))
            row += 1

        # ── Gothic arch zone (top ARCH_ZONE pixels) ─────────────────────────
        pillar_col = (108, 102, 97)
        pillar_hi  = (130, 124, 117)
        arch_dark  = (55,  50,  46)   # arch opening (shadow)

        for ax in range(0, w + ARCH_SPAN, ARCH_SPAN):
            # Stone pillar
            pygame.draw.rect(surf, pillar_col, (ax, 0, PILLAR_W, ARCH_ZONE))
            pygame.draw.rect(surf, pillar_hi,  (ax + 2, 0, 4, ARCH_ZONE))

            # Arch opening between pillars
            span    = ARCH_SPAN - PILLAR_W
            arch_x  = ax + PILLAR_W
            arch_cx = arch_x + span // 2
            peak_h  = ARCH_ZONE // 2

            # Rectangle base of opening
            pygame.draw.rect(surf, arch_dark,
                             (arch_x, peak_h, span, ARCH_ZONE - peak_h))
            # Pointed arch tip (triangle)
            pygame.draw.polygon(surf, arch_dark,
                                [(arch_x, peak_h),
                                 (arch_cx, 0),
                                 (arch_x + span, peak_h)])

        # Small crosses every two arch spans
        for cx_pos in range(ARCH_SPAN + ARCH_SPAN // 2, w, ARCH_SPAN * 2):
            cy_pos = ARCH_ZONE + 10
            pygame.draw.line(surf, (65, 60, 56), (cx_pos - 5, cy_pos),
                             (cx_pos + 5, cy_pos), 2)
            pygame.draw.line(surf, (65, 60, 56), (cx_pos, cy_pos - 7),
                             (cx_pos, cy_pos + 5), 2)

        return surf

    # ── Logo ──────────────────────────────────────────────────────────────────
    def _load_logo(self):
        self.images["logo"] = self._load_img_or_gen("logo", self._gen_logo)

    def _gen_logo(self) -> pygame.Surface:
        font = pygame.font.SysFont("Arial", 78, bold=True) \
               if pygame.font.match_font("Arial") else pygame.font.Font(None, 78)
        label = "FLAPPETI"
        base  = font.render(label, True, (255, 220, 0))
        w, h  = base.get_width() + 16, base.get_height() + 16
        surf  = pygame.Surface((w, h), pygame.SRCALPHA)

        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3),
                       (-2, -2), (2, -2), (-2, 2), (2, 2)):
            out = font.render(label, True, (60, 35, 0))
            surf.blit(out, (8 + dx, 8 + dy))
        surf.blit(font.render(label, True, (120, 75, 0)), (11, 11))
        surf.blit(base, (8, 8))
        return surf

    # ── Characters ────────────────────────────────────────────────────────────
    def _load_character(self, idx: int):
        char = CHARACTERS[idx]
        key  = f"bird_{idx}"
        path = os.path.join(CHAR_DIR, char["file"] + ".png")
        if not os.path.exists(path):
            # Legacy fallback for old layout.
            path = os.path.join(CHARS_DIR, char["file"] + ".png")
        mid  = None
        if os.path.exists(path):
            try:
                img    = pygame.image.load(path).convert_alpha()
                iw, ih = img.get_size()
                # Scale proportionally so the image fits within MAX_BIRD_DIM x MAX_BIRD_DIM
                MAX_BIRD_DIM = 80
                scale  = min(MAX_BIRD_DIM / iw, MAX_BIRD_DIM / ih)
                new_w  = max(1, int(iw * scale))
                new_h  = max(1, int(ih * scale))
                mid    = pygame.transform.smoothscale(img, (new_w, new_h))
            except Exception:
                pass
        if mid is None:
            mid = self._gen_bird(char, "mid")
        # Same image for all frames (real sprites have no animation variants)
        self.images[f"{key}_mid"]  = mid
        self.images[f"{key}_up"]   = mid
        self.images[f"{key}_down"] = mid

    def _load_character_theme(self, idx: int):
        char  = CHARACTERS[idx]
        theme = CHARACTER_THEMES.get(char["file"], {})

        bg_name   = theme.get("bg")
        pipe_name = theme.get("pipe")

        bg = self._load_bg_from_characters(bg_name) if bg_name else None
        self.images[f"background_{idx}"] = bg if bg is not None else self.images["background"]

        pipe = self._load_pipe_from_characters(pipe_name) if pipe_name else None
        self.images[f"pipe_{idx}"] = pipe if pipe is not None else self._gen_pipe_tile(pipe_name or "pipe")

        # Keep default keys for screens that still read generic names.
        if idx == 0:
            self.images["background"] = self.images[f"background_{idx}"]
            self.images["tej"] = self.images[f"pipe_{idx}"]

    def _load_bg_from_characters(self, name: str) -> pygame.Surface | None:
        path = os.path.join(BG_DIR, name + ".png")
        if not os.path.exists(path):
            return None
        try:
            img = pygame.image.load(path).convert()
            iw, ih = img.get_size()
            scale = SCREEN_HEIGHT / max(1, ih)
            new_w = max(SCREEN_WIDTH, int(iw * scale))
            bg = pygame.transform.smoothscale(img, (new_w, SCREEN_HEIGHT))
            return self._soft_blur(bg)
        except Exception:
            return None

    def _soft_blur(self, surf: pygame.Surface) -> pygame.Surface:
        """Apply a subtle blur so foreground sprites read more clearly."""
        w, h = surf.get_size()
        down_w = max(1, int(w * 0.75))
        down_h = max(1, int(h * 0.75))
        small = pygame.transform.smoothscale(surf, (down_w, down_h))
        return pygame.transform.smoothscale(small, (w, h))

    def _load_pipe_from_characters(self, name: str) -> pygame.Surface | None:
        path = os.path.join(PIPE_DIR, name + ".png")
        if not os.path.exists(path):
            return None
        try:
            img = pygame.image.load(path).convert_alpha()
            iw, ih = img.get_size()
            if iw <= 0 or ih <= 0:
                return None
            new_h = max(12, int(ih * (PIPE_WIDTH / iw)))
            return pygame.transform.smoothscale(img, (PIPE_WIDTH, new_h))
        except Exception:
            return None

    def _gen_pipe_tile(self, label: str) -> pygame.Surface:
        surf = pygame.Surface((PIPE_WIDTH, PIPE_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(surf, (235, 242, 255), (3, 3, PIPE_WIDTH - 6, PIPE_WIDTH - 6), border_radius=4)
        pygame.draw.rect(surf, (140, 190, 220), (3, 3, PIPE_WIDTH - 6, PIPE_WIDTH - 6), 3, border_radius=4)
        font = pygame.font.Font(None, 22)
        text = (label[:4].upper() if label else "PIPE")
        t = font.render(text, True, (80, 120, 180))
        surf.blit(t, (PIPE_WIDTH // 2 - t.get_width() // 2,
                      PIPE_WIDTH // 2 - t.get_height() // 2))
        return surf

    def _load_bird_file(self, name: str) -> pygame.Surface | None:
        """Legacy helper – kept for compatibility."""
        for ext in (".jpg", ".jpeg", ".png", ".bmp"):
            path = os.path.join(IMAGES_DIR, name + ext)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    return pygame.transform.smoothscale(img, (BIRD_W, BIRD_H))
                except Exception:
                    pass
        return None

    def _gen_bird(self, char: dict, wing_pos: str) -> pygame.Surface:
        """Draw a stylised bird sprite with animated wing position."""
        w, h  = BIRD_W, BIRD_H
        surf  = pygame.Surface((w, h), pygame.SRCALPHA)
        cx, cy = w // 2 - 2, h // 2

        wing_y = {"up": cy - 10, "mid": cy + 2, "down": cy + 10}[wing_pos]

        # Wing (behind body)
        wx = cx - 22
        _darken = lambda c: tuple(max(0, v - 45) for v in c)
        pygame.draw.ellipse(surf, char["wing"],       (wx, wing_y - 7, 20, 13))
        pygame.draw.ellipse(surf, _darken(char["wing"]), (wx, wing_y - 7, 20, 13), 1)

        # Body
        body_r = pygame.Rect(6, 5, w - 14, h - 10)
        pygame.draw.ellipse(surf, char["body"], body_r)

        # Highlight
        hi = tuple(min(255, v + 65) for v in char["body"])
        pygame.draw.ellipse(surf, hi, (10, 8, 16, 10))

        # Belly
        pygame.draw.ellipse(surf, char["belly"], (cx - 1, cy - 5, 13, 11))

        # Outline
        pygame.draw.ellipse(surf, _darken(char["body"]), body_r, 2)

        # Eye
        ex, ey = cx + 12, cy - 5
        pygame.draw.circle(surf, char["eye_outer"], (ex, ey), 7)
        pygame.draw.circle(surf, char["eye_pupil"], (ex + 1, ey + 1), 4)
        pygame.draw.circle(surf, (255, 255, 255),   (ex - 1, ey - 2), 2)

        # Beak
        beak_pts = [(cx + 15, cy), (w - 1, cy + 3), (cx + 15, cy + 7)]
        pygame.draw.polygon(surf, char["beak"], beak_pts)
        pygame.draw.polygon(surf, _darken(char["beak"]), beak_pts, 1)

        # Cheek blush
        blush = pygame.Surface((9, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(blush, (255, 140, 140, 140), (0, 0, 9, 6))
        surf.blit(blush, (cx + 7, cy + 4))

        return surf

    # ── Sounds ────────────────────────────────────────────────────────────────
    def _load_sounds(self):
        # (frequency Hz, duration s, volume 0-1)
        defs = {
            "flap":  (520, 0.07, 0.50),
            "score": (900, 0.14, 0.40),
            "hit":   (190, 0.20, 0.65),
            "die":   (230, 0.40, 0.55),
        }
        for name, (freq, dur, vol) in defs.items():
            snd = self._load_sound_file(name)
            self.sounds[name] = snd if snd else self._gen_beep(freq, dur, vol)

        self._load_background_music()

    def _load_sound_file(self, name: str) -> pygame.mixer.Sound | None:
        for ext in (".wav", ".mp3", ".ogg"):
            path = os.path.join(SOUNDS_DIR, name + ext)
            if os.path.exists(path):
                try:
                    return pygame.mixer.Sound(path)
                except Exception:
                    pass
        return None

    def _load_background_music(self):
        for ext in (".mp3", ".wav", ".ogg"):
            path = os.path.join(SOUNDS_DIR, "background" + ext)
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(0.3)
                    pygame.mixer.music.play(-1)
                    return
                except Exception:
                    pass

    @staticmethod
    def _gen_beep(freq: float, duration: float,
                  volume: float) -> pygame.mixer.Sound:
        """Generate a sine-wave beep using only stdlib (no numpy)."""
        sample_rate = 22050
        n           = int(sample_rate * duration)
        buf         = io.BytesIO()
        with wave.open(buf, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            frames = bytearray()
            for i in range(n):
                t    = i / sample_rate
                fade = 1.0 - (t / duration) ** 0.5
                val  = int(math.sin(2 * math.pi * freq * t) * fade * 16000)
                val  = max(-32768, min(32767, val))
                frames += struct.pack("<h", val)
            wf.writeframes(bytes(frames))
        buf.seek(0)
        snd = pygame.mixer.Sound(buf)
        snd.set_volume(volume)
        return snd

    # ──────────────────────────────────────────────────────────────────────────
    # Utility
    # ──────────────────────────────────────────────────────────────────────────
    def _load_img_or_gen(self, name: str, gen_fn,
                         target_size: tuple | None = None) -> pygame.Surface:
        for ext in (".jpg", ".jpeg", ".png", ".bmp"):
            path = os.path.join(IMAGES_DIR, name + ext)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    if target_size:
                        img = pygame.transform.smoothscale(img, target_size)
                    return img
                except Exception:
                    pass
        return gen_fn()
