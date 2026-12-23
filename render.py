"""Hand-drawn Dia de los Muertos battle renderer (540x960 mobile portrait canvas)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from art_core import SpriteBank
from data_enemies import ENEMIES
from settings import (
    BIOME_PALETTES,
    BOARD_X,
    BOARD_Y,
    BUILD_ANIM_DURATION,
    CANVAS_H,
    CANVAS_W,
    FONT_FAMILIES,
    GATE_CENTER_Y,
    GATE_Y,
    GOLD_COL,
    GRID_COLS,
    GRID_ROWS,
    INK,
    MAGENTA,
    MARIGOLD,
    PURPLE,
    SKY_H,
    SKY_Y,
    SUGAR_WHITE,
    TEAL,
    TILE,
    TURQUOISE,
    WAVE_COUNTDOWN,
    YELLOW,
)
from sim import Battle
from ui_util import blit_text_centered


def tile_to_px(x: float, y: float) -> tuple[float, float]:
    return BOARD_X + x * TILE, BOARD_Y + y * TILE


def px_to_tile(px: float, py: float) -> tuple[float, float]:
    return (px - BOARD_X) / TILE, (py - BOARD_Y) / TILE


def draw_star_poly(surf: pygame.Surface, col: tuple[int, int, int], cx: float, cy: float, outer_r: float, inner_r: float, border: tuple[int, int, int] | None = INK) -> None:
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * (math.pi / 5)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(surf, col, pts)
    if border is not None:
        pygame.draw.polygon(surf, border, pts, 2)


@dataclass
class VisualParticle:
    x: float
    y: float
    vx: float
    vy: float
    col: tuple[int, int, int]
    size: float
    life: float
    max_life: float
    kind: str = "petal"  # "petal", "spark", "dust", "ring"


@dataclass
class ChainFx:
    pts: list[tuple[float, float]]
    col: tuple[int, int, int]
    life: float = 0.24


class BattleRenderer:
    """Renders static biome background once per level and animated Battle state each frame."""

    def __init__(self, sprites: SpriteBank) -> None:
        self.sprites = sprites
        self.font_sm = pygame.font.SysFont(FONT_FAMILIES, 13, bold=True)
        self.font_md = pygame.font.SysFont(FONT_FAMILIES, 16, bold=True)
        self.font_xs = pygame.font.SysFont(FONT_FAMILIES, 11, bold=True)

        self._cached_level_id: int = -1
        self._bg_surface: pygame.Surface | None = None
        self._sky_trim_surface: pygame.Surface | None = None
        self._gate_positions: list[float] = []
        self._candle_glow_pts: list[tuple[float, float, float]] = []

        self.particles: list[VisualParticle] = []
        self.chains: list[ChainFx] = []
        self.shake_timer: float = 0.0
        self.shake_amp: float = 0.0
        self.anim_time: float = 0.0

    def reset_for_level(self, battle: Battle) -> None:
        self.particles.clear()
        self.chains.clear()
        self.shake_timer = 0.0
        self._cached_level_id = battle.level_index
        self._bg_surface = self._build_background(battle)

    def _build_background(self, battle: Battle) -> pygame.Surface:
        surf = pygame.Surface((CANVAS_W, CANVAS_H))
        biome = int(battle.level_def["biome"])
        pal = BIOME_PALETTES[biome]
        rng = random.Random(battle.level_index * 1337 + 77)

        # 1. Sky Header (y: 0..150)
        sky_top = pal["sky_top"]
        sky_bot = pal["sky_bot"]
        for y in range(0, BOARD_Y):
            t = max(0.0, min(1.0, (y - SKY_Y) / max(1, SKY_H)))
            c = tuple(int(sky_top[i] + (sky_bot[i] - sky_top[i]) * t) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (CANVAS_W, y))

        # Top entrance trim surface covering y: SKY_Y..SKY_Y+19 above the sagged papel picado twine
        trim_h = 19
        trim_surf = pygame.Surface((CANVAS_W, trim_h))
        for dy in range(trim_h):
            t = max(0.0, min(1.0, dy / max(1, SKY_H)))
            c = tuple(int(sky_top[i] + (sky_bot[i] - sky_top[i]) * t) for i in range(3))
            pygame.draw.line(trim_surf, c, (0, dy), (CANVAS_W, dy))
        self._sky_trim_surface = trim_surf

        if biome == 2:
            # Night stars & crescent moon cleanly below the papel picado garland
            for _ in range(28):
                sx = rng.randint(12, CANVAS_W - 12)
                sy = rng.randint(SKY_Y + 46, BOARD_Y - 10)
                sr = rng.choice([1, 1, 2])
                pygame.draw.circle(surf, SUGAR_WHITE, (sx, sy), sr)
            pygame.draw.circle(surf, YELLOW, (496, SKY_Y + 66), 13)
            pygame.draw.circle(surf, sky_bot, (502, SKY_Y + 63), 11)
        elif biome == 3:
            # Aztec twilight stars & golden sun-stone emblem
            for _ in range(18):
                sx = rng.randint(12, CANVAS_W - 12)
                sy = rng.randint(SKY_Y + 48, BOARD_Y - 10)
                pygame.draw.circle(surf, YELLOW, (sx, sy), 1)
            pygame.draw.circle(surf, MARIGOLD, (486, SKY_Y + 68), 14)
            pygame.draw.circle(surf, YELLOW, (486, SKY_Y + 68), 10, 2)
        elif biome == 4:
            # Ciudad de los Muertos festive twilight stars & floating lanterns
            for _ in range(24):
                sx = rng.randint(12, CANVAS_W - 12)
                sy = rng.randint(SKY_Y + 46, BOARD_Y - 10)
                pygame.draw.circle(surf, rng.choice([SUGAR_WHITE, YELLOW, TURQUOISE]), (sx, sy), rng.choice([1, 2]))
            for lx in range(44, CANVAS_W - 20, 92):
                ly = SKY_Y + rng.randint(52, 74)
                pygame.draw.circle(surf, rng.choice([MAGENTA, MARIGOLD, TURQUOISE]), (lx, ly), 6)
                pygame.draw.circle(surf, YELLOW, (lx, ly), 3)

        # 2. Board Ground (y: 150..690) & Gate Zone (y: 690..840)
        pygame.draw.rect(surf, pal["ground"], (0, BOARD_Y, CANVAS_W, 540))
        pygame.draw.rect(surf, pal["gate_bg"], (0, GATE_Y, CANVAS_W, CANVAS_H - GATE_Y))

        # Subtle ground texture ticks
        for _ in range(95):
            gx = rng.randint(8, CANVAS_W - 18)
            gy = rng.randint(BOARD_Y + 8, GATE_Y - 12)
            pygame.draw.line(surf, pal["ground_shade"], (gx, gy), (gx + rng.randint(6, 16), gy + rng.randint(-2, 2)), 2)

        # Divider rim between sky and board
        pygame.draw.line(surf, INK, (0, BOARD_Y), (CANVAS_W, BOARD_Y), 3)
        pygame.draw.line(surf, INK, (0, GATE_Y), (CANVAS_W, GATE_Y), 2)

        # 3. Winding Organic Paths (ink outline + inner sandstone/panteon cobble fill)
        path_px_lists = []
        for p in battle.paths:
            pts = [tile_to_px(x, y) for (x, y) in p.pts]
            # Clamp top behind papel picado banner and bottom inside ofrenda gate
            clamped = [(px, max(SKY_Y + 34, min(GATE_CENTER_Y + 10, py))) for (px, py) in pts]
            path_px_lists.append(clamped)

        # Ink outer stroke
        for pts in path_px_lists:
            for i in range(len(pts) - 1):
                pygame.draw.line(surf, INK, pts[i], pts[i + 1], 44)
                pygame.draw.circle(surf, INK, (int(pts[i][0]), int(pts[i][1])), 22)
            pygame.draw.circle(surf, INK, (int(pts[-1][0]), int(pts[-1][1])), 22)

        # Path inner edge & main fill
        for pts in path_px_lists:
            for i in range(len(pts) - 1):
                pygame.draw.line(surf, pal["path_edge"], pts[i], pts[i + 1], 39)
                pygame.draw.circle(surf, pal["path_edge"], (int(pts[i][0]), int(pts[i][1])), 19)
            for i in range(len(pts) - 1):
                pygame.draw.line(surf, pal["path"], pts[i], pts[i + 1], 34)
                pygame.draw.circle(surf, pal["path"], (int(pts[i][0]), int(pts[i][1])), 17)
            pygame.draw.circle(surf, pal["path"], (int(pts[-1][0]), int(pts[-1][1])), 17)

        # Deterministic pebbles & marigold petals scattered along path
        for p in battle.paths:
            d = 0.4
            while d < p.total_len - 1.2:
                tx, ty, nx, ny = p.point_and_normal_at(d)
                off = rng.uniform(-0.22, 0.22)
                px, py = tile_to_px(tx + nx * off, ty + ny * off)
                if BOARD_Y + 6 <= py <= GATE_CENTER_Y - 12:
                    col = MARIGOLD if rng.random() < 0.28 else pal["path_edge"]
                    pygame.draw.circle(surf, col, (int(px), int(py)), rng.randint(2, 3))
                d += rng.uniform(0.55, 1.05)

        # 4. Biome Decorations on Empty Non-Path Non-Spot Tiles
        occupied = set(battle.spots)
        for wp_list in battle.level_def["paths"]:
            for i in range(len(wp_list) - 1):
                c1, r1 = wp_list[i]
                c2, r2 = wp_list[i + 1]
                if c1 == c2:
                    s = 1 if r2 >= r1 else -1
                    for r in range(r1, r2 + s, s):
                        occupied.add((c1, r))
                else:
                    s = 1 if c2 >= c1 else -1
                    for c in range(c1, c2 + s, s):
                        occupied.add((c, r1))

        for hd in battle.level_def.get("hazards", []):
            for t in hd.get("tiles", []):
                occupied.add(tuple(t))
            for g in hd.get("graves", []):
                occupied.add((int(g[1]), int(g[2])))

        scenery = battle.level_def.get("scenery")
        if scenery:
            self._draw_authored_scenery(surf, scenery, occupied)
        else:
            free_tiles = [(c, r) for r in range(GRID_ROWS) for c in range(GRID_COLS) if (c, r) not in occupied]
            rng.shuffle(free_tiles)
            props_b1 = ["prop_cactus", "prop_marigold", "prop_cow_skull"]
            props_b2 = ["prop_tombstone", "prop_candle", "prop_cross", "prop_marigold"]
            props_b3 = ["prop_aztec_totem", "prop_obsidian_brazier", "prop_marigold"]
            props_b4 = ["prop_fiesta_lantern", "prop_colonial_arch", "prop_marigold", "prop_candle"]
            prop_pool = {1: props_b1, 2: props_b2, 3: props_b3, 4: props_b4}.get(biome, props_b1)
            for (c, r) in free_tiles[:min(10, len(free_tiles))]:
                px, py = tile_to_px(c + rng.uniform(0.3, 0.7), r + rng.uniform(0.3, 0.7))
                pname = rng.choice(prop_pool)
                surf.blit(self.sprites.get(pname, 0, 36, 36), (px - 18, py - 24))

        # 5. Build Spot Stone Pads
        pad = self.sprites.get("spot_pad", 0, 50, 50)
        for (sc, sr) in battle.spots:
            px, py = tile_to_px(sc + 0.5, sr + 0.5)
            surf.blit(pad, (px - 25, py - 25))

        # 6. Grand Ofrenda Gate(s) anchored below EVERY unique exit column!
        # PolyPath.pts already stores tile-centered coordinates (col + 0.5).
        exit_cols = sorted({p.pts[-1][0] for p in battle.paths})
        self._gate_positions = [
            max(76.0, min(CANVAS_W - 76.0, exit_col * TILE))
            for exit_col in exit_cols
        ]
        gate_spr = self.sprites.get("ofrenda_gate", 0, 148, 116)
        for gate_x in self._gate_positions:
            surf.blit(gate_spr, (gate_x - 74, GATE_CENTER_Y - 64))

        return surf

    def ingest_sim_events(self, battle: Battle, sound) -> None:
        while battle.events:
            ev = battle.events.pop(0)
            kind = ev[0]
            if kind == "shoot":
                pkind = ev[1]
                if sound:
                    if pkind == "mariachi":
                        sound.play("shoot")
                    elif pkind.startswith("magic") or pkind in ("incense", "catrina"):
                        sound.play("zap")
                    elif pkind.startswith("artillery") or pkind in ("castillo", "pinata"):
                        sound.play("boom")
                    else:
                        sound.play("shoot")
            elif kind == "chain":
                _, spec, pts = ev
                px_pts = [tile_to_px(x, y) for (x, y) in pts]
                col = YELLOW if spec == "candle" else TURQUOISE
                self.chains.append(ChainFx(px_pts, col, 0.24))
                if spec == "campana" and px_pts:
                    ox_c, oy_c = px_pts[0]
                    self.particles.append(VisualParticle(ox_c, oy_c, 0, 0, TURQUOISE, 68.0, 0.32, 0.32, "ring"))
                    self.particles.append(VisualParticle(ox_c, oy_c, 0, 0, SUGAR_WHITE, 46.0, 0.24, 0.24, "ring"))
                elif spec == "candle" and len(px_pts) >= 2:
                    tx_c, ty_c = px_pts[-1]
                    self.particles.append(VisualParticle(tx_c, ty_c, 0, 0, YELLOW, 22.0, 0.22, 0.22, "ring"))
                if sound:
                    sound.play("bell" if spec == "campana" else "zap")
            elif kind == "impact":
                _, pkind, (tx, ty), rad = ev
                px, py = tile_to_px(tx, ty)
                col = TURQUOISE if "pinata" in pkind else (DANGER if "castillo" in pkind else MARIGOLD)
                self.particles.append(VisualParticle(px, py, 0, 0, col, rad * TILE, 0.28, 0.28, "ring"))
                for _ in range(10):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(40, 120)
                    if "pinata" in pkind:
                        scol = random.choice([TURQUOISE, (194, 232, 240), SUGAR_WHITE, TEAL])
                    elif "castillo" in pkind:
                        scol = random.choice([MARIGOLD, DANGER, YELLOW, (64, 52, 56)])
                    else:
                        scol = random.choice([MARIGOLD, YELLOW, DANGER, (214, 190, 152)])
                    self.particles.append(VisualParticle(px, py, math.cos(ang) * spd, math.sin(ang) * spd, scol, 4.0, 0.42, 0.42, "spark"))
                if sound:
                    sound.play("boom")
            elif kind == "melee_hit":
                _, (mx, my) = ev
                px, py = tile_to_px(mx, my)
                for _ in range(2):
                    self.particles.append(VisualParticle(
                        px + random.uniform(-6, 6), py + random.uniform(-4, 4),
                        random.uniform(-18, 18), random.uniform(-22, -6),
                        (212, 184, 146), 5.0, 0.32, 0.32, "dust",
                    ))
            elif kind == "death":
                _, _ekind, _gold, (ex, ey) = ev
                px, py = tile_to_px(ex, ey)
                for _ in range(6):
                    self.particles.append(VisualParticle(
                        px + random.uniform(-6, 6), py - 8,
                        random.uniform(-32, 32), random.uniform(-42, -10),
                        MARIGOLD if random.random() < 0.7 else YELLOW, 4.0, 0.55, 0.55, "petal",
                    ))
            elif kind in ("build", "upgrade", "specialize"):
                pos = ev[-1]
                px, py = tile_to_px(pos[0], pos[1])
                for _ in range(10):
                    ang = random.uniform(0, math.tau)
                    self.particles.append(VisualParticle(
                        px, py + 8, math.cos(ang) * 42, math.sin(ang) * 26 - 10,
                        (226, 206, 174), 7.0, 0.50, 0.50, "dust",
                    ))
                if sound:
                    sound.play("build")
            elif kind == "sell":
                if sound:
                    sound.play("coin")
            elif kind == "wave_call":
                if sound:
                    sound.play("guitar")
            elif kind in ("boss_spawn", "boss_surface"):
                self.shake_timer = 0.55
                self.shake_amp = 4.0
                if kind == "boss_surface":
                    bx, by = ev[2]
                    px, py = tile_to_px(bx, by)
                    self.particles.append(VisualParticle(px, py, 0, 0, MARIGOLD, 2.0 * TILE, 0.55, 0.55, "ring"))
                    for _ in range(16):
                        ang = random.uniform(0, math.tau)
                        self.particles.append(VisualParticle(px, py, math.cos(ang) * 90, math.sin(ang) * 70, (217, 178, 124), 7.0, 0.65, 0.65, "dust"))
                if sound:
                    sound.play("boss_roar")
            elif kind in ("grito", "lasso"):
                if sound:
                    sound.play("trumpet")
            elif kind == "toll":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, TURQUOISE, ev[2] * TILE, 0.40, 0.40, "ring"))
                if sound:
                    sound.play("bell")
            elif kind in ("contract_start", "contract_fail", "serenata"):
                if sound:
                    sound.play("guitar")
            elif kind == "boss_waltz":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, MARIGOLD, ev[2] * TILE, 0.45, 0.45, "ring"))
            elif kind == "boss_confetti":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, MAGENTA, ev[2] * TILE, 0.40, 0.40, "ring"))
                for _ in range(12):
                    ang = random.uniform(0, math.tau)
                    self.particles.append(VisualParticle(px, py, math.cos(ang) * 85, math.sin(ang) * 85, random.choice([MAGENTA, YELLOW, TURQUOISE]), 4.5, 0.55, 0.55, "petal"))
            elif kind == "boss_encore":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, MAGENTA, 32.0, 0.45, 0.45, "ring"))
            elif kind == "portal_jump":
                for xy, col in ((ev[1], TURQUOISE), (ev[2], PURPLE)):
                    px, py = tile_to_px(xy[0], xy[1])
                    self.particles.append(VisualParticle(px, py, 0, 0, col, 28.0, 0.40, 0.40, "ring"))
            elif kind == "grave_erupt":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                for _ in range(8):
                    ang = random.uniform(0, math.tau)
                    self.particles.append(VisualParticle(px, py, math.cos(ang) * 55, math.sin(ang) * 55, SUGAR_WHITE, 4.0, 0.45, 0.45, "dust"))
            elif kind == "firework":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                rad_px = float(ev[2]) * TILE
                self.shake_timer = max(self.shake_timer, 0.24)
                self.shake_amp = max(self.shake_amp, 2.5)
                self.particles.append(VisualParticle(px, py, 0, 0, MAGENTA, rad_px, 0.40, 0.40, "ring"))
                self.particles.append(VisualParticle(px, py, 0, 0, YELLOW, rad_px * 0.65, 0.28, 0.28, "ring"))
                for _ in range(16):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(55, 145)
                    col = random.choice([MAGENTA, MARIGOLD, TURQUOISE, YELLOW])
                    self.particles.append(VisualParticle(px, py, math.cos(ang) * spd, math.sin(ang) * spd, col, 4.5, 0.50, 0.50, "spark"))
                if sound:
                    sound.play("firework")
            elif kind == "storm_start":
                self.shake_timer = max(self.shake_timer, 0.25)
                self.shake_amp = max(self.shake_amp, 1.8)
                for _ in range(16):
                    sx = random.uniform(24, CANVAS_W - 24)
                    sy = random.uniform(BOARD_Y + 24, GATE_Y - 24)
                    self.particles.append(VisualParticle(
                        sx, sy, random.uniform(55, 105), random.uniform(-18, 18),
                        (217, 178, 124), random.uniform(4.5, 7.0), 0.70, 0.70, "dust",
                    ))
            elif kind == "breeze_start":
                for _ in range(18):
                    sx = random.uniform(24, CANVAS_W - 24)
                    sy = random.uniform(BOARD_Y + 24, GATE_Y - 24)
                    self.particles.append(VisualParticle(
                        sx, sy, random.uniform(40, 90), random.uniform(-20, 12),
                        MARIGOLD if random.random() < 0.7 else YELLOW, 4.5, 0.80, 0.80, "petal",
                    ))
            elif kind == "haunt_warn":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, PURPLE, 34.0, 0.55, 0.55, "ring"))
                for _ in range(6):
                    self.particles.append(VisualParticle(
                        px + random.uniform(-10, 10), py + random.uniform(-6, 6),
                        random.uniform(-18, 18), random.uniform(-42, -16),
                        TURQUOISE, 3.5, 0.55, 0.55, "spark",
                    ))
            elif kind == "book_silence":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                rad_px = float(ev[2]) * TILE
                self.particles.append(VisualParticle(px, py, 0, 0, PURPLE, rad_px, 0.45, 0.45, "ring"))
                for _ in range(12):
                    ang = random.uniform(0, math.tau)
                    spd = random.uniform(40, 95)
                    self.particles.append(VisualParticle(
                        px, py, math.cos(ang) * spd, math.sin(ang) * spd,
                        random.choice([PURPLE, MAGENTA, TURQUOISE]), 4.0, 0.50, 0.50, "spark",
                    ))
            elif kind == "xolo_blink":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, TURQUOISE, 26.0, 0.36, 0.36, "ring"))
                for _ in range(7):
                    ang = random.uniform(0, math.tau)
                    self.particles.append(VisualParticle(
                        px, py, math.cos(ang) * 65, math.sin(ang) * 65,
                        TURQUOISE, 3.5, 0.38, 0.38, "spark",
                    ))
            elif kind == "trample":
                px, py = tile_to_px(ev[1][0], ev[1][1])
                self.particles.append(VisualParticle(px, py, 0, 0, (217, 178, 124), 26.0, 0.34, 0.34, "ring"))
                for _ in range(6):
                    ang = random.uniform(0, math.tau)
                    self.particles.append(VisualParticle(
                        px, py, math.cos(ang) * 58, math.sin(ang) * 42 - 12,
                        (212, 184, 146), 4.5, 0.42, 0.42, "dust",
                    ))

    def update_fx(self, dt: float) -> None:
        self.anim_time += dt
        if self.shake_timer > 0.0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        keep_p = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0.0:
                continue
            p.x += p.vx * dt
            p.y += p.vy * dt
            if p.kind == "petal":
                p.vy += 65.0 * dt
                p.vx *= (1.0 - 1.5 * dt)
            elif p.kind == "spark":
                p.vy += 120.0 * dt
            keep_p.append(p)
        self.particles = keep_p

        keep_c = []
        for c in self.chains:
            c.life -= dt
            if c.life > 0.0:
                keep_c.append(c)
        self.chains = keep_c

    def draw_battle(
        self,
        canvas: pygame.Surface,
        battle: Battle,
        rally_preview_spot: int | None = None,
        range_preview_spot: int | None = None,
        range_preview_radius: float | None = None,
        highlight_path_idx: int | None = None,
    ) -> None:
        if self._cached_level_id != battle.level_index or self._bg_surface is None:
            self.reset_for_level(battle)

        frame = int(self.anim_time * 5.0) % 2
        biome = int(battle.level_def["biome"])

        # Screen shake offset
        ox, oy = 0, 0
        if self.shake_timer > 0.0:
            ox = int(random.uniform(-self.shake_amp, self.shake_amp))
            oy = int(random.uniform(-self.shake_amp, self.shake_amp))

        canvas.blit(self._bg_surface, (ox, oy))
        self._draw_hazards(canvas, battle, frame)

        if highlight_path_idx is not None and 0 <= highlight_path_idx < len(battle.paths):
            p = battle.paths[highlight_path_idx]
            pts = [
                (px, max(SKY_Y + 34, min(GATE_CENTER_Y + 10, py)))
                for (px, py) in (tile_to_px(x, y) for (x, y) in p.pts)
            ]
            if len(pts) >= 2:
                pulse = 0.5 + 0.5 * math.sin(self.anim_time * 6.0)
                ov = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
                pygame.draw.lines(ov, (*YELLOW, int(110 + 70 * pulse)), False, pts, 14)
                pygame.draw.lines(ov, (*MARIGOLD, int(160 + 60 * pulse)), False, pts, 6)
                canvas.blit(ov, (0, 0))

        # Rally range circle if aiming rally
        if rally_preview_spot is not None and rally_preview_spot in battle.towers:
            tw = battle.towers[rally_preview_spot]
            tx, ty = tile_to_px(tw.x, tw.y)
            pygame.draw.circle(canvas, TEAL, (int(tx), int(ty)), int(2.6 * TILE), 2)

        # Range preview under radial menu
        if range_preview_spot is not None and range_preview_radius is not None:
            sc, sr = battle.spots[range_preview_spot]
            tx, ty = tile_to_px(sc + 0.5, sr + 0.5)
            rad_px = int(range_preview_radius * TILE)
            ring_s = pygame.Surface((rad_px * 2 + 4, rad_px * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring_s, (*TURQUOISE, 34), (rad_px + 2, rad_px + 2), rad_px)
            pygame.draw.circle(ring_s, (*TURQUOISE, 185), (rad_px + 2, rad_px + 2), rad_px, 2)
            canvas.blit(ring_s, (int(tx - rad_px - 2), int(ty - rad_px - 2)))

        # Zones (Incense clouds, Candy caltrops, Toro de Fuego)
        for z in battle.zones:
            zx, zy = tile_to_px(z.x, z.y)
            if z.kind == "incense":
                zs = pygame.Surface((int(z.radius * TILE * 2), int(z.radius * TILE * 2)), pygame.SRCALPHA)
                r = int(z.radius * TILE)
                pygame.draw.circle(zs, (*TEAL, 85), (r, r), r)
                pygame.draw.circle(zs, (*TURQUOISE, 145), (r, r), r, 2)
                canvas.blit(zs, (int(zx - r), int(zy - r)))
            elif z.kind == "caltrops":
                r = int(z.radius * TILE)
                zs = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(zs, (46, 178, 206, 78), (r, r), r)
                pygame.draw.circle(zs, (176, 238, 246, 150), (r, r), r, 2)
                canvas.blit(zs, (int(zx - r), int(zy - r)))
                for ang in (0.4, 1.8, 3.1, 4.5, 5.6):
                    cx_d = zx + math.cos(ang) * (r * 0.52)
                    cy_d = zy + math.sin(ang) * (r * 0.52)
                    pygame.draw.circle(canvas, (194, 242, 248) if int(ang * 2) % 2 == 0 else TURQUOISE, (int(cx_d), int(cy_d)), 4)
                    pygame.draw.circle(canvas, INK, (int(cx_d), int(cy_d)), 4, 1)
            elif z.kind == "toro":
                bull = self.sprites.get("icon_bull", frame, 44, 44)
                canvas.blit(bull, (zx - 22, zy - 26))

        # Depth-sort Towers, Soldiers, Ground Enemies & Boss by y coordinate
        render_items: list[tuple[float, str, object]] = []
        for t in battle.towers.values():
            render_items.append((t.y + 0.05, "tower", t))
        for s in battle.soldiers:
            if not s.dead:
                render_items.append((s.y, "soldier", s))
        for e in battle.enemies:
            if not e.flying_effective:
                render_items.append((e.y, "enemy", e))

        render_items.sort(key=lambda it: it[0])

        for _, kind, obj in render_items:
            if kind == "tower":
                self._draw_tower(canvas, battle, obj, frame)
            elif kind == "soldier":
                self._draw_soldier(canvas, obj, frame)
            elif kind == "enemy":
                self._draw_enemy(canvas, obj, frame)

        # Flying enemies rendered above everything with ground shadow & -14px offset
        for e in battle.enemies:
            if e.flying_effective:
                self._draw_enemy(canvas, e, frame)

        # Projectiles (matching Calavera Bastion reference sheet visuals)
        for p in battle.projectiles:
            px, py = tile_to_px(p.x, p.y)
            ang = math.atan2(p.ty - p.y, p.tx - p.x)
            ca, sa = math.cos(ang), math.sin(ang)
            if p.is_ballistic:
                prog = min(1.0, p.elapsed / max(0.05, p.flight_time))
                arc = math.sin(prog * math.pi) * (72.0 if p.kind != "meteor" else 0.0)
                tx, ty = tile_to_px(p.tx, p.ty)
                pygame.draw.ellipse(canvas, (30, 22, 18), (int(tx - 9), int(ty - 4), 18, 8), 1)
                draw_y = py - arc
                ix, iy = int(px), int(draw_y)
                if p.kind == "meteor":
                    pygame.draw.circle(canvas, MARIGOLD, (ix, iy), 12)
                    pygame.draw.circle(canvas, YELLOW, (ix, iy), 7)
                    pygame.draw.circle(canvas, INK, (ix, iy), 12, 2)
                elif "pinata" in p.kind:
                    # Steam Mortar: swirling turquoise pressurized water/steam orb
                    pygame.draw.circle(canvas, (34, 166, 200), (ix, iy), 8)
                    pygame.draw.circle(canvas, (112, 228, 236), (ix - 1, iy - 1), 5)
                    pygame.draw.circle(canvas, SUGAR_WHITE, (ix - 3, iy - 3), 2)
                    pygame.draw.circle(canvas, INK, (ix, iy), 8, 2)
                elif "castillo" in p.kind:
                    # Volcano Cauldron: cracked dark magma boulder glowing orange-gold
                    pygame.draw.circle(canvas, (62, 48, 52), (ix, iy), 8)
                    pygame.draw.line(canvas, MARIGOLD, (ix - 5, iy - 2), (ix + 4, iy + 2), 2)
                    pygame.draw.line(canvas, YELLOW, (ix + 1, iy - 5), (ix - 2, iy + 5), 2)
                    pygame.draw.circle(canvas, INK, (ix, iy), 8, 2)
                elif p.kind == "artillery_2":
                    # Rebel Cannon T2: red dynamite bundle with spark
                    pygame.draw.rect(canvas, (188, 52, 44), (ix - 6, iy - 4, 12, 8), border_radius=2)
                    pygame.draw.rect(canvas, INK, (ix - 6, iy - 4, 12, 8), 1, border_radius=2)
                    pygame.draw.circle(canvas, YELLOW, (ix + 7, iy - 5), 3)
                elif p.kind == "artillery_3":
                    # Rebel Cannon T3: heavy brass-banded mortar shell
                    pygame.draw.circle(canvas, (58, 54, 62), (ix, iy), 7)
                    pygame.draw.line(canvas, GOLD_COL, (ix - 6, iy), (ix + 6, iy), 2)
                    pygame.draw.circle(canvas, YELLOW, (ix + 5, iy - 6), 3)
                    pygame.draw.circle(canvas, INK, (ix, iy), 7, 2)
                else:
                    # Rebel Cannon T1: cast-iron black bomb with lit yellow fuse
                    pygame.draw.circle(canvas, (54, 52, 58), (ix, iy), 6)
                    pygame.draw.circle(canvas, (124, 122, 130), (ix - 2, iy - 2), 2)
                    pygame.draw.circle(canvas, YELLOW, (ix + 5, iy - 5), 3)
                    pygame.draw.circle(canvas, INK, (ix, iy), 6, 2)
            elif p.kind == "catrina":
                # Soul Guillotine: heavy purple-gold faceted diamond shard
                pts = [
                    (px + ca * 9, py + sa * 9),
                    (px - sa * 5, py + ca * 5),
                    (px - ca * 9, py - sa * 9),
                    (px + sa * 5, py - ca * 5),
                ]
                pygame.draw.polygon(canvas, PURPLE, pts)
                pygame.draw.polygon(canvas, GOLD_COL, pts, 2)
                pygame.draw.circle(canvas, MAGENTA, (int(px), int(py)), 3)
            elif p.kind == "incense":
                # Spirit Prism: jagged turquoise-jade spirit crystal bolt
                pts = [
                    (px + ca * 9, py + sa * 9),
                    (px - sa * 4.5, py + ca * 4.5),
                    (px - ca * 7, py - sa * 7),
                    (px + sa * 4.5, py - ca * 4.5),
                ]
                pygame.draw.polygon(canvas, (64, 212, 168), pts)
                pygame.draw.polygon(canvas, INK, pts, 1)
                pygame.draw.line(canvas, SUGAR_WHITE, (int(px - ca * 4), int(py - sa * 4)), (int(px + ca * 5), int(py + sa * 5)), 2)
            elif p.kind.startswith("magic"):
                # Incense Shrine T1 flame / T2 swirling incense / T3 flaming spirit skull orb
                ix, iy = int(px), int(py)
                if p.kind == "magic_3":
                    pygame.draw.circle(canvas, MARIGOLD, (ix, iy), 8)
                    pygame.draw.circle(canvas, YELLOW, (ix, iy), 6)
                    pygame.draw.circle(canvas, SUGAR_WHITE, (ix, iy), 4)
                    pygame.draw.circle(canvas, INK, (ix - 1, iy - 1), 1)
                    pygame.draw.circle(canvas, INK, (ix + 2, iy - 1), 1)
                elif p.kind == "magic_2":
                    pygame.draw.circle(canvas, (238, 194, 114), (int(px - ca * 5), int(py - sa * 5)), 4)
                    pygame.draw.circle(canvas, MARIGOLD, (ix, iy), 6)
                    pygame.draw.circle(canvas, YELLOW, (ix, iy), 3)
                    pygame.draw.circle(canvas, INK, (ix, iy), 6, 1)
                else:
                    pygame.draw.circle(canvas, MARIGOLD, (ix, iy), 6)
                    pygame.draw.circle(canvas, YELLOW, (ix, iy), 3)
                    pygame.draw.circle(canvas, SUGAR_WHITE, (ix, iy - 1), 1)
            elif p.kind == "papel":
                # Disc Spinner: spinning 4-blade colorful pinwheel disc
                rot = self.anim_time * 16.0
                for bi, bcol in enumerate((MAGENTA, TURQUOISE, YELLOW, TEAL)):
                    ba = rot + bi * (math.pi * 0.5)
                    bpts = [
                        (px, py),
                        (px + math.cos(ba) * 7.5, py + math.sin(ba) * 7.5),
                        (px + math.cos(ba + 0.75) * 6.0, py + math.sin(ba + 0.75) * 6.0),
                    ]
                    pygame.draw.polygon(canvas, bcol, bpts)
                pygame.draw.circle(canvas, INK, (int(px), int(py)), 7, 1)
                pygame.draw.circle(canvas, SUGAR_WHITE, (int(px), int(py)), 2)
            elif p.kind == "mariachi":
                # Lantern Bolt: iron bolt tipped with blazing amber lantern flame
                bx, by = px - ca * 11, py - sa * 11
                pygame.draw.line(canvas, (56, 60, 74), (int(bx), int(by)), (int(px), int(py)), 3)
                pygame.draw.circle(canvas, MARIGOLD, (int(px), int(py)), 5)
                pygame.draw.circle(canvas, YELLOW, (int(px), int(py)), 3)
                pygame.draw.circle(canvas, INK, (int(px), int(py)), 5, 1)
            elif p.kind == "musketeers":
                # Sniper Watch: gleaming brass rifle bullet with golden speed streaks
                bx, by = px - ca * 13, py - sa * 13
                pygame.draw.line(canvas, YELLOW, (int(bx), int(by)), (int(px - ca * 3), int(py - sa * 3)), 2)
                pygame.draw.line(canvas, INK, (int(px - ca * 5), int(py - sa * 5)), (int(px + ca * 4), int(py + sa * 4)), 5)
                pygame.draw.line(canvas, GOLD_COL, (int(px - ca * 4), int(py - sa * 4)), (int(px + ca * 3), int(py + sa * 3)), 3)
            else:
                # Bone Archer Watch: wooden shaft, orange fletching & bright bone tip
                bx, by = px - ca * 12, py - sa * 12
                pygame.draw.line(canvas, INK, (int(bx), int(by)), (int(px), int(py)), 4)
                pygame.draw.line(canvas, (150, 96, 54), (int(bx), int(by)), (int(px - ca * 3), int(py - sa * 3)), 2)
                pygame.draw.circle(canvas, MARIGOLD, (int(bx), int(by)), 2)
                pygame.draw.circle(canvas, SUGAR_WHITE, (int(px), int(py)), 2)

        # Chain lightning / Helio solar beams / Tolling shockwaves
        for c in self.chains:
            if len(c.pts) >= 2:
                if c.col == YELLOW:
                    pygame.draw.lines(canvas, MARIGOLD, False, c.pts, 6)
                    pygame.draw.lines(canvas, YELLOW, False, c.pts, 4)
                    pygame.draw.lines(canvas, SUGAR_WHITE, False, c.pts, 2)
                else:
                    pygame.draw.lines(canvas, INK, False, c.pts, 5)
                    pygame.draw.lines(canvas, c.col, False, c.pts, 3)

        # Particles
        for pt in self.particles:
            t = pt.life / max(0.01, pt.max_life)
            if pt.kind == "ring":
                r = int(pt.size * (1.0 - t * 0.5))
                if r > 2:
                    pygame.draw.circle(canvas, pt.col, (int(pt.x), int(pt.y)), r, 3)
            else:
                rad = max(1, int(pt.size * (0.4 + 0.6 * t)))
                pygame.draw.circle(canvas, pt.col, (int(pt.x), int(pt.y)), rad)
                if pt.kind == "petal":
                    pygame.draw.circle(canvas, INK, (int(pt.x), int(pt.y)), rad, 1)

        # Foreground Z-order: top entrance trim + papel picado banner and front archway of ofrenda gate
        # drawn after enemies and projectiles so enemies emerge from under the banner and walk into the gate.
        if self._sky_trim_surface is not None:
            canvas.blit(self._sky_trim_surface, (ox, SKY_Y + oy))
        banner = self.sprites.get("papel_banner", 0, 140, 52)
        for bx in range(-8, CANVAS_W, 134):
            canvas.blit(banner, (bx + ox, SKY_Y + 4 + oy))
        gate_front = self.sprites.get("ofrenda_gate_front", 0, 148, 116)
        for gate_x in self._gate_positions:
            canvas.blit(gate_front, (gate_x - 74 + ox, GATE_CENTER_Y - 64 + oy))

        # Ambient drifting petals / temple fireflies (subtle, no glow circles)
        mote_count = 6 if biome in (1, 3) else (8 if biome == 4 else 4)
        mote_col = MARIGOLD if biome == 1 else (TURQUOISE if biome in (2, 3) else MAGENTA)
        for mi in range(mote_count):
            mx = ((mi * 73 + self.anim_time * (14 + mi % 5 * 3)) % (CANVAS_W - 20)) + 10
            my = BOARD_Y + 24 + ((mi * 59 + math.sin(self.anim_time * 1.6 + mi) * 18) % (GATE_Y - BOARD_Y - 48))
            pygame.draw.circle(canvas, mote_col if mi % 2 == 0 else YELLOW, (int(mx), int(my)), 2)

        # Barracks Rally Banner Flags
        for t in battle.towers.values():
            if t.ttype == "barracks" and not t.disabled:
                rx, ry = tile_to_px(t.rally[0], t.rally[1])
                flag = self.sprites.get("icon_rally", frame, 24, 24)
                canvas.blit(flag, (rx - 12, ry - 22))

    def _draw_authored_scenery(self, surf: pygame.Surface, scenery: list[dict], occupied: set[tuple[int, int]]) -> None:
        """Draw hand-authored level landmarks, plazas, rivers, bridges, cliffs, caves, and props."""
        ground_kinds = {"plaza", "oasis", "river", "bridge", "cliff", "colosseum_wall"}
        ordered = [it for it in scenery if it["kind"] in ground_kinds] + [
            it for it in scenery if it["kind"] not in ground_kinds
        ]
        for item in ordered:
            kind = item["kind"]
            if kind == "plaza":
                px, py = tile_to_px(item["x"], item["y"])
                pw = int(item.get("w", 2.0) * TILE)
                ph = int(item.get("h", 2.0) * TILE)
                rect = pygame.Rect(int(px - pw // 2), int(py - ph // 2), pw, ph)
                col = tuple(item.get("col", (92, 82, 112)))
                edge = tuple(item.get("edge", (64, 56, 82)))
                pygame.draw.rect(surf, col, rect, border_radius=8)
                # Subtle cobblestone grid seams
                for sy in range(rect.top + 14, rect.bottom - 6, 14):
                    pygame.draw.line(surf, edge, (rect.left + 6, sy), (rect.right - 6, sy), 1)
                for sx in range(rect.left + 16, rect.right - 6, 18):
                    pygame.draw.line(surf, edge, (sx, rect.top + 4), (sx, rect.bottom - 4), 1)
                pygame.draw.rect(surf, INK, rect, 2, border_radius=8)
            elif kind == "oasis":
                ox, oy = tile_to_px(item["x"], item["y"])
                rx, ry = int(item.get("rx", 42)), int(item.get("ry", 24))
                pygame.draw.ellipse(surf, (196, 162, 108), (int(ox - rx - 4), int(oy - ry - 4), (rx + 4) * 2, (ry + 4) * 2))
                pygame.draw.ellipse(surf, (58, 166, 178), (int(ox - rx), int(oy - ry), rx * 2, ry * 2))
                pygame.draw.ellipse(surf, (118, 212, 220), (int(ox - rx * 0.5), int(oy - ry * 0.5), rx, ry))
            elif kind == "river":
                pts = [tile_to_px(p[0], p[1]) for p in item["pts"]]
                col = tuple(item.get("col", (52, 152, 142)))
                edge = tuple(item.get("edge", (32, 102, 96)))
                w = int(item.get("w", 28))
                pygame.draw.lines(surf, edge, False, pts, w + 6)
                pygame.draw.lines(surf, col, False, pts, w)
                shimmer = tuple(min(255, c + 36) for c in col)
                pygame.draw.lines(surf, shimmer, False, pts, max(3, w // 4))
            elif kind == "bridge":
                bx, by = tile_to_px(item["x"], item["y"])
                horiz = item.get("horiz", True)
                bw, bh = (56, 36) if horiz else (36, 56)
                rect = pygame.Rect(int(bx - bw // 2), int(by - bh // 2), bw, bh)
                pygame.draw.rect(surf, item.get("col", (156, 104, 62)), rect, border_radius=4)
                pygame.draw.rect(surf, INK, rect, 2, border_radius=4)
            elif kind == "cliff":
                pts = [tile_to_px(p[0], p[1]) for p in item["pts"]]
                pygame.draw.polygon(surf, tuple(item.get("col", (166, 98, 62))), pts)
                pygame.draw.polygon(surf, INK, pts, 2)
            elif kind == "cave":
                cx, cy = tile_to_px(item["x"], item["y"])
                pygame.draw.ellipse(surf, (76, 62, 54), (int(cx - 22), int(cy - 18), 44, 34))
                pygame.draw.ellipse(surf, (22, 16, 20), (int(cx - 14), int(cy - 10), 28, 22))
                pygame.draw.ellipse(surf, INK, (int(cx - 22), int(cy - 18), 44, 34), 2)
            elif kind == "pyramid":
                px, py = tile_to_px(item["x"], item["y"])
                for step, (sw, sh, col) in enumerate(((74, 14, (108, 122, 104)), (54, 12, (124, 138, 118)), (36, 12, (140, 152, 130)), (20, 10, MARIGOLD))):
                    r = pygame.Rect(int(px - sw // 2), int(py + 12 - step * 11), sw, sh)
                    pygame.draw.rect(surf, col, r)
                    pygame.draw.rect(surf, INK, r, 2)
            elif kind == "colosseum_wall":
                cx, cy = tile_to_px(item["x"], item["y"])
                rx, ry = int(item.get("rx", 210)), int(item.get("ry", 190))
                pygame.draw.ellipse(surf, (186, 132, 86), (int(cx - rx), int(cy - ry), rx * 2, ry * 2), 16)
                pygame.draw.ellipse(surf, (224, 178, 126), (int(cx - rx + 5), int(cy - ry + 5), (rx - 5) * 2, (ry - 5) * 2), 4)
                pygame.draw.ellipse(surf, INK, (int(cx - rx), int(cy - ry), rx * 2, ry * 2), 2)
                for ai in range(24):
                    ang = ai * (math.tau / 24)
                    px_r = int(cx + math.cos(ang) * (rx - 6))
                    py_r = int(cy + math.sin(ang) * (ry - 6))
                    pcol = MAGENTA if ai % 3 == 0 else (MARIGOLD if ai % 3 == 1 else TURQUOISE)
                    pygame.draw.circle(surf, pcol, (px_r, py_r), 3)
            elif kind == "arena_stands":
                sx, sy = tile_to_px(item["x"], item["y"])
                rect = pygame.Rect(int(sx - 24), int(sy - 14), 48, 28)
                pygame.draw.rect(surf, (152, 82, 54), rect, border_radius=4)
                pygame.draw.line(surf, MARIGOLD, (rect.left + 3, rect.top + 8), (rect.right - 3, rect.top + 8), 3)
                pygame.draw.line(surf, YELLOW, (rect.left + 3, rect.top + 16), (rect.right - 3, rect.top + 16), 3)
                pygame.draw.line(surf, MAGENTA, (rect.left + 3, rect.top + 23), (rect.right - 3, rect.top + 23), 2)
                pygame.draw.rect(surf, INK, rect, 2, border_radius=4)
            elif kind == "mausoleum":
                mx, my = tile_to_px(item["x"], item["y"])
                base = pygame.Rect(int(mx - 19), int(my - 10), 38, 24)
                pygame.draw.rect(surf, (88, 76, 108), base, border_radius=2)
                pygame.draw.rect(surf, INK, base, 2, border_radius=2)
                roof = [(mx - 22, my - 10), (mx, my - 24), (mx + 22, my - 10)]
                pygame.draw.polygon(surf, (118, 102, 138), roof)
                pygame.draw.polygon(surf, INK, roof, 2)
                door = pygame.Rect(int(mx - 6), int(my - 2), 12, 16)
                pygame.draw.rect(surf, (32, 24, 38), door, border_top_left_radius=6, border_top_right_radius=6)
                pygame.draw.rect(surf, INK, door, 1, border_top_left_radius=6, border_top_right_radius=6)
                pygame.draw.line(surf, SUGAR_WHITE, (int(mx), int(my - 28)), (int(mx), int(my - 20)), 2)
                pygame.draw.line(surf, SUGAR_WHITE, (int(mx - 3), int(my - 25)), (int(mx + 3), int(my - 25)), 2)
                for cx_off in (-13, 13):
                    pygame.draw.circle(surf, MARIGOLD, (int(mx + cx_off), int(my + 9)), 2)
                    pygame.draw.circle(surf, YELLOW, (int(mx + cx_off), int(my + 8)), 1)
            elif kind == "fountain":
                fx, fy = tile_to_px(item["x"], item["y"])
                pygame.draw.circle(surf, (192, 174, 152), (int(fx), int(fy)), 20)
                pygame.draw.circle(surf, INK, (int(fx), int(fy)), 20, 2)
                pygame.draw.circle(surf, TURQUOISE, (int(fx), int(fy)), 14)
                pygame.draw.circle(surf, (148, 232, 242), (int(fx), int(fy)), 9)
                pygame.draw.circle(surf, SUGAR_WHITE, (int(fx), int(fy)), 4)
                pygame.draw.circle(surf, INK, (int(fx), int(fy)), 4, 1)
                for a in (0.4, 2.0, 3.6, 5.1):
                    pygame.draw.circle(surf, MARIGOLD, (int(fx + math.cos(a) * 17), int(fy + math.sin(a) * 17)), 2)
            elif kind == "jungle_bush":
                jx, jy = tile_to_px(item["x"], item["y"])
                for dx, dy, r, col in (
                    (-9, 3, 11, (34, 96, 72)),
                    (9, 3, 11, (34, 96, 72)),
                    (0, -4, 13, (46, 126, 86)),
                ):
                    pygame.draw.circle(surf, col, (int(jx + dx), int(jy + dy)), r)
                    pygame.draw.circle(surf, INK, (int(jx + dx), int(jy + dy)), r, 2)
                pygame.draw.circle(surf, MARIGOLD, (int(jx - 5), int(jy - 4)), 2)
                pygame.draw.circle(surf, MAGENTA, (int(jx + 6), int(jy - 2)), 2)
            elif kind == "house":
                hx, hy = tile_to_px(item["x"], item["y"])
                col = tuple(item.get("col", (142, 76, 158)))
                rcol = tuple(item.get("roof", MARIGOLD))
                pygame.draw.rect(surf, col, (int(hx - 18), int(hy - 12), 36, 24), border_radius=3)
                pygame.draw.rect(surf, INK, (int(hx - 18), int(hy - 12), 36, 24), 2, border_radius=3)
                pygame.draw.polygon(surf, rcol, [(hx - 21, hy - 12), (hx, hy - 26), (hx + 21, hy - 12)])
                pygame.draw.polygon(surf, INK, [(hx - 21, hy - 12), (hx, hy - 26), (hx + 21, hy - 12)], 2)
                pygame.draw.rect(surf, (48, 32, 38), (int(hx - 4), int(hy + 1), 8, 11), border_top_left_radius=3, border_top_right_radius=3)
                pygame.draw.rect(surf, YELLOW, (int(hx + 7), int(hy - 6), 6, 6))
                pygame.draw.rect(surf, INK, (int(hx + 7), int(hy - 6), 6, 6), 1)
            elif kind == "spooky_tree":
                tx, ty = tile_to_px(item["x"], item["y"])
                pygame.draw.rect(surf, (58, 42, 46), (int(tx - 4), int(ty - 6), 8, 22))
                pygame.draw.line(surf, (58, 42, 46), (int(tx), int(ty - 2)), (int(tx - 11), int(ty - 11)), 3)
                pygame.draw.line(surf, (58, 42, 46), (int(tx), int(ty - 4)), (int(tx + 11), int(ty - 12)), 3)
                for dx, dy, r in ((-9, -13, 12), (9, -13, 12), (0, -19, 15)):
                    pygame.draw.circle(surf, (52, 40, 68), (int(tx + dx), int(ty + dy)), r)
                    pygame.draw.circle(surf, INK, (int(tx + dx), int(ty + dy)), r, 2)
                # Hanging lantern
                pygame.draw.line(surf, INK, (int(tx + 11), int(ty - 8)), (int(tx + 11), int(ty - 2)), 1)
                pygame.draw.circle(surf, MARIGOLD, (int(tx + 11), int(ty - 1)), 3)
                pygame.draw.circle(surf, YELLOW, (int(tx + 11), int(ty - 1)), 1)
            elif kind == "prop":
                c, r = int(item["col"]), int(item["row"])
                if (c, r) not in occupied:
                    px, py = tile_to_px(c + 0.5, r + 0.5)
                    spr = self.sprites.get(item["name"], 0, int(item.get("sz", 36)), int(item.get("sz", 36)))
                    surf.blit(spr, (px - spr.get_width() // 2, py - spr.get_height() // 2 - 4))

    def _draw_hazards(self, canvas: pygame.Surface, battle: Battle, frame: int) -> None:
        if not battle.hazards:
            return
        pulse = 0.5 + 0.5 * math.sin(battle.time_elapsed * 4.0)
        for h in battle.hazards:
            k = h["kind"]
            if k == "quicksand":
                for tc, tr in h["tiles"]:
                    qx, qy = tile_to_px(tc + 0.5, tr + 0.5)
                    pygame.draw.ellipse(canvas, (186, 144, 84), (int(qx - 22), int(qy - 14), 44, 28))
                    pygame.draw.ellipse(canvas, (132, 96, 48), (int(qx - 14), int(qy - 8), 28, 16), 2)
            elif k == "marigold_bridge":
                for tc, tr in h["tiles"]:
                    mx, my = tile_to_px(tc + 0.5, tr + 0.5)
                    s = pygame.Surface((48, 48), pygame.SRCALPHA)
                    pygame.draw.rect(s, (*MARIGOLD, 75), (2, 2, 44, 44), border_radius=8)
                    pygame.draw.rect(s, (*YELLOW, 180), (2, 2, 44, 44), 2, border_radius=8)
                    canvas.blit(s, (int(mx - 24), int(my - 24)))
            elif k == "spirit_portal":
                for xy, col in ((h["enter_xy"], TURQUOISE), (h["exit_xy"], PURPLE)):
                    px, py = tile_to_px(xy[0], xy[1])
                    r = int(16 + pulse * 4)
                    pygame.draw.circle(canvas, col, (int(px), int(py)), r, 3)
                    pygame.draw.circle(canvas, SUGAR_WHITE, (int(px), int(py)), max(5, r - 8), 2)
            elif k == "restless_graves":
                for g in h["graves"]:
                    gx, gy = tile_to_px(g["x"], g["y"])
                    col = MAGENTA if g["warn"] > 0.0 else (112, 102, 124)
                    pygame.draw.rect(canvas, col, (int(gx - 10), int(gy - 14), 20, 18), border_top_left_radius=8, border_top_right_radius=8)
                    pygame.draw.rect(canvas, INK, (int(gx - 10), int(gy - 14), 20, 18), 2, border_top_left_radius=8, border_top_right_radius=8)
            elif k == "blessed_pad":
                for sidx in h["pads"]:
                    if 0 <= sidx < len(battle.spots):
                        sc, sr = battle.spots[sidx]
                        bx, by = tile_to_px(sc + 0.5, sr + 0.5)
                        pygame.draw.circle(canvas, YELLOW, (int(bx), int(by)), int(24 + pulse * 3), 2)
            elif k == "dust_storm" and (h["active"] or h["warning"]):
                alpha = 55 if h["active"] else 25
                ov = pygame.Surface((CANVAS_W, GATE_Y - BOARD_Y), pygame.SRCALPHA)
                ov.fill((214, 174, 108, alpha))
                canvas.blit(ov, (0, BOARD_Y))
            elif k == "marigold_breeze" and (h["active"] or h["warning"]):
                alpha = 45 if h["active"] else 20
                ov = pygame.Surface((CANVAS_W, GATE_Y - BOARD_Y), pygame.SRCALPHA)
                ov.fill((246, 168, 42, alpha))
                canvas.blit(ov, (0, BOARD_Y))
            elif k == "rubble_pad":
                for sidx in h["spots"]:
                    if 0 <= sidx < len(battle.spots):
                        sc, sr = battle.spots[sidx]
                        rx, ry = tile_to_px(sc + 0.5, sr + 0.5)
                        pygame.draw.circle(canvas, (118, 108, 98), (int(rx - 6), int(ry + 2)), 11)
                        pygame.draw.circle(canvas, (138, 128, 116), (int(rx + 6), int(ry + 3)), 10)
                        pygame.draw.circle(canvas, (104, 96, 88), (int(rx), int(ry - 6)), 10)
                        pygame.draw.circle(canvas, INK, (int(rx), int(ry - 6)), 10, 2)
                        tag = self.font_xs.render(f"{h['cost']}g", True, YELLOW)
                        pill_r = pygame.Rect(int(rx - 16), int(ry + 10), 32, 15)
                        pygame.draw.rect(canvas, INK, pill_r, border_radius=5)
                        blit_text_centered(canvas, tag, pill_r.centerx, pill_r.centery)
            elif k == "map_trap":
                tx, ty = tile_to_px(h["pos"][0], h["pos"][1])
                ready = h["cd_left"] <= 0.0
                col = MARIGOLD if h["style"] == "gong" else MAGENTA
                pygame.draw.circle(canvas, col if ready else (90, 84, 80), (int(tx), int(ty)), 18)
                pygame.draw.circle(canvas, YELLOW if ready else INK, (int(tx), int(ty)), 18, 3)
                lbl = "TAP!" if ready else f"{int(math.ceil(h['cd_left']))}s"
                ts = self.font_xs.render(lbl, True, INK if ready else SUGAR_WHITE)
                blit_text_centered(canvas, ts, tx, ty)
            elif k == "aztec_calendar":
                cx, cy = tile_to_px(h["pos"][0], h["pos"][1])
                ph = h["phase"]
                pcol = YELLOW if ph == "sun" else (PURPLE if ph == "obsidian" else TEAL)
                pygame.draw.circle(canvas, (92, 86, 74), (int(cx), int(cy)), 24)
                pygame.draw.circle(canvas, pcol, (int(cx), int(cy)), 18, 4)
                pygame.draw.circle(canvas, INK, (int(cx), int(cy)), 24, 2)
                ts = self.font_xs.render(ph.upper()[:3], True, SUGAR_WHITE)
                blit_text_centered(canvas, ts, cx, cy)
            elif k == "colosseum_bull" and h.get("active_t", 0.0) > 0.0:
                bx, by = tile_to_px(h["bx"], h["by"])
                bull = self.sprites.get("icon_bull", frame, 44, 44)
                canvas.blit(bull, (bx - 22, by - 26))

    def _draw_tower(self, canvas: pygame.Surface, battle: Battle, t, frame: int) -> None:
        px, py = tile_to_px(t.x, t.y)
        anchor_y = py + 20

        # KR-style Construction Scaffolding & Dust for first 0.42s of build_anim
        if t.build_anim > 0.18:
            # Wooden scaffolding planks + bouncing dust puffs
            pygame.draw.rect(canvas, (150, 108, 66), (int(px - 18), int(py - 20), 36, 36), 3)
            pygame.draw.line(canvas, (130, 90, 54), (int(px - 16), int(py + 14)), (int(px + 16), int(py - 18)), 3)
            pygame.draw.line(canvas, (130, 90, 54), (int(px + 16), int(py + 14)), (int(px - 16), int(py - 18)), 3)
            puff = int(8 + 6 * math.sin(t.build_anim * 18.0))
            pygame.draw.circle(canvas, (230, 212, 182), (int(px - 10), int(py + 10)), puff)
            pygame.draw.circle(canvas, (230, 212, 182), (int(px + 10), int(py + 10)), puff)
            pygame.draw.circle(canvas, INK, (int(px - 10), int(py + 10)), puff, 1)
            pygame.draw.circle(canvas, INK, (int(px + 10), int(py + 10)), puff, 1)
        else:
            key = f"{t.ttype}_{t.spec if t.spec else t.tier}"
            spr = self.sprites.get(key, frame, 58, 72)
            if t.build_anim > 0.0:
                bounce = 1.0 + 0.18 * math.sin((t.build_anim / 0.18) * math.pi)
                w = max(10, int(58 * bounce))
                h = max(10, int(72 * bounce))
                spr = pygame.transform.smoothscale(spr, (w, h))
                canvas.blit(spr, (px - w * 0.5, anchor_y - h))
            else:
                canvas.blit(spr, (px - 29, anchor_y - 72))

        # Skill rank dots beneath specialized tower base (Bronze/Silver/Gold)
        if t.spec:
            rank_cols = [(140, 118, 96), (196, 128, 68), (218, 224, 232), YELLOW]
            for si in range(2):
                r = t.skill_ranks[si]
                dot_x = int(px - 7 + si * 14)
                dot_y = int(py + 21)
                pygame.draw.circle(canvas, rank_cols[r], (dot_x, dot_y), 4)
                pygame.draw.circle(canvas, INK, (dot_x, dot_y), 4, 1)

        # Buried under sand mound (Boss 1 Tremor)
        if t.buried_layers > 0:
            mound = self.sprites.get("sand_mound", frame, 54, 48)
            canvas.blit(mound, (px - 27, py - 18))
            tag = self.font_xs.render(f"TAP x{t.buried_layers}", True, SUGAR_WHITE)
            pill_r = pygame.Rect(int(px - 24), int(py + 12), 48, 16)
            pygame.draw.rect(canvas, INK, pill_r, border_radius=6)
            pygame.draw.rect(canvas, MARIGOLD, pill_r, 1, border_radius=6)
            blit_text_centered(canvas, tag, pill_r.centerx, pill_r.centery)

        # Hexed chains (Boss 2 Serenata Maldita)
        if t.hex_timer > 0.0:
            pygame.draw.circle(canvas, PURPLE, (int(px), int(py)), 26, 3)
            pygame.draw.line(canvas, PURPLE, (int(px - 20), int(py - 16)), (int(px + 20), int(py + 12)), 3)
            pygame.draw.line(canvas, PURPLE, (int(px + 20), int(py - 16)), (int(px - 20), int(py + 12)), 3)

        # Spooked (Haunting) / Silenced (Book of Names) badges
        if t.spooked_timer > 0.0 or t.spook_warn > 0.0:
            col = TURQUOISE if t.spooked_timer > 0.0 else YELLOW
            pygame.draw.circle(canvas, col, (int(px), int(py)), 27, 2)
            tag = self.font_xs.render("CALM!", True, SUGAR_WHITE)
            pill_r = pygame.Rect(int(px - 22), int(py - 36), 44, 15)
            pygame.draw.rect(canvas, INK, pill_r, border_radius=5)
            pygame.draw.rect(canvas, col, pill_r, 1, border_radius=5)
            blit_text_centered(canvas, tag, pill_r.centerx, pill_r.centery)
        if t.silenced_timer > 0.0:
            pygame.draw.circle(canvas, MAGENTA, (int(px), int(py)), 29, 2)
            tag = self.font_xs.render("CLEANSE", True, SUGAR_WHITE)
            pill_r = pygame.Rect(int(px - 26), int(py + 12), 52, 15)
            pygame.draw.rect(canvas, INK, pill_r, border_radius=5)
            pygame.draw.rect(canvas, MAGENTA, pill_r, 1, border_radius=5)
            blit_text_centered(canvas, tag, pill_r.centerx, pill_r.centery)

        # Soul Contract mark (Boss 2)
        if battle.contract_spot == t.spot_idx:
            seal = self.sprites.get("contract_seal", frame, 36, 36)
            canvas.blit(seal, (px - 18, py - 56))
            ct = self.font_xs.render(f"{max(0.0, battle.contract_timer):.1f}s", True, YELLOW)
            pill_r = pygame.Rect(int(px - 16), int(py - 70), 32, 14)
            pygame.draw.rect(canvas, INK, pill_r, border_radius=5)
            blit_text_centered(canvas, ct, pill_r.centerx, pill_r.centery)

    def _draw_soldier(self, canvas: pygame.Surface, s, frame: int) -> None:
        px, py = tile_to_px(s.x, s.y)
        sz = 40 if s.kind in ("alebrije", "ancestor") else 32
        spr = self.sprites.get(f"soldier_{s.kind}", frame, sz, sz)
        canvas.blit(spr, (px - sz * 0.5, py - sz * 0.65))
        # Tiny HP bar
        bw = 22
        bx = int(px - bw * 0.5)
        by = int(py - sz * 0.72)
        pygame.draw.rect(canvas, INK, (bx - 1, by - 1, bw + 2, 5))
        fill = max(1, int(bw * max(0.0, min(1.0, s.hp / max(1.0, s.max_hp)))))
        pygame.draw.rect(canvas, TEAL if s.is_summon else (82, 206, 108), (bx, by, fill, 3))
        if s.stun_timer > 0.0:
            pygame.draw.circle(canvas, YELLOW, (int(px - 5), by - 4), 2)
            pygame.draw.circle(canvas, YELLOW, (int(px + 5), by - 4), 2)

    def _draw_resist_badges(self, canvas: pygame.Surface, e, x_start: float, cy: float) -> None:
        """Draw crisp tiny Armor shield and Magic Resist crystal badges next to enemies."""
        eff_arm = e.effective_armor()
        mr = float(e.mr)
        bx = int(x_start)
        y = int(cy)
        if eff_arm >= 0.25:
            sh_col = (242, 162, 76) if e.shred > 0.0 else (196, 206, 222)
            pts = [(bx - 4, y - 4), (bx + 4, y - 4), (bx + 4, y), (bx, y + 5), (bx - 4, y)]
            pygame.draw.polygon(canvas, sh_col, pts)
            pygame.draw.polygon(canvas, INK, pts, 1)
            bx += 10
        if mr >= 0.25:
            pts = [(bx, y - 5), (bx + 4, y), (bx, y + 5), (bx - 4, y)]
            pygame.draw.polygon(canvas, (108, 218, 240), pts)
            pygame.draw.polygon(canvas, INK, pts, 1)
            pygame.draw.circle(canvas, SUGAR_WHITE, (bx, y - 1), 1)

    def _draw_enemy(self, canvas: pygame.Surface, e, frame: int) -> None:
        px, py = tile_to_px(e.x, e.y)

        if e.is_boss:
            if e.kind == "xolo_gusano":
                if e.buried:
                    spr = self.sprites.get("boss_xolo_gusano_buried", frame, 86, 86)
                    canvas.blit(spr, (px - 43, py - 43))
                    return
                key = "boss_xolo_gusano_p2" if e.phase == 2 else "boss_xolo_gusano"
                spr = self.sprites.get(key, frame, 124, 124)
                canvas.blit(spr, (px - 62, py - 74))
            elif e.kind == "charro_negro":
                key = "boss_charro_negro_foot" if e.phase == 2 else "boss_charro_negro"
                sz = 112 if e.phase == 2 else 124
                spr = self.sprites.get(key, frame, sz, sz)
                if e.phase == 2 and e.caballo_id is not None and e.invuln_timer <= 0:
                    pygame.draw.circle(canvas, PURPLE, (int(px), int(py - 12)), 44, 3)
                canvas.blit(spr, (px - sz * 0.5, py - sz * 0.62))
            elif e.kind == "mictlantecuhtli":
                key = "boss_mictlantecuhtli_p3" if e.phase == 2 else "boss_mictlantecuhtli"
                spr = self.sprites.get(key, frame, 124, 124)
                canvas.blit(spr, (px - 62, py - 74))
            elif e.kind == "reina_catrina":
                key = "boss_reina_catrina_p2" if e.phase == 2 else "boss_reina_catrina"
                spr = self.sprites.get(key, frame, 124, 124)
                canvas.blit(spr, (px - 62, py - 74))
            if e.stun_timer > 0.0:
                pygame.draw.circle(canvas, YELLOW, (int(px - 14), int(py - 72)), 4)
                pygame.draw.circle(canvas, YELLOW, (int(px + 14), int(py - 72)), 4)
            self._draw_resist_badges(canvas, e, px + 36, py - 58)
            return

        # Calaca Debtor bone pile while reviving
        if e.revive_pending:
            pygame.draw.ellipse(canvas, SUGAR_WHITE, (int(px - 10), int(py - 5), 20, 10))
            pygame.draw.ellipse(canvas, PURPLE, (int(px - 10), int(py - 5), 20, 10), 2)
            return

        sz = int(ENEMIES[e.kind]["size"])
        key = "nahual_beast" if (e.kind == "nahual" and e.nahual_transformed) else e.kind
        spr = self.sprites.get(key, frame, sz, sz)

        draw_y = py
        if e.flying_effective:
            pygame.draw.ellipse(canvas, (26, 20, 22), (int(px - 10), int(py + 2), 20, 8), 1)
            draw_y -= 14

        if e.cloak_timer > 0.0:
            spr = spr.copy()
            spr.set_alpha(105)

        canvas.blit(spr, (px - sz * 0.5, draw_y - sz * 0.6))

        # Status rings
        if e.slow_timer > 0.0:
            pygame.draw.ellipse(canvas, TURQUOISE, (int(px - sz * 0.35), int(draw_y + 2), int(sz * 0.7), 8), 2)
        if e.root_timer > 0.0:
            pygame.draw.rect(canvas, MAGENTA, (int(px - 10), int(draw_y - 4), 20, 10), 2)
        if e.stun_timer > 0.0:
            pygame.draw.circle(canvas, YELLOW, (int(px - 6), int(draw_y - sz * 0.68)), 3)
            pygame.draw.circle(canvas, YELLOW, (int(px + 6), int(draw_y - sz * 0.68)), 3)

        # Always visible crisp HP bar
        bw = max(20, sz - 6)
        bx = int(px - bw * 0.5)
        by = int(draw_y - sz * 0.68)
        pygame.draw.rect(canvas, INK, (bx - 1, by - 1, bw + 2, 5))
        ratio = max(0.0, min(1.0, e.hp / max(1.0, e.max_hp)))
        pygame.draw.rect(canvas, (226, 68, 58), (bx, by, max(1, int(bw * ratio)), 3))
        self._draw_resist_badges(canvas, e, bx + bw + 6, by + 1)

    def _path_entrance_button_pos(self, wp0: tuple[int, int]) -> tuple[float, float]:
        if wp0[1] == -1:
            ex = (wp0[0] + 0.5) * TILE
            offset_x = 38.0 if ex < CANVAS_W - 90 else -38.0
            return (max(34.0, min(CANVAS_W - 34.0, ex + offset_x)), 124.0)
        if wp0[0] == -1:
            return (28.0, max(176.0, min(660.0, BOARD_Y + (wp0[1] + 0.5) * TILE - 34.0)))
        return (CANVAS_W - 28.0, max(176.0, min(660.0, BOARD_Y + (wp0[1] + 0.5) * TILE - 34.0)))

    def wave_call_button_entries(self, battle: Battle) -> list[tuple[int, float, float]]:
        """Compute (path_idx, x, y) for every unique active spawn entrance in the upcoming wave."""
        paths = battle.level_def["paths"]
        waves = battle.waves
        if 0 <= battle.wave_idx < len(waves):
            path_indices = sorted({int(grp[3]) % len(paths) for grp in waves[battle.wave_idx]})
        else:
            path_indices = []
        if not path_indices:
            path_indices = [0]

        entries: list[tuple[int, float, float]] = []
        seen: set[tuple[int, int]] = set()
        for pidx in path_indices:
            pos = self._path_entrance_button_pos(paths[pidx][0])
            key = (round(pos[0]), round(pos[1]))
            if key not in seen:
                seen.add(key)
                entries.append((pidx, pos[0], pos[1]))
        return entries

    def wave_call_button_positions(self, battle: Battle) -> list[tuple[float, float]]:
        """Compute screen positions for every unique active spawn entrance in the upcoming wave."""
        return [(wx, wy) for _, wx, wy in self.wave_call_button_entries(battle)]

    def wave_call_button_pos(self, battle: Battle) -> tuple[float, float]:
        """Compute clear screen position of the primary floating Skull early-wave call button."""
        return self.wave_call_button_positions(battle)[0]

    def draw_wave_skull_button(self, canvas: pygame.Surface, battle: Battle, frame: int) -> None:
        if not battle.can_call_wave():
            return

        positions = self.wave_call_button_positions(battle)
        pulse = 0.5 + 0.5 * math.sin(self.anim_time * 5.2)
        scale = 0.94 + 0.22 * pulse
        r = max(17, int(round(20 * scale)))
        s_sz = max(24, int(round(29 * scale)))
        base_skull = self.sprites.get("icon_skull", frame, 36, 36)
        skull = pygame.transform.smoothscale(base_skull, (s_sz, s_sz))

        ring_phase_1 = (self.anim_time * 1.15) % 1.0
        ring_phase_2 = (self.anim_time * 1.15 + 0.5) % 1.0
        ring_cols = (YELLOW, MARIGOLD) if battle.state == "pre" else (YELLOW, TURQUOISE)
        fill_col = MARIGOLD if battle.state == "pre" else PURPLE

        for wx, wy in positions:
            # Double expanding pulsing rings
            ring_surf = pygame.Surface((96, 96), pygame.SRCALPHA)
            for p_idx, phase in enumerate((ring_phase_1, ring_phase_2)):
                ring_r = int(r + 2 + phase * 20)
                alpha = max(0, min(255, int(215 * ((1.0 - phase) ** 1.3))))
                if alpha > 4:
                    pygame.draw.circle(ring_surf, (*ring_cols[p_idx], alpha), (48, 48), ring_r, 3 if phase < 0.5 else 2)
            canvas.blit(ring_surf, (int(wx - 48), int(wy - 48)))

            pygame.draw.circle(canvas, ring_cols[0], (int(wx), int(wy)), r + 4, 2)
            pygame.draw.circle(canvas, INK, (int(wx), int(wy)), r + 2)
            pygame.draw.circle(canvas, fill_col, (int(wx), int(wy)), r)
            if battle.state == "running" and battle.wave_countdown > 0.0:
                frac = max(0.0, min(1.0, battle.wave_countdown / WAVE_COUNTDOWN))
                rect = pygame.Rect(int(wx - r), int(wy - r), r * 2, r * 2)
                pygame.draw.arc(canvas, YELLOW, rect, math.pi / 2, math.pi / 2 + frac * math.tau, 4)
            canvas.blit(skull, (int(wx - s_sz // 2), int(wy - s_sz // 2)))
