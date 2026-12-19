"""Progression, save_data.json persistence, and per-level unlock schedule."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from data_enemies import BOSSES, ENEMIES
from data_towers import TOWERS
from settings import DIFFICULTIES, DIFFICULTY_RANK

if getattr(sys, "frozen", False):
    SAVE_PATH = Path(sys.executable).resolve().parent / "save_data.json"
else:
    SAVE_PATH = Path(__file__).resolve().parent / "save_data.json"

# Required campaign level for (Skill 1, Skill 2) at ranks 1, 2, 3.
SKILL_UNLOCK_LEVELS: tuple[tuple[int, int, int], tuple[int, int, int]] = (
    (4, 10, 20),
    (7, 10, 20),
)


def skill_unlock_level(skill_idx: int, rank: int) -> int:
    """Return the campaign level required for skill_idx (0 or 1) to reach rank (1..3)."""
    idx = 0 if skill_idx == 0 else 1
    r_idx = max(0, min(2, int(rank) - 1))
    return SKILL_UNLOCK_LEVELS[idx][r_idx]


def unlocks_for(level_index: int) -> dict:
    """Cumulative unlocks available when playing level_index (1..24)."""
    lv = max(1, int(level_index))
    if lv == 1:
        max_tier = 1
    elif lv == 2:
        max_tier = 2
    else:
        max_tier = 3

    unlocked_specs: set[str] = {
        skey
        for tdef in TOWERS.values()
        for skey, sdef in tdef["specs"].items()
        if lv >= int(sdef["unlock_level"])
    }

    if lv >= 20:
        max_skill_ranks = (3, 3)
    elif lv >= 10:
        max_skill_ranks = (2, 2)
    elif lv >= 7:
        max_skill_ranks = (1, 1)
    elif lv >= 4:
        max_skill_ranks = (1, 0)
    else:
        max_skill_ranks = (0, 0)

    return {
        "max_tier": max_tier,
        "specs": unlocked_specs,             # set of unlocked spec keys (e.g. {"musketeers", ...})
        "max_skill_ranks": max_skill_ranks,  # (skill0_max_rank, skill1_max_rank)
        "militia": lv >= 1,
        "meteor": lv >= 2,
        "upgraded_powers": lv >= 9,
    }


def new_unlock_notes_for(level_index: int) -> list[str]:
    """Human-readable notes describing what newly unlocks at level_index."""
    notes = {
        1: ["Base Tier 1 towers only", "Power unlocked: Calaca Militia"],
        2: ["Tower Tier 2 unlocked", "Power unlocked: Marigold Meteor"],
        3: ["Tower Tier 3 unlocked"],
        4: ["Specialization unlocked: Marigold Musketeers (Archers)", "Specialization Skill 1 unlocked (Rank 1)"],
        5: ["Specialization unlocked: Luchador Arena (Cantina)"],
        6: ["Specialization unlocked: Castillo de Fuegos (Fireworks)"],
        7: ["Specialization unlocked: La Catrina Sorceress (Shrine)", "Specialization Skill 2 unlocked (Rank 1)"],
        8: ["Specialization unlocked: Candle Choir (Shrine)"],
        9: ["Specialization unlocked: Campana de los Muertos (Fireworks)", "Powers upgraded: 3 stronger Militia & 5 heavy Meteors"],
        10: ["Specialization unlocked: Charro Lassos (Cantina)", "Specialization Skills can now reach Rank 2"],
        13: ["Specialization unlocked: Copal Incense Shrine (Shrine)"],
        15: ["Specialization unlocked: Xolo Spirit Kennel (Cantina)"],
        19: ["Specialization unlocked: Mariachi Band (Archers)"],
        20: ["Specialization unlocked: Papel Picado Cutters (Archers)", "Specialization Skills can now reach Rank 3 (Max)"],
        21: ["Specialization unlocked: Pinata Bombard (Fireworks)"],
    }
    return notes.get(level_index, [])


def infer_difficulty_for_stars(stars: int) -> str | None:
    if stars >= 5:
        return "hard"
    if stars == 4:
        return "medium"
    if stars >= 1:
        return "easy"
    return None


def default_progress() -> dict:
    return {
        "stars": {},
        "best_diff": {},
        "unlocked": 1,
        "sound": True,
        "sfx_vol": 1.0,
        "music_vol": 0.8,
        "auto_wave": False,
        "last_diff": "medium",
        "seen_enemies": [],
        "seen_bosses": [],
    }


def _clamp_vol(val: object, fallback: float) -> float:
    try:
        v = float(val)
    except Exception:
        return fallback
    return max(0.0, min(1.0, round(v, 2)))


def load_progress() -> dict:
    default = default_progress()
    if not SAVE_PATH.exists():
        return default
    try:
        raw = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
        stars = raw.get("stars", {})
        if not isinstance(stars, dict):
            stars = {}
        clean_stars = {str(k): max(0, min(5, int(v))) for k, v in stars.items()}
        raw_bd = raw.get("best_diff", {})
        clean_bd: dict[str, str] = {}
        if isinstance(raw_bd, dict):
            for k, v in raw_bd.items():
                if v in DIFFICULTY_RANK:
                    clean_bd[str(k)] = str(v)
        # Infer difficulty for legacy saves that only stored star counts
        for k, s in clean_stars.items():
            if k not in clean_bd:
                inf = infer_difficulty_for_stars(s)
                if inf is not None:
                    clean_bd[k] = inf
        last_diff = str(raw.get("last_diff", "medium"))
        if last_diff not in DIFFICULTIES:
            last_diff = "medium"
        unlocked = max(1, min(24, int(raw.get("unlocked", 1))))
        sound_on = bool(raw.get("sound", True))
        sfx_vol = _clamp_vol(raw.get("sfx_vol", 1.0 if sound_on else 0.0), 1.0)
        music_vol = _clamp_vol(raw.get("music_vol", 0.8 if sound_on else 0.0), 0.8)
        auto_wave = bool(raw.get("auto_wave", False))

        raw_seen_e = raw.get("seen_enemies")
        if isinstance(raw_seen_e, list):
            seen_enemies = sorted({str(k) for k in raw_seen_e if str(k) in ENEMIES})
        else:
            seen_enemies = sorted(k for k, d in ENEMIES.items() if int(d.get("unlock", 99)) < unlocked)

        raw_seen_b = raw.get("seen_bosses")
        if isinstance(raw_seen_b, list):
            seen_bosses = sorted({str(k) for k in raw_seen_b if str(k) in BOSSES})
        else:
            boss_unlocks = {"xolo_gusano": 6, "charro_negro": 12, "mictlantecuhtli": 18, "reina_catrina": 24}
            seen_bosses = sorted(k for k, lv in boss_unlocks.items() if unlocked > lv)

        return {
            "stars": clean_stars,
            "best_diff": clean_bd,
            "unlocked": unlocked,
            "sound": sound_on,
            "sfx_vol": sfx_vol,
            "music_vol": music_vol,
            "auto_wave": auto_wave,
            "last_diff": last_diff,
            "seen_enemies": seen_enemies,
            "seen_bosses": seen_bosses,
        }
    except Exception:
        return default


def save_progress(data: dict) -> None:
    try:
        SAVE_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def stars_for_lives(lives: int, difficulty: str = "hard") -> int:
    if lives <= 0:
        return 0
    if difficulty == "easy":
        if lives >= 18:
            return 3
        if lives >= 6:
            return 2
        return 1
    if difficulty == "medium":
        if lives >= 18:
            return 4
        if lives >= 12:
            return 3
        if lives >= 6:
            return 2
        return 1
    # hard (max 5 stars)
    if lives >= 18:
        return 5
    if lives >= 13:
        return 4
    if lives >= 8:
        return 3
    if lives >= 4:
        return 2
    return 1
