"""Biome 3 (City of the Dead) enemy, boss and helper sprites - procedural hand-drawn SVG."""

from __future__ import annotations

import math
import random
from typing import Callable

from art_core import (
    sketch_calavera_skull,
    sketch_eyes,
    sketch_line,
    sketch_marigold,
    sketch_shape,
    wobbly_ellipse_pts,
    wobbly_poly_pts,
    wobbly_rect_pts,
    wrap_svg,
)
from art_enemies import _glow_halo, _ground_shadow, _night_shape
from settings import (
    INK_HEX,
    MAGENTA_HEX,
    MARIGOLD_HEX,
    PURPLE_HEX,
    SUGAR_WHITE_HEX,
    TEAL_HEX,
    TURQUOISE_HEX,
    YELLOW_HEX,
)

_BONE = "#efe6d2"
_OBS = "#1b1830"
_RUST = "#9a5b34"
_INDIGO = "#2c3566"


def svg_alebrije(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3101 + f)
    bob = -1.0 if f else 1.0
    lg = 2.0 if f else -2.0
    parts = [_ground_shadow(24, 42, 15, 4, rng, "#171a35")]
    # four striding legs
    for lx, d in ((14, lg), (19, -lg), (30, lg), (35, -lg)):
        parts.append(sketch_line(lx, 31, lx + d, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=3.2, wobble=0.2))
        parts.append(sketch_line(lx, 31, lx + d, 41, rng, stroke=MAGENTA_HEX, stroke_w=1.6, wobble=0.2))
    # curling tail
    tail = wobbly_poly_pts([(11, 25 + bob), (4, 19), (3, 11 - bob), (8, 14), (8, 20), (13, 22)], rng, 2, 0.5)
    parts.append(_night_shape(tail, rng, fill=TURQUOISE_HEX, contour=SUGAR_WHITE_HEX, glow=None, stroke_w=1.6))
    # body, painted with dots and stripes
    body = wobbly_ellipse_pts(24, 27 + bob, 14, 8.5, rng, 18, 0.7)
    parts.append(_night_shape(body, rng, fill=MARIGOLD_HEX, contour=SUGAR_WHITE_HEX, glow=MAGENTA_HEX, stroke_w=2.0))
    for sx, col in ((17, MAGENTA_HEX), (23, TURQUOISE_HEX), (29, PURPLE_HEX)):
        parts.append(sketch_line(sx, 21 + bob, sx - 1, 32 + bob, rng, stroke=col, stroke_w=2.4, wobble=0.3))
    for dx, dy in ((20, 29), (26, 25), (31, 30)):
        parts.append(f'<circle cx="{dx}" cy="{dy + bob:.1f}" r="1.5" fill="{YELLOW_HEX}"/>')
    # head with horns and wings
    wing = wobbly_poly_pts([(22, 22 + bob), (15, 9 + bob), (25, 14 + bob), (30, 8 + bob), (30, 21 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(wing, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.5, fill_opacity=0.9))
    head = wobbly_ellipse_pts(37, 20 + bob, 6.8, 6, rng, 14, 0.5)
    parts.append(_night_shape(head, rng, fill=TEAL_HEX, contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_poly_pts([(34, 15 + bob), (33, 8 + bob), (37, 13 + bob)], rng, 1, 0.2), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    parts.append(sketch_shape(wobbly_poly_pts([(39, 14 + bob), (42, 8 + bob), (42, 15 + bob)], rng, 1, 0.2), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    parts.append(sketch_eyes(37.5, 19 + bob, 4.2, 1.4, rng, angry=True, glow=YELLOW_HEX))
    parts.append(sketch_line(40, 24 + bob, 44, 23 + bob, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.5, wobble=0.1))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_conquistador_skel(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3102 + f)
    bob = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 43, 13, 3.8, rng, "#171a35")]
    parts.append(sketch_line(19, 33, 18, 42, rng, stroke=_BONE, stroke_w=3.0, wobble=0.2))
    parts.append(sketch_line(29, 33, 30, 42, rng, stroke=_BONE, stroke_w=3.0, wobble=0.2))
    # rusted breastplate
    plate = wobbly_poly_pts([(14, 34 + bob), (34, 34 + bob), (36, 21 + bob), (12, 21 + bob)], rng, 3, 0.5)
    parts.append(_night_shape(plate, rng, fill=_RUST, contour="#d8b98a", glow=None, stroke_w=2.0))
    parts.append(sketch_line(24, 22 + bob, 24, 34 + bob, rng, stroke="#d8b98a", stroke_w=1.4, wobble=0.2))
    parts.append(sketch_line(15, 28 + bob, 33, 28 + bob, rng, stroke="#6a3b22", stroke_w=1.4, wobble=0.2))
    # kite shield (left) + broadsword (right)
    shield = wobbly_poly_pts([(4, 22 + bob), (13, 22 + bob), (13, 33 + bob), (8.5, 39 + bob), (4, 33 + bob)], rng, 2, 0.4)
    parts.append(_night_shape(shield, rng, fill=PURPLE_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.6))
    parts.append(f'<circle cx="8.5" cy="{28 + bob:.1f}" r="2" fill="{MARIGOLD_HEX}"/>')
    parts.append(sketch_line(38, 28 + bob, 43, 10 + bob, rng, stroke="#cfd8e2", stroke_w=2.8, wobble=0.2))
    parts.append(sketch_line(36, 27 + bob, 41, 29 + bob, rng, stroke=YELLOW_HEX, stroke_w=2.0, wobble=0.1))
    # skull under morion helmet
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, _BONE, TEAL_HEX, glow_eyes=TURQUOISE_HEX))
    helm = wobbly_poly_pts([(14, 13 + bob), (16, 6 + bob), (24, 2 + bob), (32, 6 + bob), (34, 13 + bob), (24, 10 + bob)], rng, 2, 0.4)
    parts.append(_night_shape(helm, rng, fill="#8e6a4a", contour="#d8b98a", glow=None, stroke_w=1.8))
    parts.append(sketch_marigold(24, 3, 2.6, rng, MAGENTA_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_xolo_spirit(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3103 + f)
    lg = 2.5 if f else -2.5
    parts = [_ground_shadow(24, 41, 13, 3.2, rng, "#171a35")]
    # tail + legs
    parts.append(sketch_line(11, 25, 4, 17 + lg * 0.4, rng, stroke=TURQUOISE_HEX, stroke_w=2.2, wobble=0.3))
    for lx, d in ((14, lg), (19, -lg), (31, lg), (36, -lg)):
        parts.append(sketch_line(lx, 29, lx + d, 40, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.4, wobble=0.2))
    body = wobbly_poly_pts([(10, 28), (13, 21), (28, 20), (36, 23), (36, 30), (14, 31)], rng, 3, 0.6)
    parts.append(_night_shape(body, rng, fill="#2a8aa0", contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=1.9, fill_opacity=0.82))
    for rx in (17, 21, 25, 29):  # ribs
        parts.append(sketch_line(rx, 22, rx - 1, 29, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.1, wobble=0.1))
    head = wobbly_poly_pts([(33, 19), (38, 12), (41, 9), (42, 14), (45, 21), (36, 25)], rng, 2, 0.4)
    parts.append(_night_shape(head, rng, fill=_BONE, contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=1.7))
    parts.append(sketch_shape(wobbly_poly_pts([(34, 14), (33, 5), (38, 11)], rng, 1, 0.2), rng, fill=_BONE, stroke=TURQUOISE_HEX, stroke_w=1.3, double_ink=False))
    parts.append(f'<circle cx="39" cy="15" r="1.8" fill="{MAGENTA_HEX}"/><circle cx="39" cy="15" r="0.7" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_marigold(30, 17, 2.7, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_cempasuchil_wraith(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3104 + f)
    sway = 1.6 if f else -1.6
    parts = [_ground_shadow(24, 43, 10, 3, rng, "#171a35")]
    parts.append(f'<ellipse cx="24" cy="26" rx="19" ry="19" fill="{MARIGOLD_HEX}" fill-opacity="0.16"/>')
    # petal skirt
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8)
        px, py = 24 + math.cos(a) * 13 + sway * (i % 2), 28 + math.sin(a) * 13
        parts.append(sketch_marigold(px, py, 4.6, rng, MARIGOLD_HEX if i % 2 else "#ffb02e", stroke=SUGAR_WHITE_HEX))
    gown = wobbly_poly_pts([(14, 36), (17, 20), (31, 20), (34, 36), (28, 33 + sway * 0.3), (24, 38), (20, 33 - sway * 0.3)], rng, 2, 0.6)
    parts.append(_night_shape(gown, rng, fill="#d9791a", contour=YELLOW_HEX, glow=MARIGOLD_HEX, stroke_w=1.8, fill_opacity=0.88))
    # arms of petals
    parts.append(sketch_line(18, 24, 8, 20 + sway, rng, stroke=YELLOW_HEX, stroke_w=2.4, wobble=0.4))
    parts.append(sketch_line(30, 24, 40, 20 - sway, rng, stroke=YELLOW_HEX, stroke_w=2.4, wobble=0.4))
    parts.append(sketch_marigold(8, 20 + sway, 3.3, rng, MAGENTA_HEX, stroke=SUGAR_WHITE_HEX))
    parts.append(sketch_marigold(40, 20 - sway, 3.3, rng, MAGENTA_HEX, stroke=SUGAR_WHITE_HEX))
    parts.append(sketch_calavera_skull(24, 14, 1.0, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX, glow_eyes=TURQUOISE_HEX))
    parts.append(sketch_marigold(24, 5, 3.0, rng, YELLOW_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_jaguar_calaca(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3105 + f)
    lg = 3.0 if f else -3.0
    bob = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 42, 18, 4.2, rng, "#171a35")]
    # tail
    parts.append(sketch_line(7, 26 + bob, 2, 18 - lg * 0.3, rng, stroke="#d99626", stroke_w=3.2, wobble=0.3))
    for lx, d in ((12, lg), (18, -lg), (32, lg), (38, -lg)):
        parts.append(sketch_line(lx, 30, lx + d, 41, rng, stroke=_BONE, stroke_w=3.4, wobble=0.2))
        parts.append(sketch_line(lx, 30, lx + d, 41, rng, stroke=INK_HEX, stroke_w=1.1, wobble=0.1))
    body = wobbly_ellipse_pts(24, 26 + bob, 17, 8, rng, 20, 0.7)
    parts.append(_night_shape(body, rng, fill="#d99626", contour=SUGAR_WHITE_HEX, glow=YELLOW_HEX, stroke_w=2.0))
    # exposed ribs + obsidian spots
    for rx in (15, 20, 25, 30):
        parts.append(sketch_line(rx, 22 + bob, rx - 1, 30 + bob, rng, stroke=_BONE, stroke_w=1.5, wobble=0.15))
    for sx, sy in ((12, 24), (18, 29), (27, 21), (33, 28), (22, 25)):
        parts.append(f'<circle cx="{sx}" cy="{sy + bob:.1f}" r="1.5" fill="{_OBS}"/>')
    # gold collar + skull head
    parts.append(sketch_line(32, 19 + bob, 35, 31 + bob, rng, stroke=YELLOW_HEX, stroke_w=3.0, wobble=0.2))
    head = wobbly_poly_pts([(34, 20 + bob), (36, 11 + bob), (41, 11 + bob), (46, 17 + bob), (45, 25 + bob), (36, 27 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(head, rng, fill=_BONE, contour="#d99626", glow=MARIGOLD_HEX, stroke_w=1.9))
    parts.append(sketch_shape(wobbly_poly_pts([(35, 13 + bob), (34, 7 + bob), (39, 11 + bob)], rng, 1, 0.2), rng, fill="#d99626", stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    parts.append(f'<circle cx="40" cy="{17 + bob:.1f}" r="2.1" fill="{_OBS}" stroke="{MAGENTA_HEX}" stroke-width="1"/>')
    parts.append(sketch_line(40, 24 + bob, 46, 24 + bob, rng, stroke=_OBS, stroke_w=1.4, wobble=0.1))
    for tx in (41, 43, 45):
        parts.append(sketch_line(tx, 24 + bob, tx, 26.5 + bob, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.1, wobble=0.0))
    return wrap_svg("\n".join(parts), 48, 48)


# ---------------------------------------------------------------------------
# Boss: Mictlantecuhtli, Lord of Mictlan (128x128)
# ---------------------------------------------------------------------------

def _mict_body(rng: random.Random, phase: int, f: int) -> str:
    sway = 2.0 if f else -2.0
    glow = {1: TURQUOISE_HEX, 2: PURPLE_HEX, 3: MAGENTA_HEX}[phase]
    parts = [_ground_shadow(64, 118, 40, 9, rng, "#10122a")]
    # spectral aura
    aura = wobbly_ellipse_pts(64, 66, 52, 50, rng, 26, 2.0)
    parts.append(_glow_halo(aura, rng, glow_col=glow, stroke_w=4.8, opacity=0.40))
    parts.append(f'<ellipse cx="64" cy="66" rx="48" ry="46" fill="{glow}" fill-opacity="0.12"/>')
    # tattered obsidian-indigo robe
    robe = wobbly_poly_pts([(30, 112 + sway * 0.3), (38, 58), (90, 58), (98, 112 - sway * 0.3), (84, 106), (74, 114), (62, 106), (50, 114), (40, 106)], rng, 3, 1.3)
    parts.append(_night_shape(robe, rng, fill="#1a1838", contour=YELLOW_HEX, glow=glow, stroke_w=2.4))
    # cape of petals on the shoulders
    cape = wobbly_poly_pts([(32, 62), (44, 50), (84, 50), (96, 62), (84, 72), (44, 72)], rng, 3, 0.8)
    parts.append(_night_shape(cape, rng, fill=MAGENTA_HEX if phase < 3 else "#e24a3b", contour=YELLOW_HEX, glow=None, stroke_w=2.2))
    for i in range(7):
        parts.append(sketch_marigold(38 + i * 8.7, 62 + (i % 2) * 3, 3.6, rng, MARIGOLD_HEX, stroke=INK_HEX))
    # exposed ribcage
    for ry in (78, 86, 94, 102):
        w = 15 - (ry - 78) * 0.25
        parts.append(sketch_line(64 - w, ry, 64 + w, ry, rng, stroke=_BONE, stroke_w=3.0, wobble=0.5))
    parts.append(sketch_line(64, 72, 64, 106, rng, stroke=_BONE, stroke_w=3.2, wobble=0.4))
    # heart of marigold fire
    parts.append(f'<circle cx="64" cy="88" r="5.5" fill="{MARIGOLD_HEX}" stroke="{INK_HEX}" stroke-width="1.4"/><circle cx="64" cy="88" r="2.6" fill="{YELLOW_HEX}"/>')
    # arms: bony forearms raised with staff
    parts.append(sketch_line(36, 70, 22, 94 + sway, rng, stroke=_BONE, stroke_w=5.0, wobble=0.6))
    parts.append(sketch_line(92, 70, 106, 94 - sway, rng, stroke=_BONE, stroke_w=5.0, wobble=0.6))
    return "\n".join(parts), glow


def _mict_head(rng: random.Random, phase: int, glow: str) -> str:
    parts = []
    # tall obsidian + gold feather crown
    for i, (dx, h) in enumerate(((-26, 22), (-15, 34), (-5, 42), (5, 42), (15, 34), (26, 22))):
        base_y = 28
        feather = wobbly_poly_pts([(64 + dx - 4, base_y), (64 + dx * 1.15, base_y - h), (64 + dx + 4, base_y)], rng, 2, 0.5)
        parts.append(_night_shape(feather, rng, fill=[ "#25203f", TEAL_HEX, "#25203f"][i % 3] if phase < 3 else [ "#3a1030", MAGENTA_HEX, "#3a1030"][i % 3], contour=YELLOW_HEX, glow=None, stroke_w=1.6))
    band = wobbly_rect_pts(40, 26, 48, 8, rng, 0.5)
    parts.append(_night_shape(band, rng, fill=YELLOW_HEX, contour=INK_HEX, glow=None, stroke_w=1.8))
    # sugar skull mask face
    parts.append(sketch_calavera_skull(64, 46, 3.5, rng, _BONE, MAGENTA_HEX, glow_eyes=glow))
    # painted mask details
    parts.append(sketch_marigold(64, 36, 3.5, rng, MARIGOLD_HEX))
    if phase >= 3:
        # mask shatters: cracks + fallen shards, burning eyes
        for (x1, y1, x2, y2) in ((60, 32, 56, 44), (56, 44, 62, 52), (70, 33, 76, 46), (76, 46, 70, 56), (64, 52, 60, 62)):
            parts.append(sketch_line(x1, y1, x2, y2, rng, stroke=INK_HEX, stroke_w=2.0, wobble=0.5))
        parts.append(f'<circle cx="56" cy="46" r="3.2" fill="{YELLOW_HEX}"/><circle cx="72" cy="46" r="3.2" fill="{YELLOW_HEX}"/>')
    return "\n".join(parts)


def svg_boss_mictlantecuhtli(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3501 + f)
    body, glow = _mict_body(rng, 1, f)
    parts = [body]
    # obsidian staff topped with sugar skull in right hand
    parts.append(sketch_line(108, 100, 108, 40, rng, stroke="#3a2f55", stroke_w=4.2, wobble=0.5))
    parts.append(sketch_calavera_skull(108, 34, 1.5, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX, glow_eyes=MARIGOLD_HEX))
    parts.append(_mict_head(rng, 1, glow))
    return wrap_svg("\n".join(parts), 128, 128)


def svg_boss_mictlantecuhtli_p2(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3502 + f)
    body, glow = _mict_body(rng, 2, f)
    parts = [body]
    # floating Book of Names with glowing runes
    hov = -2.0 if f else 2.0
    book = wobbly_poly_pts([(86, 84 + hov), (104, 78 + hov), (122, 84 + hov), (122, 104 + hov), (104, 100 + hov), (86, 104 + hov)], rng, 2, 0.6)
    parts.append(_night_shape(book, rng, fill="#e9d6a8", contour=PURPLE_HEX, glow=PURPLE_HEX, stroke_w=2.2))
    parts.append(sketch_line(104, 79 + hov, 104, 100 + hov, rng, stroke=INK_HEX, stroke_w=1.6, wobble=0.2))
    for ly in (86, 91, 96):
        parts.append(sketch_line(90, ly + hov, 101, ly - 2 + hov, rng, stroke=MAGENTA_HEX, stroke_w=1.3, wobble=0.3))
        parts.append(sketch_line(107, ly - 2 + hov, 118, ly + hov, rng, stroke=MAGENTA_HEX, stroke_w=1.3, wobble=0.3))
    for rx, ry in ((94, 66), (112, 62), (122, 72)):
        parts.append(f'<circle cx="{rx}" cy="{ry + hov:.1f}" r="2.2" fill="{glow}" fill-opacity="0.8"/>')
    parts.append(_mict_head(rng, 2, glow))
    return wrap_svg("\n".join(parts), 128, 128)


def svg_boss_mictlantecuhtli_p3(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3503 + f)
    body, glow = _mict_body(rng, 3, f)
    parts = [body]
    # raging marigold flames in both hands
    fl = 3.0 if f else -3.0
    for hx, hy in ((22, 92), (106, 92)):
        flame = wobbly_poly_pts([(hx - 9, hy + 4), (hx - 5, hy - 12 + fl), (hx, hy - 24 - fl), (hx + 5, hy - 12 + fl), (hx + 9, hy + 4)], rng, 2, 1.0)
        parts.append(_night_shape(flame, rng, fill=MARIGOLD_HEX, contour=YELLOW_HEX, glow=MAGENTA_HEX, stroke_w=2.0))
        parts.append(f'<ellipse cx="{hx}" cy="{hy - 4}" rx="3.5" ry="7" fill="{YELLOW_HEX}"/>')
    # shards floating
    for sx, sy in ((38, 28), (92, 22), (30, 52)):
        parts.append(sketch_shape(wobbly_poly_pts([(sx, sy), (sx + 5, sy + 2), (sx + 2, sy + 8)], rng, 1, 0.3), rng, fill=_BONE, stroke=INK_HEX, stroke_w=1.3, double_ink=False))
    parts.append(_mict_head(rng, 3, glow))
    return wrap_svg("\n".join(parts), 128, 128)


# Helper sprite: tiny soul-wisp used for Mictlan river hazard / spirit portal particle (32x32)
def svg_soul_wisp(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3601 + f)
    parts = [f'<circle cx="16" cy="16" r="13" fill="{TURQUOISE_HEX}" fill-opacity="0.25"/>']
    body = wobbly_poly_pts([(16, 5 - f), (22, 15), (20, 25), (16, 28), (12, 25), (10, 15)], rng, 2, 0.5)
    parts.append(sketch_shape(body, rng, fill=SUGAR_WHITE_HEX, stroke=TURQUOISE_HEX, stroke_w=1.4, double_ink=False, fill_opacity=0.9))
    parts.append(f'<circle cx="13.5" cy="15" r="1.4" fill="{INK_HEX}"/><circle cx="18.5" cy="15" r="1.4" fill="{INK_HEX}"/>')
    return wrap_svg("\n".join(parts), 32, 32)


def svg_eagle_warrior(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3106 + f)
    flap = -4.0 if f else 4.0
    parts = [_ground_shadow(24, 43, 10, 3.0, rng, "#171a35")]
    # Eagle wings
    lw = wobbly_poly_pts([(18, 22), (3, 12 + flap), (6, 26 + flap * 0.5), (17, 27)], rng, 2, 0.5)
    rw = wobbly_poly_pts([(30, 22), (45, 12 + flap), (42, 26 + flap * 0.5), (31, 27)], rng, 2, 0.5)
    parts.append(_night_shape(lw, rng, fill=MARIGOLD_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    parts.append(_night_shape(rw, rng, fill=MARIGOLD_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    # Tunic + spear
    tunic = wobbly_poly_pts([(17, 34), (19, 20), (29, 20), (31, 34)], rng, 2, 0.4)
    parts.append(_night_shape(tunic, rng, fill="#2e8b6a", contour=YELLOW_HEX, glow=None, stroke_w=1.7))
    parts.append(sketch_line(34, 34, 39, 10, rng, stroke="#cfd8e2", stroke_w=2.0, wobble=0.2))
    # Eagle headdress + skull
    parts.append(sketch_calavera_skull(24, 15, 0.78, rng, _BONE, TEAL_HEX, glow_eyes=YELLOW_HEX))
    crest = wobbly_poly_pts([(17, 13), (24, 4), (31, 13), (27, 16), (24, 12), (21, 16)], rng, 2, 0.3)
    parts.append(_night_shape(crest, rng, fill="#d97a26", contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_obsidian_acolyte(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3107 + f)
    bob = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 43, 12, 3.5, rng, "#171a35")]
    robe = wobbly_poly_pts([(14, 40), (17, 20 + bob), (31, 20 + bob), (34, 40)], rng, 2, 0.5)
    parts.append(_night_shape(robe, rng, fill="#251d3a", contour=PURPLE_HEX, glow=PURPLE_HEX, stroke_w=1.8))
    # Obsidian staff
    parts.append(sketch_line(36, 40, 38, 12 + bob, rng, stroke="#3a2f55", stroke_w=2.4, wobble=0.2))
    parts.append(f'<circle cx="38" cy="{11 + bob:.1f}" r="3.2" fill="{TURQUOISE_HEX}" stroke="{YELLOW_HEX}" stroke-width="1.2"/>')
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.80, rng, _BONE, PURPLE_HEX, glow_eyes=TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_jade_sentinel(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3108 + f)
    bob = -0.7 if f else 0.7
    parts = [_ground_shadow(24, 44, 15, 4.0, rng, "#171a35")]
    body = wobbly_poly_pts([(12, 38 + bob), (14, 18 + bob), (34, 18 + bob), (36, 38 + bob)], rng, 3, 0.6)
    parts.append(_night_shape(body, rng, fill="#2d7a5e", contour=YELLOW_HEX, glow=TEAL_HEX, stroke_w=2.2))
    # Jade chest emblem + shield
    parts.append(f'<circle cx="24" cy="{28 + bob:.1f}" r="4.5" fill="{YELLOW_HEX}" stroke="{INK_HEX}" stroke-width="1.4"/>')
    parts.append(sketch_calavera_skull(24, 13 + bob, 0.82, rng, "#88d8b0", YELLOW_HEX, glow_eyes=MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_quetzal_serpent(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3109 + f)
    wave = 2.5 if f else -2.5
    parts = [_ground_shadow(24, 43, 12, 3.0, rng, "#171a35")]
    body = wobbly_poly_pts([(8, 28 + wave), (16, 22 - wave), (26, 27 + wave), (36, 20 - wave), (41, 18)], rng, 3, 0.7)
    parts.append(_night_shape(body, rng, fill="#209e78", contour=YELLOW_HEX, glow=TURQUOISE_HEX, stroke_w=2.2))
    # Feathered crest
    crest = wobbly_poly_pts([(34, 14), (40, 6 + wave * 0.4), (44, 14)], rng, 2, 0.3)
    parts.append(_night_shape(crest, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.4))
    parts.append(f'<circle cx="39" cy="17" r="1.8" fill="{YELLOW_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_mariachi_phantom(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3110 + f)
    bob = -1.0 if f else 1.0
    parts = [_ground_shadow(24, 43, 11, 3.2, rng, "#171a35")]
    suit = wobbly_poly_pts([(16, 38 + bob), (18, 21 + bob), (30, 21 + bob), (32, 38 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(suit, rng, fill="#261942", contour=MAGENTA_HEX, glow=TURQUOISE_HEX, stroke_w=1.8))
    # Guitar
    guitar = wobbly_ellipse_pts(27, 29 + bob, 6, 4.5, rng, 12, 0.4)
    parts.append(_night_shape(guitar, rng, fill=MARIGOLD_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.4))
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, SUGAR_WHITE_HEX, MAGENTA_HEX, glow_eyes=TURQUOISE_HEX))
    # Sombrero
    brim = wobbly_ellipse_pts(24, 10 + bob, 13, 3.5, rng, 14, 0.4)
    parts.append(_night_shape(brim, rng, fill="#1c1433", contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_catrina_noble(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3111 + f)
    sway = 1.5 if f else -1.5
    parts = [_ground_shadow(24, 43, 11, 3.0, rng, "#171a35")]
    dress = wobbly_poly_pts([(12, 39), (18, 20), (30, 20), (36 + sway * 0.4, 39)], rng, 2, 0.6)
    parts.append(_night_shape(dress, rng, fill=PURPLE_HEX, contour=MAGENTA_HEX, glow=MAGENTA_HEX, stroke_w=1.8, fill_opacity=0.88))
    parts.append(sketch_calavera_skull(24, 15, 0.78, rng, SUGAR_WHITE_HEX, MAGENTA_HEX, glow_eyes=YELLOW_HEX))
    hat = wobbly_ellipse_pts(24, 9, 14, 3.8, rng, 14, 0.4)
    parts.append(_night_shape(hat, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    parts.append(sketch_marigold(18, 8, 3.0, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_alebrije_colossus(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3112 + f)
    bob = -1.0 if f else 1.0
    parts = [_ground_shadow(24, 44, 17, 4.5, rng, "#171a35")]
    wing = wobbly_poly_pts([(10, 24 + bob), (3, 7 + bob), (20, 14 + bob), (38, 7 + bob), (38, 24 + bob)], rng, 2, 0.6)
    parts.append(_night_shape(wing, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=MAGENTA_HEX, stroke_w=1.7))
    body = wobbly_ellipse_pts(24, 28 + bob, 14, 10, rng, 18, 0.7)
    parts.append(_night_shape(body, rng, fill=TURQUOISE_HEX, contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=2.1))
    parts.append(sketch_calavera_skull(24, 18 + bob, 0.90, rng, MARIGOLD_HEX, MAGENTA_HEX, glow_eyes=YELLOW_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_boss_reina_catrina(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3511 + f)
    sway = 2.0 if f else -2.0
    parts = [_ground_shadow(64, 118, 38, 8.5, rng, "#10122a")]
    aura = wobbly_ellipse_pts(64, 66, 52, 50, rng, 24, 1.8)
    parts.append(_glow_halo(aura, rng, glow_col=MAGENTA_HEX, stroke_w=4.5, opacity=0.45))
    gown = wobbly_poly_pts([(26, 114 + sway * 0.3), (42, 56), (86, 56), (102, 114 - sway * 0.3), (84, 108), (64, 116), (44, 108)], rng, 3, 1.2)
    parts.append(_night_shape(gown, rng, fill="#581b66", contour=YELLOW_HEX, glow=MAGENTA_HEX, stroke_w=2.4))
    for i in range(6):
        parts.append(sketch_marigold(38 + i * 10.4, 96 + (i % 2) * 5, 4.2, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    parts.append(sketch_calavera_skull(64, 46, 3.4, rng, SUGAR_WHITE_HEX, MAGENTA_HEX, glow_eyes=TURQUOISE_HEX))
    hat = wobbly_ellipse_pts(64, 28, 34, 9, rng, 20, 0.8)
    parts.append(_night_shape(hat, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=YELLOW_HEX, stroke_w=2.0))
    for mx in (44, 64, 84):
        parts.append(sketch_marigold(mx, 24, 5.0, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 128, 128)


def svg_boss_reina_catrina_p2(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3512 + f)
    sway = 2.5 if f else -2.5
    parts = [_ground_shadow(64, 118, 40, 9.0, rng, "#10122a")]
    aura = wobbly_ellipse_pts(64, 66, 54, 52, rng, 24, 2.0)
    parts.append(_glow_halo(aura, rng, glow_col=YELLOW_HEX, stroke_w=5.2, opacity=0.52))
    gown = wobbly_poly_pts([(24, 114 + sway * 0.4), (40, 54), (88, 54), (104, 114 - sway * 0.4), (84, 108), (64, 116), (44, 108)], rng, 3, 1.3)
    parts.append(_night_shape(gown, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=TURQUOISE_HEX, stroke_w=2.6))
    for i in range(7):
        parts.append(sketch_marigold(34 + i * 10, 88 + (i % 2) * 8, 4.4, rng, YELLOW_HEX, stroke=INK_HEX))
    parts.append(sketch_calavera_skull(64, 46, 3.4, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX, glow_eyes=YELLOW_HEX))
    hat = wobbly_ellipse_pts(64, 28, 36, 9.5, rng, 20, 0.8)
    parts.append(_night_shape(hat, rng, fill=PURPLE_HEX, contour=YELLOW_HEX, glow=MAGENTA_HEX, stroke_w=2.2))
    for mx in (42, 64, 86):
        parts.append(sketch_marigold(mx, 23, 5.5, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 128, 128)


def svg_bandolero_calaca(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3113 + f)
    bob = -0.9 if f else 0.9
    parts = [_ground_shadow(24, 43, 11, 3.2, rng, "#171a35")]
    poncho = wobbly_poly_pts([(12, 34 + bob), (17, 20 + bob), (31, 20 + bob), (36, 34 + bob), (24, 38 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(poncho, rng, fill="#b83b2a", contour=YELLOW_HEX, glow=None, stroke_w=1.8))
    parts.append(sketch_line(17, 22 + bob, 31, 32 + bob, rng, stroke=MARIGOLD_HEX, stroke_w=2.4, wobble=0.2))
    parts.append(sketch_calavera_skull(24, 15 + bob, 0.78, rng, _BONE, TEAL_HEX, glow_eyes=YELLOW_HEX))
    brim = wobbly_ellipse_pts(24, 10 + bob, 13, 3.6, rng, 14, 0.4)
    parts.append(_night_shape(brim, rng, fill="#5a3d28", contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_macuahuitl_warrior(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3114 + f)
    bob = -1.0 if f else 1.0
    parts = [_ground_shadow(24, 43, 11, 3.2, rng, "#171a35")]
    tunic = wobbly_poly_pts([(16, 36 + bob), (18, 20 + bob), (30, 20 + bob), (32, 36 + bob)], rng, 2, 0.4)
    parts.append(_night_shape(tunic, rng, fill="#207a5a", contour=YELLOW_HEX, glow=None, stroke_w=1.8))
    # Obsidian-edged macuahuitl club
    parts.append(sketch_line(34, 32 + bob, 42, 10 + bob, rng, stroke="#5e3a24", stroke_w=3.2, wobble=0.2))
    for ty in (14, 19, 24):
        parts.append(f'<rect x="{37 + (22-ty)//4}" y="{ty + bob:.1f}" width="3" height="3" fill="{_OBS}"/>')
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, _BONE, MAGENTA_HEX, glow_eyes=TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_charro_fantasma(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3115 + f)
    bob = -1.0 if f else 1.0
    parts = [_ground_shadow(24, 43, 11, 3.2, rng, "#171a35")]
    coat = wobbly_poly_pts([(14, 38 + bob), (17, 20 + bob), (31, 20 + bob), (34, 38 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(coat, rng, fill="#281d4a", contour=TURQUOISE_HEX, glow=None, stroke_w=1.8))
    parts.append(sketch_line(24, 21 + bob, 24, 36 + bob, rng, stroke=YELLOW_HEX, stroke_w=1.8, wobble=0.2))
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX, glow_eyes=MAGENTA_HEX))
    brim = wobbly_ellipse_pts(24, 10 + bob, 14, 3.8, rng, 14, 0.4)
    parts.append(_night_shape(brim, rng, fill="#1b1433", contour=MAGENTA_HEX, glow=None, stroke_w=1.6))
    return wrap_svg("\n".join(parts), 48, 48)


CITY_ART_FNS: dict[str, Callable[[int], str]] = {
    "alebrije": svg_alebrije,
    "conquistador_skel": svg_conquistador_skel,
    "xolo_spirit": svg_xolo_spirit,
    "cempasuchil_wraith": svg_cempasuchil_wraith,
    "jaguar_calaca": svg_jaguar_calaca,
    "eagle_warrior": svg_eagle_warrior,
    "obsidian_acolyte": svg_obsidian_acolyte,
    "jade_sentinel": svg_jade_sentinel,
    "quetzal_serpent": svg_quetzal_serpent,
    "mariachi_phantom": svg_mariachi_phantom,
    "catrina_noble": svg_catrina_noble,
    "alebrije_colossus": svg_alebrije_colossus,
    "bandolero_calaca": svg_bandolero_calaca,
    "macuahuitl_warrior": svg_macuahuitl_warrior,
    "charro_fantasma": svg_charro_fantasma,
    "boss_mictlantecuhtli": svg_boss_mictlantecuhtli,
    "boss_mictlantecuhtli_p2": svg_boss_mictlantecuhtli_p2,
    "boss_mictlantecuhtli_p3": svg_boss_mictlantecuhtli_p3,
    "boss_reina_catrina": svg_boss_reina_catrina,
    "boss_reina_catrina_p2": svg_boss_reina_catrina_p2,
    "soul_wisp": svg_soul_wisp,
}
