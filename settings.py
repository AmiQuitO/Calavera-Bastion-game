"""Global constants, layout regions, and Dia de los Muertos color palettes for Calavera Bastion."""

from __future__ import annotations

TITLE = "Calavera Bastion - Dia de los Muertos"
FPS = 60

# Logical mobile-portrait canvas (9:16)
CANVAS_W = 540
CANVAS_H = 960
TILE = 54
GRID_COLS = 10
GRID_ROWS = 10

# Screen layout regions (y coordinates)
HUD_TOP_Y = 0
HUD_TOP_H = 52
SKY_Y = 52
SKY_H = 98        # y: 52..150 (papel picado garland & sky header)
BOARD_X = 0
BOARD_Y = 150     # y: 150..690 (10x10 tiles = 540x540)
BOARD_SIZE = 540
GATE_Y = 690
GATE_H = 150      # y: 690..840 (ofrenda gate area, center ~800)
GATE_CENTER_Y = 800
BOTTOM_Y = 840
BOTTOM_H = 120    # y: 840..960 (2 powers + info/boss/wave panel)

# Gameplay constants
MAX_LIVES = 20
WAVE_COUNTDOWN = 25.0
EARLY_CALL_GOLD_PER_SEC = 1.5
EARLY_CALL_CD_REDUCE = 0.5
SELL_REFUND_RATIO = 0.60
RALLY_RANGE = 2.6
PATH_SNAP_MAX = 0.60
BUILD_ANIM_DURATION = 0.60

# Dia de los Muertos accent palette
MARIGOLD = (243, 156, 31)
MARIGOLD_HEX = "#f39c1f"
MAGENTA = (214, 51, 122)
MAGENTA_HEX = "#d6337a"
TEAL = (47, 183, 168)
TEAL_HEX = "#2fb7a8"
PURPLE = (123, 63, 160)
PURPLE_HEX = "#7b3fa0"
SUGAR_WHITE = (251, 243, 228)
SUGAR_WHITE_HEX = "#fbf3e4"
TURQUOISE = (63, 193, 217)
TURQUOISE_HEX = "#3fc1d9"
YELLOW = (247, 208, 60)
YELLOW_HEX = "#f7d03c"
INK = (42, 33, 27)
INK_HEX = "#2a211b"
INK_SOFT = (98, 79, 64)
DANGER = (218, 68, 58)
GOLD_COL = (245, 196, 56)

# Biome palettes
BIOME_PALETTES = {
    1: {
        "name": "Marigold Desert",
        "sky_top": (246, 208, 152),
        "sky_bot": (244, 228, 196),
        "ground": (240, 220, 180),
        "ground_hex": "#f0dcb4",
        "ground_shade": (228, 204, 158),
        "path": (217, 178, 124),
        "path_hex": "#d9b27c",
        "path_edge": (172, 134, 86),
        "gate_bg": (226, 198, 152),
        "hud_bg": (46, 32, 26),
        "panel_bg": (251, 243, 228),
        "panel_text": (42, 33, 27),
        "spot_stone": (205, 190, 164),
    },
    2: {
        "name": "Panteon Night",
        "sky_top": (48, 34, 68),
        "sky_bot": (78, 58, 98),
        "ground": (91, 74, 107),
        "ground_hex": "#5b4a6b",
        "ground_shade": (74, 59, 90),
        "path": (138, 120, 150),
        "path_hex": "#8a7896",
        "path_edge": (64, 50, 78),
        "gate_bg": (68, 53, 84),
        "hud_bg": (32, 22, 46),
        "panel_bg": (58, 44, 74),
        "panel_text": (251, 243, 228),
        "spot_stone": (122, 106, 136),
    },
    3: {
        "name": "Aztec Temples",
        "sky_top": (32, 54, 48),
        "sky_bot": (52, 82, 70),
        "ground": (58, 82, 68),
        "ground_hex": "#3a5244",
        "ground_shade": (44, 64, 52),
        "path": (154, 140, 114),
        "path_hex": "#9a8c72",
        "path_edge": (76, 68, 54),
        "gate_bg": (46, 68, 56),
        "hud_bg": (26, 36, 32),
        "panel_bg": (42, 60, 52),
        "panel_text": (251, 243, 228),
        "spot_stone": (126, 136, 118),
    },
    4: {
        "name": "Ciudad de los Muertos",
        "sky_top": (34, 20, 66),
        "sky_bot": (66, 38, 104),
        "ground": (46, 34, 82),
        "ground_hex": "#2e2252",
        "ground_shade": (36, 26, 66),
        "path": (110, 77, 136),
        "path_hex": "#6e4d88",
        "path_edge": (214, 136, 46),
        "gate_bg": (54, 34, 92),
        "hud_bg": (24, 16, 44),
        "panel_bg": (44, 30, 70),
        "panel_text": (251, 243, 228),
        "spot_stone": (132, 108, 158),
    },
}

FONT_FAMILIES = "segoeprint,comicsansms,arial"

