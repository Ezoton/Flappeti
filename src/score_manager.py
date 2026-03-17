"""score_manager.py – Persistent high-score storage."""
import json
import os

_SAVE_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "save_data.json")


class ScoreManager:
    def __init__(self):
        self.high_score  = 0
        self.total_games = 0
        self._load()

    def _load(self):
        if os.path.exists(_SAVE_FILE):
            try:
                with open(_SAVE_FILE, "r") as f:
                    data = json.load(f)
                self.high_score  = int(data.get("high_score",  0))
                self.total_games = int(data.get("total_games", 0))
            except Exception:
                pass

    def save(self, score: int):
        """Record a finished game. Returns True if it's a new high score."""
        is_new = score > self.high_score
        if is_new:
            self.high_score = score
        self.total_games += 1
        try:
            with open(_SAVE_FILE, "w") as f:
                json.dump({"high_score": self.high_score,
                           "total_games": self.total_games}, f)
        except Exception:
            pass
        return is_new
