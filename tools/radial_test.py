"""Checks that the radial layout never overlaps and stays on screen for every pad of every level."""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

pygame.init()
pygame.display.set_mode((100, 100))

from levels import LEVELS  # noqa: E402
from settings import BOARD_X, BOARD_Y, BOTTOM_Y, CANVAS_W, HUD_TOP_H, RADIAL_BTN_R, TILE  # noqa: E402
from ui_util import MIN_CENTER_GAP, _item_rect, _overlaps, layout_radial  # noqa: E402


def tile_to_px(x: float, y: float) -> tuple[float, float]:
    return BOARD_X + x * TILE, BOARD_Y + y * TILE


def main() -> int:
    bad = 0
    checked = 0
    bounds = pygame.Rect(3, HUD_TOP_H + 3, CANVAS_W - 6, BOTTOM_Y - HUD_TOP_H - 6)
    for lv in LEVELS:
        for (sc, sr) in lv["spots"]:
            px, py = tile_to_px(sc + 0.5, sr + 0.5)
            for n, tops in ((2, 1), (3, 1), (4, 4), (4, 2), (5, 3), (5, 1), (6, 3)):
                pill_ws = [34] * n
                pts = layout_radial((px, py), n, pill_ws, top_count=tops, first_angle=-90.0 if (n == 4 and tops == 4) else None)
                checked += 1
                ok = all(bounds.contains(_item_rect(x, y, pill_ws[i])) for i, (x, y) in enumerate(pts))
                ok = ok and not _overlaps(pts, pill_ws)
                ok = ok and all(math.hypot(x - px, y - py) >= RADIAL_BTN_R + 12 for x, y in pts)
                if not ok:
                    bad += 1
                    print(f"BAD level {lv['id']} spot ({sc},{sr}) n={n} tops={tops}")
    print(f"radial layouts checked: {checked}, bad: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
