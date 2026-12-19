"""Validates all 24 campaign levels: paths, spots, enemy kinds, and wave counts."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_enemies import BOSSES, ENEMIES
from levels import LEVELS
from settings import GRID_COLS, GRID_ROWS, TILE

EXPECTED_WAVES = {
    1: 6, 2: 7, 3: 8, 4: 9, 5: 10, 6: 9,
    7: 10, 8: 11, 9: 12, 10: 13, 11: 14, 12: 13,
    13: 10, 14: 11, 15: 12, 16: 12, 17: 13, 18: 12,
    19: 11, 20: 12, 21: 12, 22: 13, 23: 14, 24: 13,
}


def path_tiles_of(paths: list[list[tuple[int, int]]]) -> set[tuple[int, int]]:
    tiles: set[tuple[int, int]] = set()
    for wp_list in paths:
        for i in range(len(wp_list) - 1):
            c1, r1 = wp_list[i]
            c2, r2 = wp_list[i + 1]
            if c1 == c2:
                step = 1 if r2 >= r1 else -1
                for r in range(r1, r2 + step, step):
                    if 0 <= c1 < GRID_COLS and 0 <= r < GRID_ROWS:
                        tiles.add((c1, r))
            elif r1 == r2:
                step = 1 if c2 >= c1 else -1
                for c in range(c1, c2 + step, step):
                    if 0 <= c < GRID_COLS and 0 <= r1 < GRID_ROWS:
                        tiles.add((c, r1))
    return tiles


def _pt_seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def main() -> int:
    errors: list[str] = []
    assert len(LEVELS) == 24, f"Expected 24 levels, got {len(LEVELS)}"

    for lv in LEVELS:
        lid = lv["id"]
        name = lv["name"]

        # 1. Check paths orthogonal & in [-1..10]
        for pi, wp in enumerate(lv["paths"]):
            if len(wp) < 2:
                errors.append(f"L{lid} ({name}) path {pi}: fewer than 2 waypoints")
                continue
            for wi, (c, r) in enumerate(wp):
                if not (-1 <= c <= 10 and -1 <= r <= 10):
                    errors.append(f"L{lid} path {pi} wp {wi} ({c},{r}) outside [-1..10]")
            for wi in range(len(wp) - 1):
                c1, r1 = wp[wi]
                c2, r2 = wp[wi + 1]
                if not ((c1 == c2) ^ (r1 == r2)):
                    errors.append(f"L{lid} path {pi} seg {wp[wi]}->{wp[wi+1]} is not orthogonal")

        # 1b. All paths on a level must converge to 1 or 2 valid Ofrenda Gate exits at bottom edge
        exits = {wp[-1] for wp in lv["paths"]}
        if not (1 <= len(exits) <= 2):
            errors.append(f"L{lid} ({name}) has {len(exits)} exits {sorted(exits)}, expected 1 or 2")
        for ec, er in exits:
            if er < GRID_ROWS - 1 or not (1 <= ec <= GRID_COLS - 2):
                errors.append(f"L{lid} ({name}) exit ({ec},{er}) invalid for gate alignment (need r>=9 and 1<=c<=8)")

        ptiles = path_tiles_of(lv["paths"])

        # 2. Check spots
        seen_spots: set[tuple[int, int]] = set()
        for si, sp in enumerate(lv["spots"]):
            c, r = sp
            if not (0 <= c < GRID_COLS and 0 <= r < GRID_ROWS):
                errors.append(f"L{lid} spot {si} {sp} out of 10x10 board")
            if sp in ptiles:
                errors.append(f"L{lid} spot {si} {sp} sits on path tile")
            if sp in seen_spots:
                errors.append(f"L{lid} spot {si} {sp} duplicates another spot")
            seen_spots.add(sp)
            # Chebyshev distance <= 1 to some path tile
            adj = any(max(abs(c - pc), abs(r - pr)) <= 1 for (pc, pr) in ptiles)
            if not adj:
                errors.append(f"L{lid} spot {si} {sp} not adjacent (Chebyshev<=1) to any path tile")

        # 3. Check waves & enemy kinds
        exp_w = EXPECTED_WAVES[lid]
        if len(lv["waves"]) != exp_w:
            errors.append(f"L{lid} has {len(lv['waves'])} waves, expected {exp_w}")

        seen_enemy_biomes: set[int] = set()
        used_paths: set[int] = set()
        lv_biome = int(lv["biome"])
        for wi, wgroups in enumerate(lv["waves"]):
            for grp in wgroups:
                kind, count, iv, pidx, delay = grp
                if kind.startswith("boss:"):
                    bk = kind.split(":", 1)[1]
                    if bk not in BOSSES:
                        errors.append(f"L{lid} W{wi+1} unknown boss {bk}")
                    elif lid < 24 and int(BOSSES[bk]["biome"]) != lv_biome:
                        errors.append(f"L{lid} W{wi+1} boss {bk} biome {BOSSES[bk]['biome']} != level biome {lv_biome}")
                elif kind not in ENEMIES:
                    errors.append(f"L{lid} W{wi+1} unknown enemy {kind}")
                else:
                    eb = int(ENEMIES[kind]["biome"])
                    seen_enemy_biomes.add(eb)
                    if lid < 24 and eb != lv_biome:
                        errors.append(f"L{lid} W{wi+1} enemy {kind} biome {eb} != level biome {lv_biome}")
                if not (0 <= pidx < len(lv["paths"])):
                    errors.append(f"L{lid} W{wi+1} invalid path_idx {pidx}")
                else:
                    used_paths.add(pidx)

        missing_paths = sorted(set(range(len(lv["paths"]))) - used_paths)
        if missing_paths:
            errors.append(f"L{lid} ({name}) has unused path indices {missing_paths}")

        if lid == 24 and seen_enemy_biomes != {1, 2, 3, 4}:
            errors.append(f"L24 finale expected mixed biomes {{1,2,3,4}}, got {sorted(seen_enemy_biomes)}")

        # 4. Check scenery & river collisions against spots and paths
        rivers: list[tuple[list[tuple[float, float]], float]] = []
        for item in lv.get("scenery", []):
            sk = item["kind"]
            if sk == "prop":
                c, r = int(item["col"]), int(item["row"])
                if not (0 <= c < GRID_COLS and 0 <= r < GRID_ROWS):
                    errors.append(f"L{lid} prop {item['name']} @({c},{r}) out of bounds")
                if (c, r) in seen_spots:
                    errors.append(f"L{lid} prop {item['name']} @({c},{r}) overlaps spot")
                if (c, r) in ptiles:
                    errors.append(f"L{lid} prop {item['name']} @({c},{r}) overlaps path")
            elif sk in ("spooky_tree", "mausoleum", "house", "fountain", "jungle_bush", "arena_stands", "pyramid", "oasis"):
                ix, iy = float(item["x"]), float(item["y"])
                for sc, sr in seen_spots:
                    if abs(ix - (sc + 0.5)) < 0.65 and abs(iy - (sr + 0.5)) < 0.65:
                        errors.append(f"L{lid} {sk} @({ix},{iy}) overlaps spot@({sc},{sr})")
                for pc, pr in ptiles:
                    if abs(ix - (pc + 0.5)) < 0.65 and abs(iy - (pr + 0.5)) < 0.65:
                        errors.append(f"L{lid} {sk} @({ix},{iy}) overlaps path@({pc},{pr})")
            elif sk == "cave":
                ix, iy = float(item["x"]), float(item["y"])
                for sc, sr in seen_spots:
                    if abs(ix - (sc + 0.5)) < 0.65 and abs(iy - (sr + 0.5)) < 0.65:
                        errors.append(f"L{lid} cave @({ix},{iy}) overlaps spot@({sc},{sr})")
                if 0.8 <= ix <= GRID_COLS - 0.8 and 0.8 <= iy <= GRID_ROWS - 0.8:
                    for pc, pr in ptiles:
                        if abs(ix - (pc + 0.5)) < 0.65 and abs(iy - (pr + 0.5)) < 0.65:
                            errors.append(f"L{lid} cave @({ix},{iy}) overlaps path@({pc},{pr})")
            elif sk == "river":
                pts = [(float(p[0]), float(p[1])) for p in item["pts"]]
                half_w = float(item.get("w", 28)) / (2.0 * TILE)
                rivers.append((pts, half_w))
                for i in range(len(pts) - 1):
                    ax, ay = pts[i]
                    bx, by = pts[i + 1]
                    for sc, sr in seen_spots:
                        d = _pt_seg_dist(sc + 0.5, sr + 0.5, ax, ay, bx, by)
                        if d < half_w + 0.35:
                            errors.append(f"L{lid} river intersects spot@({sc},{sr}) (d={d:.2f})")

        for item in lv.get("scenery", []):
            if item["kind"] == "prop":
                px, py = int(item["col"]) + 0.5, int(item["row"]) + 0.5
                for pts, half_w in rivers:
                    for i in range(len(pts) - 1):
                        if _pt_seg_dist(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) < half_w + 0.25:
                            errors.append(f"L{lid} prop {item['name']} @({item['col']},{item['row']}) overlaps river")

    if errors:
        print("LEVEL VALIDATION FAILED:")
        for err in errors:
            print("  -", err)
        return 1

    print("all 24 levels valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
