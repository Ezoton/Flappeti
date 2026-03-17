"""playing.py – Main gameplay state."""
import math
import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_HEIGHT,
    BIRD_W, BIRD_H, WHITE, PIPE_SPEED, CHARACTERS,
)
from src.bird        import Bird
from src.ground      import Ground
from src.pipe_manager import PipeManager
from src.particle    import Particle, burst, score_sparkles

_READY   = "ready"
_PLAYING = "playing"
_DYING   = "dying"
_DEAD    = "dead"

_DEAD_WAIT_MS = 1100       # pause after hitting ground before game-over

_GROUND_HIT_TEXTS = {
    "retep": "kopp",
    "köröt": "azt hittem, haluztam azt a fényt",
    "dnotob": "pedig mekkora redflag volt",
    "lyereg": "szia uram heló mi poharadba estem",
    "notrám": "Auf der Heide blüht ein kleines Bümelein",
    "óksiro": "mii? vágd ki, vágd ki!",
    "rengaw": "legalább a papucsom megvan",
    "sonáj": "adjatok, alkohol, alkohol",
    "yhcuald": "ez volt a második legnagyobb hibám",
}


class PlayingState:
    def __init__(self, screen: pygame.Surface, assets, game_data: dict):
        self._screen    = screen
        self._assets    = assets
        self._data      = game_data
        self._char_idx  = game_data.get("selected_character", 0)
        self._bg        = assets.get_character_background(self._char_idx)

        self._bird  = Bird(SCREEN_WIDTH // 3,
                           SCREEN_HEIGHT // 2,
                           game_data["selected_character"],
                           assets)
        self._pipes = PipeManager(assets, self._char_idx)
        self._ground= Ground(assets)
        self._parts: list[Particle] = []

        self._score       = 0
        self._state       = _READY
        self._dead_timer  = 0
        self._kopp        = False
        char_file = CHARACTERS[self._char_idx]["file"] if 0 <= self._char_idx < len(CHARACTERS) else "retep"
        self._ground_hit_text = _GROUND_HIT_TEXTS.get(char_file, "kopp")
        self._bg_x        = 0.0   # parallax scroll offset
        self._flash_timer = 0        # bright flash on score
        self._flash_surf  = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._flash_surf.fill((255, 255, 255))

        # "READY" hint
        self._bob_y  = 0.0
        self._bob_dir= 1.0
        self._hint_alpha = 255

    # ─── update ───────────────────────────────────────────────────────────────
    def update(self, events: list, dt: int) -> str | None:
        for ev in events:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return "menu"
                if ev.key == pygame.K_SPACE:
                    self._handle_flap()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._handle_flap()

        if self._state == _READY:
            self._bob_y  += 2.2 * self._bob_dir
            if abs(self._bob_y) > 12:
                self._bob_dir *= -1
            self._bird.y      = SCREEN_HEIGHT // 2 + self._bob_y
            self._bird._update_rect()
            self._bird._anim_timer += dt
            if self._bird._anim_timer >= 130:
                self._bird._anim_timer = 0
                self._bird._anim_step  = (self._bird._anim_step + 1) % 4
            return None

        if self._state == _PLAYING:
            # Scroll background at ~25% of pipe speed for parallax effect
            bg = self._bg
            bw = bg.get_width()
            self._bg_x -= PIPE_SPEED * 0.25
            if self._bg_x <= -bw:
                self._bg_x += bw
            self._bird .update(dt)
            self._pipes.update(dt)
            self._ground.update(dt)
            self._update_particles(dt)

            # Score
            if self._pipes.check_score(self._bird.x):
                self._score          += 1
                self._data["score"]   = self._score
                if self._score > self._data.get("high_score", 0):
                    self._data["high_score"] = self._score
                self._assets.play_sound("score")
                self._parts.extend(
                    score_sparkles(self._bird.x, self._bird.y - 30))

            # Collision – pipes
            if (not self._data.get("god_mode", False)
                    and self._pipes.check_collision(self._bird.get_collision_rect())):
                self._die()
                return None

            # Collision – ground
            if self._bird.y + BIRD_H // 2 >= self._ground.top:
                self._bird.y = self._ground.top - BIRD_H // 2
                self._die(bounce=False)
                return None

            # Ceiling
            if self._bird.y - BIRD_H // 2 < 0:
                self._bird.y   = BIRD_H // 2
                self._bird.vel_y = 0

        elif self._state == _DYING:
            self._bird.update(dt)
            self._update_particles(dt)
            if self._bird.y + BIRD_H // 2 >= self._ground.top:
                self._bird.y     = self._ground.top - BIRD_H // 2
                self._bird.vel_y = 0
                self._state      = _DEAD
                self._kopp       = True

        elif self._state == _DEAD:
            self._update_particles(dt)
            self._dead_timer += dt
            if self._dead_timer >= _DEAD_WAIT_MS:
                return "game_over"

        return None

    # ─── draw ─────────────────────────────────────────────────────────────────
    def draw(self):
        s = self._screen

        # Background (parallax scroll)
        bg = self._bg
        bw = bg.get_width()
        bx = int(self._bg_x)
        s.blit(bg, (bx, 0))
        if bx + bw < SCREEN_WIDTH:
            s.blit(bg, (bx + bw, 0))

        # Pipes
        self._pipes.draw(s)

        # Particles (behind bird)
        for p in self._parts:
            p.draw(s)

        # Bird
        self._bird.draw(s)

        # Ground
        self._ground.draw(s)

        # Character-specific ground-hit text shown on impact
        if self._kopp:
            font_k = self._pick_impact_font(self._ground_hit_text)
            k_surf = font_k.render(self._ground_hit_text, True, (255, 55, 55))
            k_shad = font_k.render(self._ground_hit_text, True, (0, 0, 0))
            k_shad.set_alpha(170)
            kx = int(self._bird.x) - k_surf.get_width() // 2
            ky = self._ground.top - k_surf.get_height() - 6
            kx = max(4, min(kx, SCREEN_WIDTH - k_surf.get_width() - 4))
            s.blit(k_shad, (kx + 3, ky + 3))
            s.blit(k_surf, (kx, ky))

        # Score
        self._draw_score(s)

        # Ready hint
        if self._state == _READY:
            self._draw_ready_hint(s)

    # ─── internal helpers ─────────────────────────────────────────────────────
    def _handle_flap(self):
        if self._state == _READY:
            self._state = _PLAYING
            self._bird.flap()
        elif self._state == _PLAYING:
            self._bird.flap()

    def _die(self, bounce: bool = True):
        if self._state != _PLAYING:
            return
        self._state       = _DYING
        self._bird.alive  = False
        self._assets.play_sound("hit")
        if bounce:
            self._bird.vel_y = -5.0
        self._parts.extend(burst(self._bird.x, self._bird.y,
                                 (255, 200, 50), count=16))
        # Brief die sound after small delay
        pygame.time.set_timer(pygame.USEREVENT + 1, 180, loops=1)

    def _update_particles(self, dt: int):
        for p in self._parts:
            p.update(dt)
        self._parts = [p for p in self._parts if p.alive]

    def _draw_score(self, surf: pygame.Surface):
        font  = self._assets.fonts["score"]
        label = str(self._score)

        shadow = font.render(label, True, (0, 0, 0))
        main   = font.render(label, True, WHITE)
        cx     = SCREEN_WIDTH // 2

        shadow.set_alpha(160)
        surf.blit(shadow, (cx - shadow.get_width() // 2 + 3, 53))
        surf.blit(main,   (cx - main  .get_width() // 2,     50))

        # God-mode indicator
        if self._data.get("god_mode", False):
            gf  = self._assets.fonts["small"]
            gtx = gf.render("GOD MODE", True, (255, 80, 80))
            surf.blit(gtx, (8, 8))

    def _draw_ready_hint(self, surf: pygame.Surface):
        font  = self._assets.fonts["medium"]
        line1 = font.render("TAP TO START", True, WHITE)
        line2 = self._assets.fonts["small"].render(
            "SPACE  or  click", True, (200, 230, 255))

        cx = SCREEN_WIDTH  // 2
        cy = SCREEN_HEIGHT // 2 + 100

        # Panel
        pw, ph = 260, 70
        panel  = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 20, 50, 180), panel.get_rect(), border_radius=14)
        surf.blit(panel, (cx - pw // 2, cy - 8))

        surf.blit(line1, (cx - line1.get_width() // 2, cy - 2))
        surf.blit(line2, (cx - line2.get_width() // 2, cy + 32))

    def _pick_impact_font(self, text: str):
        max_w = SCREEN_WIDTH - 10
        fonts = (
            self._assets.fonts["title"],
            self._assets.fonts["large"],
            self._assets.fonts["medium"],
            self._assets.fonts["small"],
            self._assets.fonts["tiny"],
        )
        for fnt in fonts:
            if fnt.size(text)[0] <= max_w:
                return fnt
        return self._assets.fonts["tiny"]
