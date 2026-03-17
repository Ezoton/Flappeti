# ─── Window ──────────────────────────────────────────────────────────────────
SCREEN_WIDTH  = 480
SCREEN_HEIGHT = 700
FPS           = 60
TITLE         = "Flappeti"

# ─── Colors ───────────────────────────────────────────────────────────────────
WHITE        = (255, 255, 255)
BLACK        = (0,   0,   0  )
GREY         = (120, 120, 120)
DARK_GREY    = (50,  50,  50 )
ORANGE       = (255, 150, 30 )

# Sky / background
SKY_TOP    = (70,  130, 210)
SKY_BOTTOM = (150, 210, 240)

# Pipe
PIPE_GREEN  = (78,  185, 64 )
PIPE_DARK   = (50,  145, 38 )
PIPE_LIGHT  = (120, 215, 90 )

# Ground
GROUND_GRASS = (85,  195, 85 )
GROUND_DIRT  = (180, 140, 80 )

# UI
UI_PANEL    = (30,  30,  55, 200)   # RGBA
GOLD_COLOR  = (255, 200, 30 )
SILVER      = (200, 205, 215)
BRONZE      = (200, 140, 70 )

# ─── Physics (frame-based @ 60 fps) ──────────────────────────────────────────
GRAVITY        =  0.43
FLAP_STRENGTH  = -8.70
MAX_FALL_SPEED =  13.0

# ─── Pipe settings ────────────────────────────────────────────────────────────
PIPE_WIDTH      = 72
PIPE_CAP_HEIGHT = 28
PIPE_SPEED      = 3.5
PIPE_GAP        = 165          # pixels between top and bottom pipe
PIPE_INTERVAL   = 1800         # ms between spawns
PIPE_MIN_HEIGHT = 80           # minimum pipe segment visible
# max is computed: SCREEN_HEIGHT - GROUND_HEIGHT - PIPE_GAP - PIPE_MIN_HEIGHT

# ─── Ground ───────────────────────────────────────────────────────────────────
GROUND_HEIGHT = 80
GROUND_SPEED  = PIPE_SPEED

# ─── Bird ─────────────────────────────────────────────────────────────────────
BIRD_W = 52
BIRD_H = 42

# ─── Characters ───────────────────────────────────────────────────────────────
CHARACTERS = [
    {
        "name":        "Retep",
        "file":        "retep",
        "description": "The chosen one",
        "body":        (255, 220,  0),
        "wing":        (230, 160,  0),
        "belly":       (255, 248, 170),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 135,  0),
    },
    {
        "name":        "Köröt",
        "file":        "köröt",
        "description": "The round one",
        "body":        (220,  70,  50),
        "wing":        (170,  40,  25),
        "belly":       (255, 185, 170),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 170,  30),
    },
    {
        "name":        "Lyereg",
        "file":        "lyereg",
        "description": "Quick and nimble",
        "body":        (55,  130, 225),
        "wing":        (30,   85, 180),
        "belly":       (165, 215, 255),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 205,  45),
    },
    {
        "name":        "Dnotob",
        "file":        "dnotob",
        "description": "The mysterious one",
        "body":        (55,  200,  85),
        "wing":        (30,  150,  55),
        "belly":       (185, 255, 200),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 205,  30),
    },
    {
        "name":        "Notrám",
        "file":        "notrám",
        "description": "Smooth and stylish",
        "body":        (200,  80, 200),
        "wing":        (155,  40, 155),
        "belly":       (255, 190, 255),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 160,  30),
    },
    {
        "name":        "Rengaw",
        "file":        "rengaw",
        "description": "Born to fly",
        "body":        (255, 140,  20),
        "wing":        (200,  90,   5),
        "belly":       (255, 220, 160),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 210,  40),
    },
    {
        "name":        "Sonáj",
        "file":        "sonáj",
        "description": "Light as a feather",
        "body":        (80,  210, 210),
        "wing":        (40,  160, 160),
        "belly":       (190, 255, 255),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 200,  40),
    },
    {
        "name":        "Yhcuald",
        "file":        "yhcuald",
        "description": "Old but gold",
        "body":        (160, 160, 200),
        "wing":        (110, 110, 155),
        "belly":       (220, 220, 255),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 180,  30),
    },
    {
        "name":        "Óksiro",
        "file":        "óksiro",
        "description": "Wild and free",
        "body":        (230,  60,  60),
        "wing":        (175,  25,  25),
        "belly":       (255, 175, 155),
        "eye_outer":   (255, 255, 255),
        "eye_pupil":   (20,  20,  20 ),
        "beak":        (255, 165,  30),
    },
]

# Character-specific theme assets in Characters/bg and Characters/pipe.
# Mapping values are file basenames without extension.
CHARACTER_THEMES = {
    "retep":   {"pipe": "tej",                    "bg": "templom"},
    "köröt":   {"pipe": "hanyas",                 "bg": "bala"},
    "dnotob":  {"pipe": "csaje",                  "bg": "kajaktelep"},
    "lyereg":  {"pipe": "meki",                   "bg": "hollywood"},
    "notrám":  {"pipe": "nav",                    "bg": "kavezo"},
    "óksiro":  {"pipe": "ferfiaknokgyerekek",     "bg": "kfc"},
    "rengaw":  {"pipe": "oltas",                  "bg": "lakas"},
    "sonáj":   {"pipe": "ser",                    "bg": "malacret"},
    "yhcuald": {"pipe": "legány",                 "bg": "hongkong"},
}

# ─── Score medals ─────────────────────────────────────────────────────────────
MEDAL_BRONZE   = 10
MEDAL_SILVER   = 20
MEDAL_GOLD     = 40
MEDAL_PLATINUM = 60
