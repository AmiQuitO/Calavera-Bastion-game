"""Procedural hand-drawn Dia de los Muertos SVG generators for all 12 tower tiers & 12 specializations."""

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


def _tower_base(cx: float, cy: float, w: float, h: float, rng: random.Random, fill: str, trim: str) -> str:
    pts = wobbly_poly_pts(
        [(cx - w * 0.5, cy), (cx + w * 0.5, cy), (cx + w * 0.44, cy - h), (cx - w * 0.44, cy - h)],
        rng, 3, 0.75,
    )
    s = sketch_shape(pts, rng, fill=fill, stroke=INK_HEX, stroke_w=2.1)
    rim = wobbly_rect_pts(cx - w * 0.48, cy - h - 3, w * 0.96, 5, rng, 0.5)
    s += "\n" + sketch_shape(rim, rng, fill=trim, stroke=INK_HEX, stroke_w=1.6, double_ink=False)
    return s


def _calavera_archer_unit(cx: float, cy: float, rng: random.Random, hat_col: str = MARIGOLD_HEX, coat_col: str = TEAL_HEX) -> str:
    parts = []
    # Body coat
    body = wobbly_rect_pts(cx - 5, cy - 2, 10, 10, rng, 0.4)
    parts.append(sketch_shape(body, rng, fill=coat_col, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # Skull head
    parts.append(sketch_calavera_skull(cx, cy - 6, 0.65, rng, fill=SUGAR_WHITE_HEX, accent=MAGENTA_HEX))
    # Sombrero brim + crown
    brim = wobbly_ellipse_pts(cx, cy - 11, 9.5, 2.8, rng, 12, 0.4)
    crown = wobbly_poly_pts([(cx - 4, cy - 11), (cx + 4, cy - 11), (cx + 2.5, cy - 16), (cx - 2.5, cy - 16)], rng, 2, 0.3)
    parts.append(sketch_shape(brim, rng, fill=hat_col, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(crown, rng, fill=hat_col, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    # Small bow
    bow = [(cx + 5, cy - 8), (cx + 9, cy - 2), (cx + 5, cy + 4)]
    parts.append(sketch_shape(bow, rng, fill=None, stroke=INK_HEX, stroke_w=1.6, closed=False, double_ink=False))
    parts.append(sketch_line(cx + 5, cy - 8, cx + 5, cy + 4, rng, stroke="#d9c6a3", stroke_w=1.0, wobble=0.2))
    return "\n".join(parts)


# ===========================================================================
# 1. CALAVERA ARCHERS (T1, T2, T3 + Musketeers, Mariachi, Papel Picado)
# ===========================================================================

def svg_archer_t(tier: int, seed: int = 0) -> str:
    rng = random.Random(1000 + tier * 37 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 21, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    if tier == 1:
        parts.append(_tower_base(32, 73, 30, 26, rng, "#e8844c", TURQUOISE_HEX))
        parts.append(_calavera_archer_unit(32, 40, rng, MARIGOLD_HEX, TEAL_HEX))
    elif tier == 2:
        parts.append(_tower_base(32, 73, 34, 34, rng, MAGENTA_HEX, YELLOW_HEX))
        # Papel picado banners along sides
        for bx, col in ((18, TURQUOISE_HEX), (25, MARIGOLD_HEX), (33, SUGAR_WHITE_HEX), (40, TEAL_HEX)):
            flag = wobbly_poly_pts([(bx, 47), (bx + 6, 47), (bx + 3, 55)], rng, 2, 0.3)
            parts.append(sketch_shape(flag, rng, fill=col, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
        parts.append(_calavera_archer_unit(32, 32, rng, MAGENTA_HEX, TURQUOISE_HEX))
    else:
        # Stone plinth + tall festive wooden tower + marigold garland + twin archers
        stone = wobbly_poly_pts([(11, 74), (53, 74), (50, 56), (14, 56)], rng, 3, 0.7)
        parts.append(sketch_shape(stone, rng, fill="#c4b299", stroke=INK_HEX, stroke_w=2.1))
        parts.append(_tower_base(32, 57, 34, 24, rng, TURQUOISE_HEX, MARIGOLD_HEX))
        for mx in (20, 28, 36, 44):
            parts.append(sketch_marigold(mx, 44, 4.2, rng, MARIGOLD_HEX))
        parts.append(_calavera_archer_unit(23, 27, rng, MARIGOLD_HEX, MAGENTA_HEX))
        parts.append(_calavera_archer_unit(41, 27, rng, PURPLE_HEX, TEAL_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_musketeers(seed: int = 0) -> str:
    rng = random.Random(1101 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    parts.append(_tower_base(32, 73, 38, 34, rng, "#b86b35", MARIGOLD_HEX))
    parts.append(sketch_marigold(32, 56, 6.2, rng, MARIGOLD_HEX))
    for ux in (23, 41):
        # Gold-trimmed coat + skull + marigold crown + long orange-brass musket
        parts.append(sketch_shape(wobbly_rect_pts(ux - 5, 29, 10, 10, rng, 0.4), rng, fill="#d97228", stroke=INK_HEX, stroke_w=1.5, double_ink=False))
        parts.append(sketch_calavera_skull(ux, 24, 0.65, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
        parts.append(sketch_marigold(ux - 3, 16, 3.2, rng, MARIGOLD_HEX))
        parts.append(sketch_marigold(ux + 3, 16, 3.2, rng, YELLOW_HEX))
        # Musket barrel
        parts.append(sketch_line(ux + 2, 31, ux + 14, 24, rng, stroke="#f39c1f", stroke_w=3.2, wobble=0.3))
        parts.append(sketch_line(ux + 2, 31, ux + 14, 24, rng, stroke=INK_HEX, stroke_w=1.4, wobble=0.2))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_mariachi(seed: int = 0) -> str:
    rng = random.Random(1102 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 23, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Festive stage gazebo
    parts.append(_tower_base(32, 73, 42, 24, rng, "#2b2530", "#f7d03c"))
    parts.append(sketch_shape(wobbly_rect_pts(15, 49, 34, 6, rng, 0.4), rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # 3 Charro skeleton musicians with trumpets
    for idx, (ux, uy) in enumerate([(19, 39), (32, 34), (45, 39)]):
        parts.append(sketch_shape(wobbly_rect_pts(ux - 4.5, uy, 9, 10, rng, 0.35), rng, fill="#242028", stroke=INK_HEX, stroke_w=1.4, double_ink=False))
        # Silver charro buttons
        parts.append(f'<circle cx="{ux:.1f}" cy="{uy+4:.1f}" r="1.2" fill="#e6edf2"/>')
        parts.append(sketch_calavera_skull(ux, uy - 4, 0.56, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX))
        brim = wobbly_ellipse_pts(ux, uy - 9, 8.5, 2.3, rng, 10, 0.3)
        parts.append(sketch_shape(brim, rng, fill="#1f1b24", stroke="#f7d03c", stroke_w=1.3, double_ink=False))
        # Brass trumpet horn
        horn = wobbly_poly_pts([(ux + 3, uy - 2), (ux + 11, uy - 5), (ux + 11, uy + 1)], rng, 2, 0.25)
        parts.append(sketch_shape(horn, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    # Floating musical note
    parts.append(f'<circle cx="53" cy="18" r="2.6" fill="{TURQUOISE_HEX}" stroke="{INK_HEX}" stroke-width="1.2"/>')
    parts.append(sketch_line(55, 18, 55, 10, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.2))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_papel(seed: int = 0) -> str:
    rng = random.Random(1103 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    parts.append(_tower_base(32, 73, 36, 30, rng, TURQUOISE_HEX, MAGENTA_HEX))
    # Tall banner poles + billowing colorful cut-paper banners
    parts.append(sketch_line(14, 45, 14, 10, rng, stroke=INK_HEX, stroke_w=2.3, wobble=0.4))
    parts.append(sketch_line(50, 45, 50, 10, rng, stroke=INK_HEX, stroke_w=2.3, wobble=0.4))
    for i, col in enumerate((MAGENTA_HEX, MARIGOLD_HEX, TEAL_HEX, YELLOW_HEX)):
        fx = 15 + i * 8.5
        banner = wobbly_poly_pts([(fx, 13), (fx + 8, 13), (fx + 8, 29), (fx + 4, 25), (fx, 29)], rng, 2, 0.3)
        parts.append(sketch_shape(banner, rng, fill=col, stroke=INK_HEX, stroke_w=1.3, double_ink=False))
        parts.append(f'<circle cx="{fx+4:.1f}" cy="{20:.1f}" r="1.6" fill="{SUGAR_WHITE_HEX}"/>')
    # Crossed razor scissors emblem on tower front
    parts.append(sketch_line(23, 52, 41, 67, rng, stroke="#e6eef2", stroke_w=3.2, wobble=0.3))
    parts.append(sketch_line(41, 52, 23, 67, rng, stroke="#e6eef2", stroke_w=3.2, wobble=0.3))
    parts.append(f'<circle cx="23" cy="68" r="3.3" fill="none" stroke="{YELLOW_HEX}" stroke-width="2.0"/>')
    parts.append(f'<circle cx="41" cy="68" r="3.3" fill="none" stroke="{YELLOW_HEX}" stroke-width="2.0"/>')
    parts.append(sketch_calavera_skull(32, 37, 0.72, rng, SUGAR_WHITE_HEX, MAGENTA_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 2. CALACA CANTINA (T1, T2, T3 + Luchador, Charro, Xolo)
# ===========================================================================

def svg_barracks_t(tier: int, seed: int = 0) -> str:
    rng = random.Random(2000 + tier * 41 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 24, 5.5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    h = 26 if tier == 1 else (31 if tier == 2 else 36)
    wall = wobbly_rect_pts(11, 73 - h, 42, h, rng, 0.7)
    wall_col = "#e3c598" if tier == 1 else ("#e8b382" if tier == 2 else "#df9a6c")
    parts.append(sketch_shape(wall, rng, fill=wall_col, stroke=INK_HEX, stroke_w=2.1))
    # Terracotta tiled roof
    roof = wobbly_poly_pts([(8, 73 - h), (56, 73 - h), (50, 62 - h), (14, 62 - h)], rng, 3, 0.7)
    parts.append(sketch_shape(roof, rng, fill="#c95a38" if tier < 3 else MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.1))
    # Arched cantina wooden door
    door = wobbly_poly_pts([(25, 73), (39, 73), (39, 57), (32, 52), (25, 57)], rng, 2, 0.4)
    parts.append(sketch_shape(door, rng, fill="#593a27", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    if tier >= 2:
        # Sugar skull mural signboard
        parts.append(sketch_shape(wobbly_rect_pts(20, 32, 24, 13, rng, 0.4), rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
        parts.append(sketch_calavera_skull(32, 38, 0.62, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    if tier >= 3:
        # Little copper bell & marigold garlands on eaves
        parts.append(sketch_marigold(16, 40, 4.0, rng, MARIGOLD_HEX))
        parts.append(sketch_marigold(48, 40, 4.0, rng, MARIGOLD_HEX))
        bell_arch = wobbly_poly_pts([(25, 25), (39, 25), (37, 13), (27, 13)], rng, 2, 0.4)
        parts.append(sketch_shape(bell_arch, rng, fill=wall_col, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
        parts.append(f'<circle cx="32" cy="19" r="3.4" fill="{YELLOW_HEX}" stroke="{INK_HEX}" stroke-width="1.4"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_luchador(seed: int = 0) -> str:
    rng = random.Random(2101 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 24, 5.5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Wrestling ring canvas & posts
    ring = wobbly_poly_pts([(9, 73), (55, 73), (50, 52), (14, 52)], rng, 3, 0.7)
    parts.append(sketch_shape(ring, rng, fill="#e6d3b3", stroke=INK_HEX, stroke_w=2.1))
    for px in (12, 52):
        parts.append(sketch_shape(wobbly_rect_pts(px - 2.5, 28, 5, 28, rng, 0.4), rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    for ry, rcol in ((34, MAGENTA_HEX), (42, YELLOW_HEX), (49, TEAL_HEX)):
        parts.append(sketch_line(13, ry, 51, ry, rng, stroke=rcol, stroke_w=2.4, wobble=0.5))
    # Giant Luchador mask crest
    mask = wobbly_ellipse_pts(32, 34, 12, 13, rng, 16, 0.6)
    parts.append(sketch_shape(mask, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.2))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 35, 9, 5, rng, 12, 0.4), rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    parts.append(sketch_eyes(32, 34, 7.5, 2.2, rng, angry=True))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_charro(seed: int = 0) -> str:
    rng = random.Random(2102 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 24, 5.5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Hacienda archway
    parts.append(_tower_base(32, 73, 44, 34, rng, "#382f3d", "#f7d03c"))
    parts.append(sketch_shape(wobbly_poly_pts([(24, 73), (40, 73), (40, 52), (32, 46), (24, 52)], rng, 2, 0.4), rng, fill="#634530", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Huge decorative silver-trimmed sombrero on roof + coiled lasso
    brim = wobbly_ellipse_pts(32, 30, 18, 5, rng, 16, 0.5)
    crown = wobbly_poly_pts([(24, 29), (40, 29), (37, 17), (27, 17)], rng, 2, 0.4)
    parts.append(sketch_shape(brim, rng, fill="#221e28", stroke="#f7d03c", stroke_w=2.0))
    parts.append(sketch_shape(crown, rng, fill="#221e28", stroke="#e8eef2", stroke_w=1.8))
    parts.append(sketch_calavera_skull(32, 40, 0.6, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    # Coiled lasso hanging
    parts.append(f'<ellipse cx="48" cy="56" rx="5.5" ry="7.5" fill="none" stroke="#e8c882" stroke-width="2.4"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_xolo(seed: int = 0) -> str:
    rng = random.Random(2103 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 24, 5.5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Dog-shaped colorful Alebrije kennel shrine
    body = wobbly_rect_pts(13, 42, 38, 31, rng, 0.7)
    parts.append(sketch_shape(body, rng, fill=PURPLE_HEX, stroke=INK_HEX, stroke_w=2.1))
    # Dog snout & tall pointed Xolo ears on roof
    l_ear = wobbly_poly_pts([(17, 42), (24, 42), (16, 17)], rng, 2, 0.5)
    r_ear = wobbly_poly_pts([(40, 42), (47, 42), (48, 17)], rng, 2, 0.5)
    parts.append(sketch_shape(l_ear, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_shape(r_ear, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9))
    head = wobbly_ellipse_pts(32, 36, 14, 11, rng, 16, 0.6)
    parts.append(sketch_shape(head, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=2.1))
    parts.append(sketch_eyes(32, 33, 9.0, 2.2, rng, glow=YELLOW_HEX))
    # Arch doorway
    door = wobbly_poly_pts([(24, 73), (40, 73), (38, 55), (32, 50), (26, 55)], rng, 2, 0.4)
    parts.append(sketch_shape(door, rng, fill="#22172b", stroke=MARIGOLD_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_marigold(19, 54, 3.8, rng, MARIGOLD_HEX))
    parts.append(sketch_marigold(45, 54, 3.8, rng, YELLOW_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 3. OFRENDA SHRINE (T1, T2, T3 + La Catrina, Copal Incense, Candle Choir)
# ===========================================================================

def _candle(cx: float, cy: float, h: float, rng: random.Random, body_col: str = SUGAR_WHITE_HEX) -> str:
    wax = wobbly_rect_pts(cx - 2.4, cy - h, 4.8, h, rng, 0.25)
    s = sketch_shape(wax, rng, fill=body_col, stroke=INK_HEX, stroke_w=1.3, double_ink=False)
    flame = wobbly_poly_pts([(cx - 2, cy - h), (cx, cy - h - 6.5), (cx + 2, cy - h)], rng, 2, 0.2)
    s += "\n" + sketch_shape(flame, rng, fill=YELLOW_HEX, stroke=MARIGOLD_HEX, stroke_w=1.1, double_ink=False)
    return s


def svg_mage_t(tier: int, seed: int = 0) -> str:
    rng = random.Random(3000 + tier * 43 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#634f73", fill_opacity=0.45, stroke_w=0)]
    # Stepped altar tiers
    steps = tier + 1
    for i in range(steps):
        w = 46 - i * 8
        y = 73 - i * 11
        col = "#9c75a8" if i % 2 == 0 else "#c292b8"
        parts.append(sketch_shape(wobbly_rect_pts(32 - w * 0.5, y - 11, w, 11, rng, 0.55), rng, fill=col, stroke=INK_HEX, stroke_w=1.9))
    # Framed ancestor photo + skull centerpiece
    top_y = 73 - steps * 11
    frame = wobbly_rect_pts(25, top_y - 16, 14, 16, rng, 0.4)
    parts.append(sketch_shape(frame, rng, fill=PURPLE_HEX, stroke=YELLOW_HEX, stroke_w=1.7))
    parts.append(sketch_calavera_skull(32, top_y - 8, 0.55, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX))

    candle_count = 1 if tier == 1 else (3 if tier == 2 else 5)
    positions = [32] if candle_count == 1 else ([19, 32, 45] if candle_count == 3 else [14, 22, 32, 42, 50])
    for idx, cx in enumerate(positions):
        cy = 62 if idx in (0, 4) and candle_count == 5 else (top_y + 2 if cx == 32 else top_y + 11)
        ch = 11 if cx == 32 else 9
        parts.append(_candle(cx, cy - (14 if cx == 32 else 0), ch, rng))
    if tier >= 2:
        parts.append(sketch_marigold(21, 67, 4.0, rng, MARIGOLD_HEX))
        parts.append(sketch_marigold(43, 67, 4.0, rng, MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_catrina(seed: int = 0) -> str:
    rng = random.Random(3101 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#583673", fill_opacity=0.5, stroke_w=0)]
    parts.append(_tower_base(32, 73, 36, 26, rng, PURPLE_HEX, MAGENTA_HEX))
    # La Catrina bust & dramatic feathered/flowered wide hat
    gown = wobbly_poly_pts([(21, 47), (43, 47), (38, 34), (26, 34)], rng, 2, 0.4)
    parts.append(sketch_shape(gown, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_calavera_skull(32, 29, 0.78, rng, SUGAR_WHITE_HEX, PURPLE_HEX, glow_eyes=TURQUOISE_HEX))
    hat_brim = wobbly_ellipse_pts(32, 20, 17, 4.5, rng, 16, 0.5)
    parts.append(sketch_shape(hat_brim, rng, fill="#4c1f6e", stroke=YELLOW_HEX, stroke_w=1.9))
    parts.append(sketch_marigold(22, 16, 4.5, rng, MAGENTA_HEX))
    parts.append(sketch_marigold(32, 14, 4.8, rng, MARIGOLD_HEX))
    parts.append(sketch_marigold(42, 16, 4.5, rng, TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_copal(seed: int = 0) -> str:
    rng = random.Random(3102 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#356e68", fill_opacity=0.45, stroke_w=0)]
    parts.append(_tower_base(32, 73, 36, 24, rng, "#546b68", TEAL_HEX))
    # Golden chalice copal burner + swirling turquoise incense plumes
    stem = wobbly_rect_pts(29, 39, 6, 12, rng, 0.3)
    bowl = wobbly_poly_pts([(19, 31), (45, 31), (40, 41), (24, 41)], rng, 2, 0.5)
    parts.append(sketch_shape(stem, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(bowl, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=2.0))
    for cy_p, cx_p, rx in ((23, 27, 6.5), (17, 36, 7.0), (11, 29, 5.5)):
        smoke = wobbly_ellipse_pts(cx_p, cy_p, rx, 4.2, rng, 12, 0.6)
        parts.append(sketch_shape(smoke, rng, fill=TURQUOISE_HEX, fill_opacity=0.72, stroke=SUGAR_WHITE_HEX, stroke_w=1.1, double_ink=False))
    parts.append(sketch_calavera_skull(32, 60, 0.62, rng, SUGAR_WHITE_HEX, TEAL_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_candle(seed: int = 0) -> str:
    rng = random.Random(3103 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#8f7836", fill_opacity=0.45, stroke_w=0)]
    parts.append(_tower_base(32, 73, 34, 22, rng, "#d49b28", YELLOW_HEX))
    # Ornate golden candelabra arms
    parts.append(sketch_line(32, 51, 32, 26, rng, stroke=YELLOW_HEX, stroke_w=4.0, wobble=0.3))
    parts.append(sketch_line(14, 34, 50, 34, rng, stroke=YELLOW_HEX, stroke_w=3.2, wobble=0.4))
    parts.append(sketch_line(32, 51, 32, 26, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.3))
    for cx, cy, ch in [(14, 34, 13), (23, 34, 15), (32, 27, 17), (41, 34, 15), (50, 34, 13)]:
        parts.append(_candle(cx, cy, ch, rng, SUGAR_WHITE_HEX))
    parts.append(sketch_marigold(32, 61, 4.5, rng, MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 4. COHETERO FIREWORKS (T1, T2, T3 + Castillo, Pinata, Campana)
# ===========================================================================

def svg_artillery_t(tier: int, seed: int = 0) -> str:
    rng = random.Random(4000 + tier * 47 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Wooden mortar trestle frame
    base_col = "#9c6239" if tier == 1 else ("#b85432" if tier == 2 else MAGENTA_HEX)
    parts.append(_tower_base(32, 73, 36 + tier * 2, 22, rng, base_col, MARIGOLD_HEX))
    # Mortar tube (grows thicker & brassier with tier)
    tube_w = 13 + tier * 2
    tube_h = 21 + tier * 3
    tube = wobbly_rect_pts(32 - tube_w * 0.5, 51 - tube_h, tube_w, tube_h, rng, 0.5)
    tcol = "#4a4340" if tier == 1 else ("#cc8d32" if tier == 2 else "#e3a730")
    parts.append(sketch_shape(tube, rng, fill=tcol, stroke=INK_HEX, stroke_w=2.1))
    # Rockets sticking out
    rocket_xs = [32] if tier == 1 else ([28, 36] if tier == 2 else [26, 32, 38])
    for rx in rocket_xs:
        parts.append(sketch_line(rx, 51 - tube_h, rx, 51 - tube_h - 10, rng, stroke=MAGENTA_HEX, stroke_w=2.4, wobble=0.2))
        tip = [(rx - 3, 51 - tube_h - 8), (rx, 51 - tube_h - 14), (rx + 3, 51 - tube_h - 8)]
        parts.append(sketch_shape(tip, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    parts.append(sketch_calavera_skull(32, 62, 0.58, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_castillo(seed: int = 0) -> str:
    rng = random.Random(4101 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    # Tall bamboo/wood castillo scaffolding with spinning Catherine pinwheels
    for px in (18, 46):
        parts.append(sketch_line(px, 73, px, 16, rng, stroke="#9c5a2b", stroke_w=3.2, wobble=0.4))
    for py in (62, 46, 30, 18):
        parts.append(sketch_line(17, py, 47, py, rng, stroke="#c47838", stroke_w=2.2, wobble=0.3))
    # Spinning firework wheels!
    for wx, wy, col in [(32, 38, MAGENTA_HEX), (24, 23, TURQUOISE_HEX), (40, 23, MARIGOLD_HEX)]:
        wheel = wobbly_ellipse_pts(wx, wy, 7.5, 7.5, rng, 12, 0.5)
        parts.append(sketch_shape(wheel, rng, fill=col, stroke=INK_HEX, stroke_w=1.6, double_ink=False))
        parts.append(f'<circle cx="{wx}" cy="{wy}" r="2.2" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_marigold(32, 66, 4.8, rng, MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_pinata(seed: int = 0) -> str:
    rng = random.Random(4102 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 23, 5, rng, 14, 0.6), rng, fill="#8f6b47", fill_opacity=0.45, stroke_w=0)]
    parts.append(_tower_base(32, 73, 40, 22, rng, "#b36236", YELLOW_HEX))
    # Catapult arm + hanging 6-point star pinata!
    parts.append(sketch_line(20, 52, 46, 20, rng, stroke="#7a4826", stroke_w=3.5, wobble=0.3))
    pts = []
    for i in range(12):
        a = (i / 12) * math.tau + (0.15 if seed % 2 else 0.0)
        rad = 14.5 if i % 2 == 0 else 6.8
        pts.append((32 + rad * math.cos(a), 32 + rad * math.sin(a)))
    parts.append(sketch_shape(pts, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.0))
    parts.append(f'<circle cx="32" cy="32" r="5.2" fill="{TURQUOISE_HEX}" stroke="{INK_HEX}" stroke-width="1.4"/>')
    parts.append(f'<circle cx="32" cy="32" r="2.2" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_marigold(21, 63, 3.6, rng, MARIGOLD_HEX))
    parts.append(sketch_marigold(43, 63, 3.6, rng, TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_campana(seed: int = 0) -> str:
    rng = random.Random(4103 + seed)
    parts = [sketch_shape(wobbly_ellipse_pts(32, 74, 22, 5, rng, 14, 0.6), rng, fill="#634f73", fill_opacity=0.45, stroke_w=0)]
    # Stone belfry pillars + arch
    parts.append(_tower_base(32, 73, 40, 18, rng, "#7c688c", TURQUOISE_HEX))
    for px in (15, 45):
        parts.append(sketch_shape(wobbly_rect_pts(px, 24, 6, 32, rng, 0.4), rng, fill="#957ea6", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    arch = wobbly_poly_pts([(12, 25), (52, 25), (46, 11), (18, 11)], rng, 3, 0.5)
    parts.append(sketch_shape(arch, rng, fill=PURPLE_HEX, stroke=INK_HEX, stroke_w=2.0))
    # Giant copper bell inside belfry
    bell = wobbly_poly_pts([(24, 25), (40, 25), (44, 46), (20, 46)], rng, 2, 0.5)
    parts.append(sketch_shape(bell, rng, fill="#e08938", stroke=INK_HEX, stroke_w=2.1))
    parts.append(f'<circle cx="32" cy="48" r="3.2" fill="{TURQUOISE_HEX}" stroke="{INK_HEX}" stroke-width="1.3"/>')
    parts.append(sketch_calavera_skull(32, 18, 0.52, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 64, 80)


TOWER_ART_FNS: dict[str, Callable[[int], str]] = {
    "archer_1": lambda s=0: svg_archer_t(1, s),
    "archer_2": lambda s=0: svg_archer_t(2, s),
    "archer_3": lambda s=0: svg_archer_t(3, s),
    "archer_musketeers": svg_archer_musketeers,
    "archer_mariachi": svg_archer_mariachi,
    "archer_papel": svg_archer_papel,

    "barracks_1": lambda s=0: svg_barracks_t(1, s),
    "barracks_2": lambda s=0: svg_barracks_t(2, s),
    "barracks_3": lambda s=0: svg_barracks_t(3, s),
    "barracks_luchador": svg_barracks_luchador,
    "barracks_charro": svg_barracks_charro,
    "barracks_xolo": svg_barracks_xolo,

    "mage_1": lambda s=0: svg_mage_t(1, s),
    "mage_2": lambda s=0: svg_mage_t(2, s),
    "mage_3": lambda s=0: svg_mage_t(3, s),
    "mage_catrina": svg_mage_catrina,
    "mage_copal": svg_mage_copal,
    "mage_candle": svg_mage_candle,

    "artillery_1": lambda s=0: svg_artillery_t(1, s),
    "artillery_2": lambda s=0: svg_artillery_t(2, s),
    "artillery_3": lambda s=0: svg_artillery_t(3, s),
    "artillery_castillo": svg_artillery_castillo,
    "artillery_pinata": svg_artillery_pinata,
    "artillery_campana": svg_artillery_campana,
}
