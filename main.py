"""
main.py – Flappeti entry point.

States
------
loading         → menu
menu            → playing | character_select | quit
character_select→ menu
playing         → game_over | menu
game_over       → playing | menu
"""

import os
import sys

import pygame

# Make sure `src` package is importable whether running from project root or elsewhere
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.constants        import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from src.asset_manager    import AssetManager
from src.score_manager    import ScoreManager
from src.loading_screen   import LoadingScreen
from src.menu             import Menu
from src.character_select import CharacterSelect
from src.playing          import PlayingState
from src.game_over        import GameOver


def main():
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)

    # Simple window icon (yellow circle)
    icon = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.circle(icon, (255, 220, 0), (16, 16), 14)
    pygame.draw.circle(icon, (20, 20, 20),  (22, 12),  5)
    pygame.display.set_icon(icon)

    clock = pygame.time.Clock()

    assets        = AssetManager()
    score_manager = ScoreManager()
    game_data     = {
        "selected_character": 0,
        "score":              0,
        "high_score":         score_manager.high_score,
        "score_manager":      score_manager,
    }

    # Uncomment the line below to enable god mode (no collision with tej):
    # game_data["god_mode"] = True

    # ── State objects ─────────────────────────────────────────────────────────
    state   = "loading"
    loading = LoadingScreen(screen, assets)
    states: dict = {}               # populated after loading finishes

    running = True
    while running:
        dt = clock.tick(FPS)

        events = pygame.event.get()
        for ev in events:
            if ev.type == pygame.QUIT:
                running = False

        # ── Loading ───────────────────────────────────────────────────────────
        if state == "loading":
            result = loading.update(events, dt)
            loading.draw()
            if result == "menu":
                states["menu"]             = Menu(screen, assets, game_data)
                states["character_select"] = CharacterSelect(screen, assets, game_data)
                state = "menu"

        # ── Menu ──────────────────────────────────────────────────────────────
        elif state == "menu":
            result = states["menu"].update(events, dt)
            states["menu"].draw()
            if result == "playing":
                states["playing"] = PlayingState(screen, assets, game_data)
                state = "playing"
            elif result == "character_select":
                states["character_select"] = CharacterSelect(screen, assets, game_data)
                state = "character_select"
            elif result == "quit":
                running = False

        # ── Character select ──────────────────────────────────────────────────
        elif state == "character_select":
            result = states["character_select"].update(events, dt)
            states["character_select"].draw()
            if result == "menu":
                states["menu"] = Menu(screen, assets, game_data)
                state = "menu"

        # ── Playing ───────────────────────────────────────────────────────────
        elif state == "playing":
            result = states["playing"].update(events, dt)
            states["playing"].draw()
            if result == "game_over":
                states["game_over"] = GameOver(screen, assets, game_data)
                state = "game_over"
            elif result == "menu":
                states["menu"] = Menu(screen, assets, game_data)
                state = "menu"

        # ── Game over ─────────────────────────────────────────────────────────
        elif state == "game_over":
            result = states["game_over"].update(events, dt)
            states["game_over"].draw()
            if result == "playing":
                game_data["score"] = 0
                states["playing"]  = PlayingState(screen, assets, game_data)
                state = "playing"
            elif result == "menu":
                states["menu"] = Menu(screen, assets, game_data)
                state = "menu"

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