# Difficulty modes (Campaign = Stars 1..3; Challenges = Stars 4..5, unlocked after beating Hard)
DIFFICULTY_ORDER = ("easy", "medium", "hard")
DIFFICULTY_RANK = {"easy": 1, "medium": 2, "hard": 3}
DIFFICULTIES = {
    "easy": {
        "label": "EASY",
        "max_stars": 1,
        "hp_mult": 0.68,
        "speed_mult": 0.90,
        "gold_mult": 1.25,
        "color": TEAL,
        "badge_bg": (192, 238, 224),
        "ring_color": TEAL,
        "desc": "HP 68%  ·  +25% Gold  ·  Max 1 Star",
    },
    "medium": {
        "label": "MEDIUM",
        "max_stars": 2,
        "hp_mult": 0.84,
        "speed_mult": 0.95,
        "gold_mult": 1.10,
        "color": MARIGOLD,
        "badge_bg": (254, 232, 178),
        "ring_color": MARIGOLD,
        "desc": "HP 84%  ·  +10% Gold  ·  Max 2 Stars",
    },
    "hard": {
        "label": "HARD",
        "max_stars": 3,
        "hp_mult": 1.00,
        "speed_mult": 1.00,
        "gold_mult": 1.00,
        "color": MAGENTA,
        "badge_bg": (255, 206, 226),
        "ring_color": MAGENTA,
        "desc": "HP 100%  ·  Max 3 Stars  ·  Unlocks Challenges",
    },
}
CHALLENGE_ORDER = ("heroic", "iron")
CHALLENGE_COLORS = {"heroic": TURQUOISE, "iron": MAGENTA}
MAX_CAMPAIGN_STARS = 3
MAX_TOTAL_STARS = 24 * 5

_TOWER_SHORT = {
    "archer": "Archers",
    "barracks": "Cantina",
    "mage": "Shrine",
    "artillery": "Fireworks",
}

_HEROIC_TWISTS = (
    ("Solo Manos", (), True, False, "condensed", 1.15),
    ("Camino Maldito", (), False, True, "condensed", 1.15),
    ("Sin Magia", ("mage",), False, False, "condensed", 1.15),
    ("Sin Polvora", ("artillery",), False, False, "condensed", 1.15),
    ("Fiesta de Oro", (), False, True, "single", 1.60),
)

_IRON_SPECS: dict[int, tuple[str, tuple[str, ...], bool, bool]] = {
    # Biome 1 (Marigold Desert)
    1: ("La Ultima Vela", ("artillery",), False, False),
    2: ("Sin Magia", ("mage",), False, False),
    3: ("La Ultima Vela", ("barracks",), False, False),
    4: ("Solo Arcos", ("mage", "artillery"), False, False),
    5: ("La Ultima Vela", ("barracks", "artillery"), False, False),
    6: ("Sin Magia", ("mage",), True, False),
    # Biome 2 (Panteon Night)
    7: ("La Ultima Vela", ("barracks",), False, False),
    8: ("La Ultima Vela", ("archer",), False, False),
    9: ("Sin Polvora", ("artillery",), False, False),
    10: ("Solo Manos", ("barracks", "artillery"), True, False),
    11: ("Camino Maldito", ("archer", "barracks"), False, True),
    12: ("Sin Polvora", ("artillery",), False, False),
    # Biome 3 (Aztec Temples)
    13: ("Solo Manos", ("mage",), True, False),
    14: ("Camino Maldito", ("barracks",), False, True),
    15: ("Solo Manos", ("archer",), True, False),
    16: ("Camino Maldito", ("artillery",), False, True),
    17: ("La Ultima Vela", ("barracks", "artillery"), False, False),
    18: ("Camino Maldito", ("archer",), False, True),
    # Biome 4 (Ciudad de los Muertos)
    19: ("Camino Maldito", ("mage", "barracks"), False, True),
    20: ("Solo Manos", ("archer", "artillery"), True, False),
    21: ("Camino Maldito", ("mage", "artillery"), False, True),
    22: ("Solo Manos", ("barracks",), True, False),
    23: ("Camino Maldito", ("archer", "barracks"), False, True),
    24: ("Fiesta Final", ("barracks",), True, False),
}


def _build_challenge_summary(waves_mode: str, banned: tuple[str, ...], no_powers: bool, no_sell: bool, gold_mult: float) -> str:
    parts = ["1 Life", "1 Wave" if waves_mode == "single" else "3 Waves"]
    if banned:
        parts.append("No " + "/".join(_TOWER_SHORT[t] for t in banned))
    if no_powers:
        parts.append("No Powers")
    if no_sell:
        parts.append("No Sell")
    if gold_mult >= 1.5:
        parts.append(f"+{int(round((gold_mult - 1.0) * 100))}% Gold")
    return "  |  ".join(parts)


def challenge_config(level_index: int, mode: str) -> dict:
    lv = max(1, min(24, int(level_index)))
    if mode == "heroic":
        name, banned, no_pow, no_sell, wmode, gmult = _HEROIC_TWISTS[(lv - 1) % len(_HEROIC_TWISTS)]
        return {
            "key": "heroic",
            "label": "HEROIC",
            "name": name,
            "color": TURQUOISE,
            "lives": 1,
            "waves_mode": wmode,
            "gold_mult": gmult,
            "banned_towers": banned,
            "no_powers": no_pow,
            "no_sell": no_sell,
            "summary": _build_challenge_summary(wmode, banned, no_pow, no_sell, gmult),
        }
    name, banned, no_pow, no_sell = _IRON_SPECS[lv]
    gmult = 1.25
    return {
        "key": "iron",
        "label": "IRON",
        "name": name,
        "color": MAGENTA,
        "lives": 1,
        "waves_mode": "single",
        "gold_mult": gmult,
        "banned_towers": banned,
        "no_powers": no_pow,
        "no_sell": no_sell,
        "summary": _build_challenge_summary("single", banned, no_pow, no_sell, gmult),
    }

# Radial menu clamping bounds (canvas pixels)
RADIAL_MIN_X = 60
RADIAL_MAX_X = 480
RADIAL_MIN_Y = 200
RADIAL_MAX_Y = 640
RADIAL_RADIUS = 46
RADIAL_BTN_R = 18
