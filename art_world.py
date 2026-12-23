"""Procedural hand-drawn Dia de los Muertos SVG generators for world props, gates, and UI icons."""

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
    wobbly_line_pts,
    wobbly_poly_pts,
    wobbly_rect_pts,
    wrap_svg,
)
from settings import (
    BIOME_PALETTES,
    INK_HEX,
    MAGENTA_HEX,
    MARIGOLD_HEX,
    PURPLE_HEX,
    SUGAR_WHITE_HEX,
    TEAL_HEX,
    TURQUOISE_HEX,
    YELLOW_HEX,
)

# Shared hex accents consistent with settings.py palette
_NIGHT_GROUND_HEX = BIOME_PALETTES[2]["ground_hex"]
_CRIMSON_HEX = "#da443a"
_EMERALD_HEX = "#2fb76a"
_STONE_LIGHT = "#dfd5e8"
_STONE_MID = "#8b7a9c"
_GOLD_HEX = "#f5c438"


def _star_corners(cx: float, cy: float, outer_r: float, inner_r: float, points: int = 5) -> list[tuple[float, float]]:
    """Return vertices of a classic 5-point star centered at (cx, cy)."""
    corners: list[tuple[float, float]] = []
    for i in range(points * 2):
        angle = -math.pi * 0.5 + (i * math.pi) / points
        rad = outer_r if i % 2 == 0 else inner_r
        corners.append((cx + rad * math.cos(angle), cy + rad * math.sin(angle)))
    return corners


def _pennant_flag_svg(
    pole_top_col: str,
    flag_fill: str,
    flag_stripe: str,
    rng: random.Random,
    badge: str = "",
) -> str:
    """Shared hand-drawn level pennant on a wooden/stone pole (48x48)."""
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 41, 12, 3.8, rng, 14, 0.5), rng, fill="#5b4a40", fill_opacity=0.45, stroke_w=0),
        sketch_shape(wobbly_rect_pts(13, 10, 3.8, 31, rng, 0.35), rng, fill="#8a5a36", stroke=INK_HEX, stroke_w=1.8, double_ink=False),
        f'<circle cx="14.9" cy="8.5" r="3.1" fill="{pole_top_col}" stroke="{INK_HEX}" stroke-width="1.5"/>',
    ]
    flag_pts = wobbly_poly_pts(
        [(16.5, 11), (41, 15.5), (35, 20.5), (41, 25.5), (16.5, 29)],
        rng,
        segs_per_edge=3,
        wobble=0.55,
    )
    parts.append(sketch_shape(flag_pts, rng, fill=flag_fill, stroke=INK_HEX, stroke_w=2.0))
    stripe_pts = wobbly_poly_pts([(18, 17.5), (34, 19), (34, 22), (18, 22.5)], rng, 2, 0.3)
    parts.append(sketch_shape(stripe_pts, rng, fill=flag_stripe, stroke=INK_HEX, stroke_w=1.0, double_ink=False))
    if badge:
        parts.append(badge)
    return wrap_svg("\n".join(parts), 48, 48)


# ===========================================================================
# PROPS & BOARD ELEMENTS
# ===========================================================================


def svg_prop_cactus(seed: int = 0) -> str:
    """Desert saguaro cactus with small pink/marigold bloom (48x48)."""
    rng = random.Random(5001 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 42, 13, 4, rng, 14, 0.45), rng, fill="#9e7b50", fill_opacity=0.45, stroke_w=0),
    ]
    # Left & right arms
    left_arm = wobbly_poly_pts(
        [(18, 28), (11, 28), (9, 25), (9, 16), (13.5, 15), (15, 23), (18, 23)],
        rng, 2, 0.4,
    )
    right_arm = wobbly_poly_pts(
        [(29, 25), (36, 25), (38, 22), (38, 13), (33.5, 12), (32.5, 20), (29, 20)],
        rng, 2, 0.4,
    )
    trunk = wobbly_poly_pts(
        [(19, 41), (29, 41), (29.5, 12), (24, 8.5), (18.5, 12)],
        rng, 3, 0.5,
    )
    parts.append(sketch_shape(left_arm, rng, fill="#4f9954", stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_shape(right_arm, rng, fill="#58a85c", stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_shape(trunk, rng, fill="#5eb362", stroke=INK_HEX, stroke_w=2.1))
    # Vertical rib lines & tiny spines
    parts.append(sketch_line(22.2, 12, 22.0, 39, rng, stroke="#346e38", stroke_w=1.1, wobble=0.3))
    parts.append(sketch_line(25.8, 12, 26.0, 39, rng, stroke="#346e38", stroke_w=1.1, wobble=0.3))
    for sx, sy, dx in ((19, 18, -2.5), (29, 16, 2.5), (19, 34, -2.5), (38, 17, 2.3)):
        parts.append(sketch_line(sx, sy, sx + dx, sy - 1.2, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.0, wobble=0.1))
    # Pink/marigold cactus bloom on crown
    parts.append(sketch_marigold(24, 8.5, 4.3, rng, fill=MAGENTA_HEX))
    parts.append(f'<circle cx="24" cy="8.5" r="1.8" fill="{MARIGOLD_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_cow_skull(seed: int = 0) -> str:
    """Sun-bleached desert steer skull painted with subtle Dia de los Muertos swirl (48x48)."""
    rng = random.Random(5002 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 39, 15, 4.5, rng, 14, 0.5), rng, fill="#9e7b50", fill_opacity=0.45, stroke_w=0),
    ]
    # Curved steer horns
    l_horn = wobbly_poly_pts([(17, 19), (9, 15), (5.5, 8.5), (9.5, 11.5), (17, 14.5)], rng, 2, 0.4)
    r_horn = wobbly_poly_pts([(31, 19), (39, 15), (42.5, 8.5), (38.5, 11.5), (31, 14.5)], rng, 2, 0.4)
    parts.append(sketch_shape(l_horn, rng, fill="#dfd0b6", stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_shape(r_horn, rng, fill="#dfd0b6", stroke=INK_HEX, stroke_w=1.8))
    # Steer skull cranium + snout
    skull = wobbly_poly_pts(
        [(16, 15), (32, 15), (33.5, 22), (28, 37), (24, 39), (20, 37), (14.5, 22)],
        rng, 2, 0.5,
    )
    parts.append(sketch_shape(skull, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.0))
    # Eye sockets & nasal cavity
    parts.append(f'<ellipse cx="19.5" cy="22.5" rx="2.7" ry="3.3" fill="{INK_HEX}" stroke="{TURQUOISE_HEX}" stroke-width="0.9"/>')
    parts.append(f'<ellipse cx="28.5" cy="22.5" rx="2.7" ry="3.3" fill="{INK_HEX}" stroke="{TURQUOISE_HEX}" stroke-width="0.9"/>')
    nasal = wobbly_poly_pts([(24, 30), (26, 35), (22, 35)], rng, 1, 0.25)
    parts.append(sketch_shape(nasal, rng, fill=INK_HEX, stroke=INK_HEX, stroke_w=1.0, double_ink=False))
    # Subtle Dia de los Muertos forehead swirl & cheek petals
    swirl_l = wobbly_line_pts(24, 18.5, 19, 17, rng, 4, 0.8)
    swirl_r = wobbly_line_pts(24, 18.5, 29, 17, rng, 4, 0.8)
    parts.append(sketch_shape(swirl_l, rng, fill=None, stroke=MAGENTA_HEX, stroke_w=1.4, closed=False, double_ink=False))
    parts.append(sketch_shape(swirl_r, rng, fill=None, stroke=MAGENTA_HEX, stroke_w=1.4, closed=False, double_ink=False))
    parts.append(f'<circle cx="24" cy="18.2" r="1.8" fill="{MARIGOLD_HEX}"/>')
    parts.append(f'<circle cx="20.5" cy="28.5" r="1.2" fill="{TEAL_HEX}"/>')
    parts.append(f'<circle cx="27.5" cy="28.5" r="1.2" fill="{TEAL_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_marigold(seed: int = 0) -> str:
    """Cluster of 3 bright orange-gold cempasuchil blossoms (48x48)."""
    rng = random.Random(5003 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 38, 15, 5, rng, 14, 0.5), rng, fill="#6e573e", fill_opacity=0.40, stroke_w=0),
    ]
    # Lush green leaves underneath
    for lx, ly, rx, ry in ((14, 33, 7, 3.2), (34, 33, 7, 3.2), (24, 36, 9, 3.4)):
        parts.append(sketch_shape(wobbly_ellipse_pts(lx, ly, rx, ry, rng, 10, 0.45), rng, fill="#3f8f4d", stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # 3 layered blossoms
    parts.append(sketch_marigold(15.5, 27, 7.6, rng, fill="#e87e14"))
    parts.append(sketch_marigold(32.5, 27, 7.6, rng, fill=MARIGOLD_HEX))
    parts.append(sketch_marigold(24, 18.5, 9.0, rng, fill="#ffaa22"))
    # Extra inner golden petal ring on top blossom
    parts.append(sketch_marigold(24, 18.5, 4.5, rng, fill=YELLOW_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_tombstone(seed: int = 0) -> str:
    """Crooked panteon headstone with bright pale rim & carved cross for night ground #5b4a6b (48x48)."""
    rng = random.Random(5004 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 41, 15, 4.5, rng, 14, 0.5), rng, fill="#322540", fill_opacity=0.60, stroke_w=0),
    ]
    # Crooked tilted tombstone silhouette
    stone = wobbly_poly_pts(
        [(13, 40), (35, 39), (33.5, 16), (29, 9.5), (21, 9.0), (15, 14.5)],
        rng, 3, 0.55,
    )
    parts.append(sketch_shape(stone, rng, fill=_STONE_MID, stroke=INK_HEX, stroke_w=2.1))
    # Bright pale rim along top-left & arch so it stands out sharply on _NIGHT_GROUND_HEX (#5b4a6b)
    rim = wobbly_poly_pts(
        [(15.5, 37), (16.8, 15.5), (21.5, 11.2), (28.5, 11.5), (31.5, 16.5)],
        rng, 2, 0.35, closed=False,
    )
    parts.append(sketch_shape(rim, rng, fill=None, stroke=_STONE_LIGHT, stroke_w=2.2, closed=False, double_ink=False))
    # Carved cross in center
    parts.append(sketch_line(24, 16, 24, 31, rng, stroke=_STONE_LIGHT, stroke_w=2.6, wobble=0.35))
    parts.append(sketch_line(19, 21.5, 29, 21.2, rng, stroke=_STONE_LIGHT, stroke_w=2.6, wobble=0.35))
    parts.append(sketch_line(24, 16, 24, 31, rng, stroke=INK_HEX, stroke_w=1.1, wobble=0.25))
    parts.append(sketch_line(19, 21.5, 29, 21.2, rng, stroke=INK_HEX, stroke_w=1.1, wobble=0.25))
    # Base marigold accent + subtle crack
    parts.append(sketch_line(30, 29, 27, 33, rng, stroke=INK_HEX, stroke_w=1.2, wobble=0.4))
    parts.append(sketch_marigold(16, 38, 3.6, rng, fill=MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_candle(seed: int = 0) -> str:
    """Glowing cream pillar candle in melted wax saucer with warm golden flame (48x48)."""
    rng = random.Random(5005 + seed)
    parts = [
        # Warm halo glow behind flame
        f'<circle cx="24" cy="14" r="11" fill="{YELLOW_HEX}" fill-opacity="0.22"/>',
        f'<circle cx="24" cy="14" r="6.8" fill="{MARIGOLD_HEX}" fill-opacity="0.28"/>',
        sketch_shape(wobbly_ellipse_pts(24, 40, 13, 4.2, rng, 14, 0.45), rng, fill="#3b2b4a", fill_opacity=0.45, stroke_w=0),
    ]
    # Clay / wax saucer
    saucer = wobbly_ellipse_pts(24, 38, 12, 4.2, rng, 14, 0.4)
    parts.append(sketch_shape(saucer, rng, fill="#b96c3d", stroke=INK_HEX, stroke_w=1.9))
    # Cream wax pillar
    pillar = wobbly_poly_pts([(18, 37.5), (30, 37.5), (29.5, 20), (18.5, 20)], rng, 3, 0.45)
    parts.append(sketch_shape(pillar, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.0))
    # Melted wax drips
    drip1 = wobbly_poly_pts([(19.5, 20.5), (22, 20.5), (21.4, 28.5), (19.6, 27.5)], rng, 2, 0.3)
    drip2 = wobbly_poly_pts([(26, 20.5), (28.5, 20.5), (28.2, 26), (26.2, 25)], rng, 2, 0.3)
    parts.append(sketch_shape(drip1, rng, fill="#fff7e8", stroke=INK_HEX, stroke_w=1.1, double_ink=False))
    parts.append(sketch_shape(drip2, rng, fill="#fff7e8", stroke=INK_HEX, stroke_w=1.1, double_ink=False))
    # Wick & golden flame
    parts.append(sketch_line(24, 20, 24, 17, rng, stroke=INK_HEX, stroke_w=1.4, wobble=0.2))
    flame_outer = wobbly_poly_pts([(24, 7.5), (28.2, 14), (24, 18), (19.8, 14)], rng, 2, 0.35)
    parts.append(sketch_shape(flame_outer, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    flame_inner = wobbly_poly_pts([(24, 10.5), (26.2, 14.2), (24, 17), (21.8, 14.2)], rng, 2, 0.25)
    parts.append(sketch_shape(flame_inner, rng, fill=YELLOW_HEX, stroke_w=0, double_ink=False))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_cross(seed: int = 0) -> str:
    """Ornate stone churchyard cross draped with marigold petals (48x48)."""
    rng = random.Random(5006 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 42, 14, 4.2, rng, 14, 0.45), rng, fill="#352842", fill_opacity=0.55, stroke_w=0),
    ]
    # Stepped plinth
    base = wobbly_rect_pts(15, 35.5, 18, 5.5, rng, 0.4)
    parts.append(sketch_shape(base, rng, fill="#7c6c8c", stroke=INK_HEX, stroke_w=1.9))
    # Stone cross shaft & crossbar with flared ends
    shaft = wobbly_poly_pts([(21, 36), (27, 36), (26.6, 8), (21.4, 8)], rng, 3, 0.4)
    bar = wobbly_poly_pts([(11.5, 16.5), (36.5, 16.5), (36.5, 22), (11.5, 22)], rng, 3, 0.4)
    parts.append(sketch_shape(shaft, rng, fill="#a999ba", stroke=INK_HEX, stroke_w=2.0))
    parts.append(sketch_shape(bar, rng, fill="#b7a7c8", stroke=INK_HEX, stroke_w=2.0))
    # Pale stone bevel highlight
    parts.append(sketch_line(22.2, 10, 22.2, 34, rng, stroke=_STONE_LIGHT, stroke_w=1.5, wobble=0.25))
    parts.append(sketch_line(13.5, 18, 34.5, 18, rng, stroke=_STONE_LIGHT, stroke_w=1.5, wobble=0.25))
    # Marigold garland & petals draped over arms
    garland = wobbly_line_pts(14, 21.5, 34, 21.5, rng, 5, 1.4)
    parts.append(sketch_shape(garland, rng, fill=None, stroke="#437d44", stroke_w=1.6, closed=False, double_ink=False))
    parts.append(sketch_marigold(15.5, 21.5, 3.8, rng, fill=MARIGOLD_HEX))
    parts.append(sketch_marigold(24, 19.5, 4.4, rng, fill="#ffaa22"))
    parts.append(sketch_marigold(32.5, 21.5, 3.8, rng, fill=MARIGOLD_HEX))
    parts.append(sketch_marigold(20.5, 35.5, 3.2, rng, fill=YELLOW_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_spot_pad(seed: int = 0) -> str:
    """Circular carved sandstone/obsidian build pad framed by colorful marigold petals (64x64)."""
    rng = random.Random(5007 + seed)
    parts = [
        # Outer subtle shadow
        sketch_shape(wobbly_ellipse_pts(32, 34, 26, 20, rng, 20, 0.7), rng, fill="#4f3b2c", fill_opacity=0.32, stroke_w=0),
        # Outer carved sandstone rim
        sketch_shape(wobbly_ellipse_pts(32, 32, 24.5, 18.5, rng, 22, 0.7), rng, fill="#c9ae84", stroke=INK_HEX, stroke_w=2.1),
        # Inner obsidian/dark slate inlay
        sketch_shape(wobbly_ellipse_pts(32, 32, 18.5, 13.5, rng, 18, 0.55), rng, fill="#584c5e", stroke=INK_HEX, stroke_w=1.7),
        # Inner carved sun/compass ring
        sketch_shape(wobbly_ellipse_pts(32, 32, 10.5, 7.5, rng, 14, 0.4), rng, fill="#74637c", stroke=MARIGOLD_HEX, stroke_w=1.3, double_ink=False),
        f'<circle cx="32" cy="32" r="3.4" fill="{TURQUOISE_HEX}" stroke="{INK_HEX}" stroke-width="1.2"/>',
    ]
    # Radial chisel notches
    for i in range(8):
        a = (i / 8) * math.tau
        x1, y1 = 32 + 19.2 * math.cos(a), 32 + 14.0 * math.sin(a)
        x2, y2 = 32 + 23.2 * math.cos(a), 32 + 17.2 * math.sin(a)
        parts.append(sketch_line(x1, y1, x2, y2, rng, stroke=INK_HEX, stroke_w=1.2, wobble=0.2))
    # Colorful marigold petals around the rim
    petal_spots = [
        (13, 21, MARIGOLD_HEX),
        (51, 21, MAGENTA_HEX),
        (11, 38, TURQUOISE_HEX),
        (53, 38, MARIGOLD_HEX),
        (32, 14.5, YELLOW_HEX),
        (32, 49.5, MARIGOLD_HEX),
    ]
    for px, py, col in petal_spots:
        parts.append(sketch_marigold(px, py, 3.8, rng, fill=col))
    return wrap_svg("\n".join(parts), 64, 64)


def _build_ofrenda_gate_parts(seed: int = 0, front_only: bool = False) -> list[str]:
    """Build SVG fragments for the ofrenda gate, or only its front archway frame."""
    rng = random.Random(5008 + seed)
    parts: list[str] = []

    shadow = sketch_shape(wobbly_ellipse_pts(70, 99, 60, 8, rng, 20, 0.8), rng, fill="#3c2a24", fill_opacity=0.45, stroke_w=0)
    step_bot = sketch_shape(wobbly_rect_pts(14, 91, 112, 11, rng, 0.6), rng, fill="#8e6c54", stroke=INK_HEX, stroke_w=2.1)
    step_top = sketch_shape(wobbly_rect_pts(22, 83, 96, 9, rng, 0.5), rng, fill="#b28b6b", stroke=INK_HEX, stroke_w=2.0)
    if not front_only:
        parts.extend([
            # Warm sanctuary glow radiating from archway
            f'<ellipse cx="70" cy="68" rx="44" ry="34" fill="{MARIGOLD_HEX}" fill-opacity="0.22"/>',
            f'<ellipse cx="70" cy="70" rx="31" ry="26" fill="{YELLOW_HEX}" fill-opacity="0.32"/>',
            shadow,
            step_bot,
            step_top,
        ])

    # Left & right stone/adobe pillars + colorful inset pillar panels
    l_pillar = sketch_shape(wobbly_rect_pts(24, 34, 20, 51, rng, 0.6), rng, fill="#c9a57f", stroke=INK_HEX, stroke_w=2.2)
    r_pillar = sketch_shape(wobbly_rect_pts(96, 34, 20, 51, rng, 0.6), rng, fill="#c9a57f", stroke=INK_HEX, stroke_w=2.2)
    l_panel = sketch_shape(wobbly_rect_pts(28, 41, 12, 36, rng, 0.4), rng, fill=PURPLE_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False)
    r_panel = sketch_shape(wobbly_rect_pts(100, 41, 12, 36, rng, 0.4), rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False)
    parts.extend([l_pillar, r_pillar, l_panel, r_panel])

    # Grand rounded sanctuary arch + glowing portal interior
    portal = sketch_shape(
        wobbly_poly_pts([(45, 83), (45, 51), (51, 37), (70, 31), (89, 37), (95, 51), (95, 83)], rng, 3, 0.55),
        rng, fill="#fff0c2", stroke=INK_HEX, stroke_w=1.9, double_ink=False,
    )
    if not front_only:
        parts.append(portal)
        parts.append('<ellipse cx="70" cy="63" rx="18" ry="20" fill="#ffe084" fill-opacity="0.72"/>')

    # Outer decorated archway crown
    arch = sketch_shape(
        wobbly_poly_pts([(19, 36), (34, 17), (70, 10), (106, 17), (121, 36), (96, 36), (86, 26), (54, 26), (44, 36)], rng, 3, 0.6),
        rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.3,
    )
    parts.append(arch)

    # Marigold garland cascading along the arch (step marigolds belong to the back layer)
    for mx, my, col in (
        (36, 30, MARIGOLD_HEX),
        (48, 22, YELLOW_HEX),
        (92, 22, YELLOW_HEX),
        (104, 30, MARIGOLD_HEX),
        (34, 78, MARIGOLD_HEX),
        (106, 78, MARIGOLD_HEX),
        (56, 86, MARIGOLD_HEX),
        (84, 86, MARIGOLD_HEX),
    ):
        mg = sketch_marigold(mx, my, 4.8, rng, fill=col)
        if not (front_only and my >= 85):
            parts.append(mg)

    # Central sugar-skull crest atop the arch
    crest_back = wobbly_ellipse_pts(70, 19, 13, 12, rng, 14, 0.5)
    parts.append(sketch_shape(crest_back, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_calavera_skull(70, 18.5, 1.05, rng, fill=SUGAR_WHITE_HEX, accent=MAGENTA_HEX, glow_eyes=YELLOW_HEX))

    # Glowing altar candles flanking pillars/steps
    for cx in (26, 42, 98, 114):
        parts.append(sketch_shape(wobbly_rect_pts(cx - 2.4, 83, 4.8, 9, rng, 0.25), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
        parts.append(f'<circle cx="{cx}" cy="80.5" r="2.3" fill="{MARIGOLD_HEX}"/>')
        parts.append(f'<circle cx="{cx}" cy="80.2" r="1.2" fill="{YELLOW_HEX}"/>')

    return parts


def svg_ofrenda_gate(seed: int = 0) -> str:
    """Grand arched Dia de los Muertos ofrenda archway/altar gate (140x110)."""
    return wrap_svg("\n".join(_build_ofrenda_gate_parts(seed=seed, front_only=False)), 140, 110)


def svg_ofrenda_gate_front(seed: int = 0) -> str:
    """Transparent-center front archway & pillars of the ofrenda gate for foreground Z-order (140x110)."""
    return wrap_svg("\n".join(_build_ofrenda_gate_parts(seed=seed, front_only=True)), 140, 110)


def svg_papel_banner(seed: int = 0) -> str:
    """Scalloped string of festive cut-paper papel picado flags (128x48)."""
    rng = random.Random(5009 + seed)
    # Draped twine curve across the top
    cord_pts: list[tuple[float, float]] = []
    for i in range(13):
        t = i / 12
        x = 3 + t * 122
        sag = math.sin(t * math.pi) * 6.5
        cord_pts.append((x, 6.5 + sag + rng.uniform(-0.35, 0.35)))
    parts = [sketch_shape(cord_pts, rng, fill=None, stroke=INK_HEX, stroke_w=1.9, closed=False, double_ink=False)]

    flag_specs = [
        (MAGENTA_HEX, "skull"),
        (MARIGOLD_HEX, "flower"),
        (TURQUOISE_HEX, "skull"),
        (PURPLE_HEX, "flower"),
        (YELLOW_HEX, "skull"),
    ]
    for idx, (col, motif) in enumerate(flag_specs):
        x0 = 6 + idx * 24
        x1 = x0 + 21
        t_mid = ((x0 + x1) * 0.5) / 128
        y_top = 7.0 + math.sin(t_mid * math.pi) * 6.2
        y_bot = y_top + 24
        # Scalloped bottom points
        corners = [
            (x0, y_top),
            (x1, y_top),
            (x1, y_bot - 3),
            (x0 + 16, y_bot + 1),
            (x0 + 10.5, y_bot - 3),
            (x0 + 5, y_bot + 1),
            (x0, y_bot - 3),
        ]
        flag_pts = wobbly_poly_pts(corners, rng, segs_per_edge=2, wobble=0.45)
        parts.append(sketch_shape(flag_pts, rng, fill=col, stroke=INK_HEX, stroke_w=1.7))

        # Cutout silhouette inside each flag (light cream cutout look)
        cx = (x0 + x1) * 0.5
        cy = y_top + 11.5
        if motif == "skull":
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy - 1.2:.1f}" r="4.2" fill="{SUGAR_WHITE_HEX}" fill-opacity="0.88" stroke="{INK_HEX}" stroke-width="0.9"/>')
            parts.append(f'<rect x="{cx - 2.4:.1f}" y="{cy + 1.5:.1f}" width="4.8" height="3.2" rx="0.8" fill="{SUGAR_WHITE_HEX}" fill-opacity="0.88" stroke="{INK_HEX}" stroke-width="0.8"/>')
            parts.append(f'<circle cx="{cx - 1.5:.1f}" cy="{cy - 1.2:.1f}" r="1.1" fill="{col}"/>')
            parts.append(f'<circle cx="{cx + 1.5:.1f}" cy="{cy - 1.2:.1f}" r="1.1" fill="{col}"/>')
        else:
            for a_i in range(6):
                a = (a_i / 6) * math.tau
                px = cx + 3.4 * math.cos(a)
                py = cy + 3.4 * math.sin(a)
                parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.8" fill="{SUGAR_WHITE_HEX}" fill-opacity="0.88"/>')
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.7" fill="{col}" stroke="{INK_HEX}" stroke-width="0.8"/>')
    return wrap_svg("\n".join(parts), 128, 48)


def svg_sand_mound(seed: int = 0) -> str:
    """Trembling mound of sand burying a disabled tower (for Boss 1 Tremor) (64x64)."""
    rng = random.Random(5010 + seed)
    tremble_dx = -1.1 if (seed % 2 == 0) else 1.1
    parts = [
        sketch_shape(wobbly_ellipse_pts(32, 50, 26, 8.5, rng, 18, 0.7), rng, fill="#8a6842", fill_opacity=0.45, stroke_w=0),
    ]
    # Layered desert sand heap
    mound_back = wobbly_poly_pts(
        [(8, 49), (16, 31), (26, 20), (38, 19), (49, 31), (56, 49), (32, 53)],
        rng, 3, 0.85,
    )
    parts.append(sketch_shape(mound_back, rng, fill="#d9ab6c", stroke=INK_HEX, stroke_w=2.2))
    mound_front = wobbly_poly_pts(
        [(13, 49), (22, 34), (32, 28), (43, 35), (51, 49), (32, 52)],
        rng, 3, 0.7,
    )
    parts.append(sketch_shape(mound_front, rng, fill="#e8c387", stroke=INK_HEX, stroke_w=1.8))
    # Partially buried tower spire/crenellation peeking out of top
    spire = wobbly_rect_pts(27 + tremble_dx * 0.5, 13, 10, 11, rng, 0.4)
    parts.append(sketch_shape(spire, rng, fill="#9e8772", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Ripple & tremor lines around mound
    for lx1, ly1, lx2, ly2 in ((18, 40, 34, 41), (24, 46, 44, 45), (5 + tremble_dx, 35, 9 + tremble_dx, 28), (55 + tremble_dx, 28, 59 + tremble_dx, 35)):
        parts.append(sketch_line(lx1, ly1, lx2, ly2, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.5))
    # Flying sand grains
    for gx, gy in ((14, 21), (50, 22), (20, 15), (44, 15)):
        parts.append(f'<circle cx="{gx + tremble_dx:.1f}" cy="{gy}" r="1.5" fill="#e8c387" stroke="{INK_HEX}" stroke-width="0.7"/>')
    return wrap_svg("\n".join(parts), 64, 64)


def svg_contract_seal(seed: int = 0) -> str:
    """Burning golden-crimson parchment scroll & skull seal (for Boss 2 Soul Contract) (64x64)."""
    rng = random.Random(5011 + seed)
    parts = [
        # Fiery aura behind scroll
        f'<circle cx="32" cy="32" r="24" fill="{_CRIMSON_HEX}" fill-opacity="0.22"/>',
        f'<circle cx="32" cy="30" r="18" fill="{MARIGOLD_HEX}" fill-opacity="0.24"/>',
    ]
    # Flame tongues licking around edges
    flame_ring = wobbly_poly_pts(
        [(13, 44), (9, 30), (15, 16), (25, 8), (33, 13), (42, 7), (52, 18), (55, 34), (49, 48), (32, 54)],
        rng, 2, 1.1,
    )
    parts.append(sketch_shape(flame_ring, rng, fill=_CRIMSON_HEX, stroke=INK_HEX, stroke_w=1.7, fill_opacity=0.85))
    # Aged parchment scroll body
    scroll = wobbly_poly_pts([(17, 15), (46, 15), (48, 46), (16, 46)], rng, 3, 0.55)
    parts.append(sketch_shape(scroll, rng, fill="#f5dfb0", stroke=INK_HEX, stroke_w=2.0))
    # Top & bottom scroll rollers
    parts.append(sketch_shape(wobbly_ellipse_pts(31.5, 14.5, 16.5, 3.6, rng, 14, 0.4), rng, fill="#d4a662", stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 46.5, 16.5, 3.6, rng, 14, 0.4), rng, fill="#d4a662", stroke=INK_HEX, stroke_w=1.8))
    # Contract ink lines
    for ly in (22, 26.5, 31):
        parts.append(sketch_line(21, ly, 42, ly, rng, stroke="#6e4b30", stroke_w=1.3, wobble=0.35))
    # Crimson-gold wax skull seal stamped over bottom-center
    parts.append(sketch_marigold(32, 37, 8.2, rng, fill=_CRIMSON_HEX))
    parts.append(sketch_calavera_skull(32, 36.5, 0.68, rng, fill=_GOLD_HEX, accent=_CRIMSON_HEX, glow_eyes="#fff6c7"))
    return wrap_svg("\n".join(parts), 64, 64)


# ===========================================================================
# UI & RADIAL MENU ICONS (48x48)
# ===========================================================================


def svg_icon_heart(seed: int = 0) -> str:
    """Red-magenta heart with marigold highlight (48x48)."""
    rng = random.Random(6001 + seed)
    heart = wobbly_poly_pts(
        [(24, 41), (10, 28), (7.5, 19), (12, 11), (19.5, 11.5), (24, 16.5), (28.5, 11.5), (36, 11), (40.5, 19), (38, 28)],
        rng, 2, 0.55,
    )
    parts = [
        sketch_shape(heart, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.2),
        # Warm crimson inner shade & marigold specular highlight
        f'<circle cx="16.5" cy="18" r="3.4" fill="{MARIGOLD_HEX}"/>',
        f'<circle cx="15.2" cy="16.8" r="1.4" fill="{YELLOW_HEX}"/>',
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_coin(seed: int = 0) -> str:
    """Gold peso coin stamped with tiny calavera/sun (48x48)."""
    rng = random.Random(6002 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(25.5, 25.5, 16.5, 16.5, rng, 18, 0.5), rng, fill="#c98b16", stroke=INK_HEX, stroke_w=1.8, double_ink=False),
        sketch_shape(wobbly_ellipse_pts(23.5, 23.5, 16.5, 16.5, rng, 18, 0.5), rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=2.2),
        sketch_shape(wobbly_ellipse_pts(23.5, 23.5, 12.2, 12.2, rng, 16, 0.35), rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False),
        sketch_calavera_skull(23.5, 23.0, 0.85, rng, fill=YELLOW_HEX, accent="#9e5c0a", glow_eyes=SUGAR_WHITE_HEX),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_skull(seed: int = 0) -> str:
    """Festive sugar skull for early wave call button (48x48)."""
    rng = random.Random(6003 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 24, 18, 18, rng, 16, 0.6), rng, fill=PURPLE_HEX, fill_opacity=0.25, stroke_w=0),
        sketch_calavera_skull(24, 23, 1.85, rng, fill=SUGAR_WHITE_HEX, accent=MAGENTA_HEX, glow_eyes=TURQUOISE_HEX),
        sketch_marigold(15, 13, 3.2, rng, fill=MARIGOLD_HEX),
        sketch_marigold(33, 13, 3.2, rng, fill=MARIGOLD_HEX),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_lock(seed: int = 0) -> str:
    """Padlock for locked specs/levels (48x48)."""
    rng = random.Random(6004 + seed)
    shackle = wobbly_poly_pts([(16, 22), (16, 13), (20, 8.5), (28, 8.5), (32, 13), (32, 22)], rng, 2, 0.4, closed=False)
    body = wobbly_rect_pts(11.5, 21, 25, 19, rng, 0.55)
    parts = [
        sketch_shape(shackle, rng, fill=None, stroke=INK_HEX, stroke_w=5.2, closed=False, double_ink=False),
        sketch_shape(shackle, rng, fill=None, stroke="#c7bfce", stroke_w=2.6, closed=False, double_ink=False),
        sketch_shape(body, rng, fill="#8e8299", stroke=INK_HEX, stroke_w=2.2),
        f'<circle cx="24" cy="28.5" r="3.0" fill="{INK_HEX}"/>',
        sketch_shape(wobbly_poly_pts([(22.5, 30), (25.5, 30), (26.2, 35.5), (21.8, 35.5)], rng, 1, 0.2), rng, fill=INK_HEX, stroke_w=0, double_ink=False),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_sell(seed: int = 0) -> str:
    """Gold coin pouch with recycle arrow (48x48)."""
    rng = random.Random(6005 + seed)
    pouch = wobbly_poly_pts(
        [(13, 39), (33, 39), (35, 27), (28, 19), (30, 13), (16, 13), (18, 19), (11, 27)],
        rng, 2, 0.55,
    )
    parts = [
        sketch_shape(pouch, rng, fill="#c9853b", stroke=INK_HEX, stroke_w=2.1),
        sketch_line(17, 19, 29, 19, rng, stroke=MAGENTA_HEX, stroke_w=2.2, wobble=0.3),
        f'<circle cx="23" cy="29" r="5.5" fill="{_GOLD_HEX}" stroke="{INK_HEX}" stroke-width="1.5"/>',
        # Circular recycle/refund arrow on top right
        sketch_shape(
            wobbly_poly_pts([(29, 14), (37, 10), (41, 18), (38, 25)], rng, 2, 0.4, closed=False),
            rng, fill=None, stroke=_EMERALD_HEX, stroke_w=3.2, closed=False, double_ink=False,
        ),
        sketch_shape(
            wobbly_poly_pts([(34, 24), (42, 23), (38.5, 30)], rng, 1, 0.25),
            rng, fill=_EMERALD_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False,
        ),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_rally(seed: int = 0) -> str:
    """Crossed bandera/marigold pennant flag (48x48)."""
    rng = random.Random(6006 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 39, 13, 4, rng, 14, 0.45), rng, fill="#574133", fill_opacity=0.38, stroke_w=0),
        # Crossed wooden poles
        sketch_line(11, 39, 36, 11, rng, stroke=INK_HEX, stroke_w=3.2, wobble=0.3),
        sketch_line(37, 39, 12, 11, rng, stroke=INK_HEX, stroke_w=3.2, wobble=0.3),
        # Two festive flags
        sketch_shape(wobbly_poly_pts([(14, 12), (27, 15), (17, 23)], rng, 2, 0.4), rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(wobbly_poly_pts([(34, 12), (21, 15), (31, 23)], rng, 2, 0.4), rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.8),
        # Central marigold badge
        sketch_marigold(24, 24, 5.2, rng, fill=MARIGOLD_HEX),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_meteor(seed: int = 0) -> str:
    """Blazing marigold meteor fireball (48x48)."""
    rng = random.Random(6007 + seed)
    tail = wobbly_poly_pts([(40, 8), (22, 16), (16, 24), (24, 32), (32, 26)], rng, 2, 0.65)
    core = wobbly_ellipse_pts(18, 30, 10.5, 10.5, rng, 16, 0.65)
    parts = [
        sketch_shape(tail, rng, fill=_CRIMSON_HEX, stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(core, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=2.1),
        sketch_shape(wobbly_ellipse_pts(17.5, 30.5, 6.2, 6.2, rng, 12, 0.4), rng, fill=YELLOW_HEX, stroke_w=0, double_ink=False),
        sketch_line(35, 14, 42, 11, rng, stroke=MARIGOLD_HEX, stroke_w=1.8, wobble=0.3),
        sketch_line(31, 9, 36, 5, rng, stroke=YELLOW_HEX, stroke_w=1.6, wobble=0.3),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_militia(seed: int = 0) -> str:
    """Crossed calaca pitchfork & skull (48x48)."""
    rng = random.Random(6008 + seed)
    parts = [
        # Crossed staff / pitchfork handle
        sketch_line(11, 39, 36, 12, rng, stroke=INK_HEX, stroke_w=3.0, wobble=0.3),
        sketch_line(37, 39, 13, 14, rng, stroke=INK_HEX, stroke_w=3.0, wobble=0.3),
        # Pitchfork tines (top right)
        sketch_shape(wobbly_poly_pts([(31, 14), (39, 7), (39, 15)], rng, 2, 0.35, closed=False), rng, fill=None, stroke="#d9d2c5", stroke_w=2.2, closed=False, double_ink=False),
        sketch_line(35, 11, 41, 6, rng, stroke="#d9d2c5", stroke_w=2.0, wobble=0.2),
        # Calaca skull centered over cross
        sketch_calavera_skull(24, 25, 1.25, rng, fill=SUGAR_WHITE_HEX, accent=TURQUOISE_HEX, glow_eyes=MARIGOLD_HEX),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_star(seed: int = 0) -> str:
    """Bright golden 5-point star with ink outline (48x48)."""
    rng = random.Random(6009 + seed)
    pts = wobbly_poly_pts(_star_corners(24, 24.5, 17.5, 7.6), rng, segs_per_edge=2, wobble=0.45)
    parts = [
        sketch_shape(pts, rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=2.2),
        sketch_shape(wobbly_poly_pts(_star_corners(24, 24.5, 9.5, 4.2), rng, 1, 0.2), rng, fill=YELLOW_HEX, stroke_w=0, double_ink=False),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_star_empty(seed: int = 0) -> str:
    """Muted dark-tan hollow 5-point star (48x48)."""
    rng = random.Random(6010 + seed)
    pts = wobbly_poly_pts(_star_corners(24, 24.5, 17.0, 7.4), rng, segs_per_edge=2, wobble=0.45)
    parts = [
        sketch_shape(pts, rng, fill="#705d49", fill_opacity=0.42, stroke="#4d3d2f", stroke_w=2.1),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_pause(seed: int = 0) -> str:
    """Two chunky hand-drawn pause bars (48x48)."""
    rng = random.Random(6011 + seed)
    b1 = wobbly_rect_pts(12.5, 10, 8.5, 28, rng, 0.45)
    b2 = wobbly_rect_pts(27, 10, 8.5, 28, rng, 0.45)
    parts = [
        sketch_shape(b1, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.2),
        sketch_shape(b2, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.2),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_play(seed: int = 0) -> str:
    """Chunky play triangle (48x48)."""
    rng = random.Random(6012 + seed)
    tri = wobbly_poly_pts([(14, 10), (38, 24), (14, 38)], rng, segs_per_edge=3, wobble=0.5)
    parts = [
        sketch_shape(tri, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=2.3),
        sketch_shape(wobbly_poly_pts([(17, 15.5), (31, 24), (17, 32.5)], rng, 2, 0.25), rng, fill=YELLOW_HEX, stroke_w=0, double_ink=False),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_upgrade(seed: int = 0) -> str:
    """Upward golden chevron arrow with sparkles (48x48)."""
    rng = random.Random(6013 + seed)
    arrow = wobbly_poly_pts(
        [(24, 8), (39, 24), (30.5, 24), (30.5, 40), (17.5, 40), (17.5, 24), (9, 24)],
        rng, 2, 0.45,
    )
    parts = [
        sketch_shape(arrow, rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=2.2),
        # Sparkle stars
        sketch_line(10, 12, 14, 12, rng, stroke=YELLOW_HEX, stroke_w=1.8, wobble=0.1),
        sketch_line(12, 10, 12, 14, rng, stroke=YELLOW_HEX, stroke_w=1.8, wobble=0.1),
        sketch_line(35, 11, 39, 11, rng, stroke=TURQUOISE_HEX, stroke_w=1.8, wobble=0.1),
        sketch_line(37, 9, 37, 13, rng, stroke=TURQUOISE_HEX, stroke_w=1.8, wobble=0.1),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def _speaker_horn(rng: random.Random, fill: str) -> str:
    horn = wobbly_poly_pts([(9, 19), (17, 19), (26, 11), (26, 37), (17, 29), (9, 29)], rng, 2, 0.4)
    return sketch_shape(horn, rng, fill=fill, stroke=INK_HEX, stroke_w=2.1)


def svg_icon_sound_on(seed: int = 0) -> str:
    """Speaker horn with sound waves (48x48)."""
    rng = random.Random(6014 + seed)
    parts = [_speaker_horn(rng, SUGAR_WHITE_HEX)]
    for rx, r_w in ((30, 5.5), (34, 9.5)):
        arc = wobbly_poly_pts([(rx, 24 - r_w), (rx + r_w * 0.65, 24), (rx, 24 + r_w)], rng, 2, 0.35, closed=False)
        parts.append(sketch_shape(arc, rng, fill=None, stroke=TURQUOISE_HEX, stroke_w=2.5, closed=False, double_ink=False))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_sound_off(seed: int = 0) -> str:
    """Muted speaker horn with X (48x48)."""
    rng = random.Random(6015 + seed)
    parts = [
        _speaker_horn(rng, "#b5a69b"),
        sketch_line(30, 18, 40, 30, rng, stroke=_CRIMSON_HEX, stroke_w=3.2, wobble=0.3),
        sketch_line(40, 18, 30, 30, rng, stroke=_CRIMSON_HEX, stroke_w=3.2, wobble=0.3),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_flag_desert(seed: int = 0) -> str:
    """Marigold level pennant flag on pole (48x48)."""
    rng = random.Random(6016 + seed)
    badge = sketch_marigold(25.5, 20.5, 3.8, rng, fill=YELLOW_HEX)
    return _pennant_flag_svg(MARIGOLD_HEX, MARIGOLD_HEX, MAGENTA_HEX, rng, badge)


def svg_icon_flag_night(seed: int = 0) -> str:
    """Purple/turquoise panteon level pennant flag (48x48)."""
    rng = random.Random(6017 + seed)
    badge = f'<circle cx="25.5" cy="20.5" r="3.4" fill="{SUGAR_WHITE_HEX}" stroke="{INK_HEX}" stroke-width="1.1"/>'
    return _pennant_flag_svg(TURQUOISE_HEX, PURPLE_HEX, TURQUOISE_HEX, rng, badge)


def svg_icon_flag_boss(seed: int = 0) -> str:
    """Crimson/gold skull boss pennant flag (48x48)."""
    rng = random.Random(6018 + seed)
    badge = sketch_calavera_skull(26, 20, 0.58, rng, fill=SUGAR_WHITE_HEX, accent=_CRIMSON_HEX)
    return _pennant_flag_svg(_GOLD_HEX, _CRIMSON_HEX, _GOLD_HEX, rng, badge)


def svg_icon_flag_done(seed: int = 0) -> str:
    """Bright emerald/gold cleared flag for Easy (48x48)."""
    rng = random.Random(6019 + seed)
    star = sketch_shape(wobbly_poly_pts(_star_corners(26, 20.5, 4.8, 2.2), rng, 1, 0.2), rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=1.1, double_ink=False)
    return _pennant_flag_svg(_GOLD_HEX, _EMERALD_HEX, _GOLD_HEX, rng, star)


def svg_icon_flag_medium(seed: int = 0) -> str:
    """Warm marigold/gold cleared flag for Medium (48x48)."""
    rng = random.Random(6022 + seed)
    star = sketch_shape(wobbly_poly_pts(_star_corners(26, 20.5, 5.2, 2.4), rng, 1, 0.2), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.1, double_ink=False)
    return _pennant_flag_svg(_GOLD_HEX, MARIGOLD_HEX, YELLOW_HEX, rng, star)


def svg_icon_flag_hard(seed: int = 0) -> str:
    """Royal magenta/gold cleared flag for Hard (48x48)."""
    rng = random.Random(6023 + seed)
    crown = sketch_shape(
        wobbly_poly_pts([(20.5, 24.5), (21.0, 17.5), (23.8, 20.5), (26.0, 16.0), (28.2, 20.5), (31.0, 17.5), (31.5, 24.5)], rng, 1, 0.15),
        rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=1.1, double_ink=False,
    )
    return _pennant_flag_svg(_GOLD_HEX, MAGENTA_HEX, TURQUOISE_HEX, rng, crown)


def svg_icon_flag_locked(seed: int = 0) -> str:
    """Weathered grey locked stone post (48x48)."""
    rng = random.Random(6020 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(24, 41, 13, 4, rng, 14, 0.45), rng, fill="#4c4340", fill_opacity=0.45, stroke_w=0),
        sketch_shape(wobbly_poly_pts([(17, 40), (31, 40), (29, 14), (24, 10), (19, 14)], rng, 2, 0.5), rng, fill="#8a848a", stroke=INK_HEX, stroke_w=2.1),
        sketch_line(21, 19, 27, 25, rng, stroke="#5b545c", stroke_w=1.4, wobble=0.35),
        f'<circle cx="24" cy="29" r="3.4" fill="{INK_HEX}"/>',
        sketch_shape(wobbly_rect_pts(22.5, 30, 3, 5, rng, 0.2), rng, fill=INK_HEX, stroke_w=0, double_ink=False),
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_bull(seed: int = 0) -> str:
    """Fiery Toro de Fuego silhouette for artillery bull rush (48x48)."""
    rng = random.Random(6021 + seed)
    parts = [
        # Flame halo behind bull head
        sketch_shape(
            wobbly_poly_pts([(10, 33), (8, 21), (15, 11), (24, 7), (33, 11), (40, 21), (38, 33), (24, 41)], rng, 2, 0.8),
            rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.6, fill_opacity=0.85,
        ),
        # Sweeping bull horns
        sketch_shape(wobbly_poly_pts([(17, 20), (8, 14), (7, 7), (12, 11), (20, 16)], rng, 2, 0.35), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(wobbly_poly_pts([(31, 20), (40, 14), (41, 7), (36, 11), (28, 16)], rng, 2, 0.35), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.8),
        # Bull head silhouette
        sketch_shape(
            wobbly_poly_pts([(16, 18), (32, 18), (33, 27), (28, 38), (20, 38), (15, 27)], rng, 2, 0.45),
            rng, fill=_CRIMSON_HEX, stroke=INK_HEX, stroke_w=2.1,
        ),
        # Glowing eyes & golden nose ring
        sketch_eyes(24, 24.5, 8.5, 2.2, rng, angry=True, glow=YELLOW_HEX),
        f'<circle cx="24" cy="36.5" r="3.4" fill="none" stroke="{_GOLD_HEX}" stroke-width="2.2"/>',
    ]
    return wrap_svg("\n".join(parts), 48, 48)


def svg_prop_aztec_totem(seed: int = 0) -> str:
    """Carved jade & gold Aztec temple totem (36x36)."""
    rng = random.Random(607 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(18, 32.5, 11, 2.8, rng, 10, 0.3), rng, fill="#24352c", stroke=None, stroke_w=0, double_ink=False, fill_opacity=0.6),
        sketch_shape(wobbly_rect_pts(10, 10, 16, 22, rng, 0.4), rng, fill="#4e6b58", stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(wobbly_rect_pts(8, 7, 20, 5, rng, 0.3), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.5),
        sketch_line(13, 17, 23, 17, rng, stroke=TURQUOISE_HEX, stroke_w=2.0, wobble=0.2),
        sketch_line(13, 24, 23, 24, rng, stroke=YELLOW_HEX, stroke_w=1.8, wobble=0.2),
    ]
    return wrap_svg("\n".join(parts), 36, 36)


def svg_prop_obsidian_brazier(seed: int = 0) -> str:
    """Obsidian Aztec brazier with turquoise/marigold flame (36x36)."""
    rng = random.Random(608 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(18, 32.5, 10, 2.8, rng, 10, 0.3), rng, fill="#1b2420", stroke=None, stroke_w=0, double_ink=False, fill_opacity=0.6),
        sketch_shape(wobbly_poly_pts([(11, 20), (25, 20), (22, 32), (14, 32)], rng, 2, 0.3), rng, fill="#262138", stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(wobbly_poly_pts([(13, 20), (16, 10), (18, 6), (21, 11), (23, 20)], rng, 2, 0.5), rng, fill=TURQUOISE_HEX, stroke=YELLOW_HEX, stroke_w=1.3),
        f'<circle cx="18" cy="15" r="2.2" fill="{YELLOW_HEX}"/>',
    ]
    return wrap_svg("\n".join(parts), 36, 36)


def svg_prop_fiesta_lantern(seed: int = 0) -> str:
    """Vibrant Ciudad de los Muertos paper lantern post (36x36)."""
    rng = random.Random(609 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(18, 33, 8, 2.4, rng, 10, 0.2), rng, fill="#1c1433", stroke=None, stroke_w=0, double_ink=False, fill_opacity=0.6),
        sketch_line(18, 33, 18, 12, rng, stroke=INK_HEX, stroke_w=2.4, wobble=0.2),
        sketch_shape(wobbly_ellipse_pts(18, 11, 7, 8, rng, 12, 0.4), rng, fill=MAGENTA_HEX, stroke=YELLOW_HEX, stroke_w=1.6),
        f'<circle cx="18" cy="11" r="3" fill="{YELLOW_HEX}"/>',
    ]
    return wrap_svg("\n".join(parts), 36, 36)


def svg_prop_colonial_arch(seed: int = 0) -> str:
    """Colorful glowing colonial plaza pillar & marigold garland (36x36)."""
    rng = random.Random(610 + seed)
    parts = [
        sketch_shape(wobbly_ellipse_pts(18, 33, 11, 2.6, rng, 10, 0.3), rng, fill="#1c1433", stroke=None, stroke_w=0, double_ink=False, fill_opacity=0.6),
        sketch_shape(wobbly_rect_pts(9, 12, 18, 21, rng, 0.4), rng, fill="#6e4d88", stroke=YELLOW_HEX, stroke_w=1.7),
        sketch_shape(wobbly_rect_pts(14, 21, 8, 12, rng, 0.2), rng, fill="#2e2252", stroke=INK_HEX, stroke_w=1.3),
        sketch_marigold(18, 10, 3.8, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX),
    ]
    return wrap_svg("\n".join(parts), 36, 36)


# ---------------------------------------------------------------------------
# Mexican & Dia de los Muertos Radial Tower / Upgrade / Specialization Icons
# ---------------------------------------------------------------------------

def _upgrade_chevron_overlay(rng: random.Random) -> list[str]:
    """Bold golden upward chevron badge placed in bottom-right of upgrade icons."""
    badge = wobbly_ellipse_pts(36.5, 36.5, 8.8, 8.8, rng, 12, 0.35)
    arrow = wobbly_poly_pts(
        [(36.5, 30.0), (42.5, 37.5), (39.0, 37.5), (39.0, 42.5), (34.0, 42.5), (34.0, 37.5), (30.5, 37.5)],
        rng, 1, 0.25,
    )
    return [
        sketch_shape(badge, rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=1.8, double_ink=False),
        sketch_shape(arrow, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.3, double_ink=False),
    ]


def _parts_tw_archer(rng: random.Random) -> list[str]:
    """Curved bone/marigold bow with turquoise string & feathered arrow."""
    bow_pts = wobbly_poly_pts([(16, 8), (11, 16), (9.5, 24), (11, 32), (16, 40)], rng, 2, 0.45, closed=False)
    tip_f = wobbly_poly_pts([(42, 13), (32, 13), (35, 21)], rng, 1, 0.3)
    fletch = wobbly_poly_pts([(8, 36), (13, 33), (12, 39)], rng, 1, 0.25)
    return [
        sketch_line(16, 9, 16, 39, rng, stroke=TURQUOISE_HEX, stroke_w=2.1, wobble=0.3),
        sketch_shape(bow_pts, rng, fill=None, stroke=SUGAR_WHITE_HEX, stroke_w=5.8, closed=False, double_ink=False),
        sketch_shape(bow_pts, rng, fill=None, stroke=INK_HEX, stroke_w=2.4, closed=False, double_ink=False),
        sketch_line(11, 35, 38, 15, rng, stroke=MARIGOLD_HEX, stroke_w=3.2, wobble=0.35),
        sketch_line(11, 35, 38, 15, rng, stroke=INK_HEX, stroke_w=1.3, wobble=0.25),
        sketch_shape(tip_f, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9, double_ink=False),
        sketch_shape(fletch, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False),
        sketch_marigold(19, 24, 3.6, rng, fill=MARIGOLD_HEX),
    ]


def svg_icon_tw_archer(seed: int = 0) -> str:
    rng = random.Random(7101 + seed)
    return wrap_svg("\n".join(_parts_tw_archer(rng)), 48, 48)


def svg_icon_up_archer(seed: int = 0) -> str:
    rng = random.Random(7102 + seed)
    return wrap_svg("\n".join(_parts_tw_archer(rng) + _upgrade_chevron_overlay(rng)), 48, 48)


def _parts_tw_barracks(rng: random.Random) -> list[str]:
    """Turquoise & gold Mexican shield with calavera skull & crossed blades."""
    blade1 = wobbly_poly_pts([(9, 10), (14, 7), (40, 34), (35, 39)], rng, 1, 0.35)
    blade2 = wobbly_poly_pts([(39, 10), (34, 7), (8, 34), (13, 39)], rng, 1, 0.35)
    shield = wobbly_poly_pts([(24, 9), (37, 14), (35, 29), (24, 41), (13, 29), (11, 14)], rng, 2, 0.4)
    return [
        sketch_shape(blade1, rng, fill=_STONE_LIGHT, stroke=INK_HEX, stroke_w=1.9, double_ink=False),
        sketch_shape(blade2, rng, fill=_STONE_LIGHT, stroke=INK_HEX, stroke_w=1.9, double_ink=False),
        sketch_shape(shield, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=2.4),
        sketch_shape(wobbly_poly_pts([(24, 13), (33, 16.5), (31.5, 27), (24, 36), (16.5, 27), (15, 16.5)], rng, 1, 0.25), rng, fill=PURPLE_HEX, stroke=_GOLD_HEX, stroke_w=1.5, double_ink=False),
        sketch_calavera_skull(24, 24.5, 0.95, rng, fill=SUGAR_WHITE_HEX, accent=MAGENTA_HEX, glow_eyes=YELLOW_HEX),
    ]


def svg_icon_tw_barracks(seed: int = 0) -> str:
    rng = random.Random(7103 + seed)
    return wrap_svg("\n".join(_parts_tw_barracks(rng)), 48, 48)


def svg_icon_up_barracks(seed: int = 0) -> str:
    rng = random.Random(7104 + seed)
    return wrap_svg("\n".join(_parts_tw_barracks(rng) + _upgrade_chevron_overlay(rng)), 48, 48)


def _parts_tw_mage(rng: random.Random) -> list[str]:
    """Ornate Dia de los Muertos veladora candle & spirit marigold aura."""
    halo = wobbly_ellipse_pts(24, 16, 13.5, 11.0, rng, 16, 0.5)
    body = wobbly_rect_pts(16.5, 22, 15, 20, rng, 0.45)
    drip = wobbly_poly_pts([(16.5, 22), (31.5, 22), (31.5, 26), (27, 29), (25, 25), (21, 30), (16.5, 26)], rng, 1, 0.25)
    flame_o = wobbly_poly_pts([(24, 5), (30, 15), (24, 22), (18, 15)], rng, 2, 0.35)
    flame_i = wobbly_poly_pts([(24, 9.5), (27.5, 15.5), (24, 20), (20.5, 15.5)], rng, 1, 0.2)
    return [
        sketch_shape(halo, rng, fill=TURQUOISE_HEX, fill_opacity=0.28, stroke=None, stroke_w=0, double_ink=False),
        sketch_shape(body, rng, fill=PURPLE_HEX, stroke=INK_HEX, stroke_w=2.2),
        sketch_shape(drip, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False),
        sketch_shape(wobbly_ellipse_pts(24, 41, 10.5, 3.0, rng, 12, 0.3), rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=1.8, double_ink=False),
        sketch_shape(flame_o, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.9, double_ink=False),
        sketch_shape(flame_i, rng, fill=YELLOW_HEX, stroke=None, stroke_w=0, double_ink=False),
        sketch_marigold(24, 34, 3.0, rng, fill=_GOLD_HEX),
    ]


def svg_icon_tw_mage(seed: int = 0) -> str:
    rng = random.Random(7105 + seed)
    return wrap_svg("\n".join(_parts_tw_mage(rng)), 48, 48)


def svg_icon_up_mage(seed: int = 0) -> str:
    rng = random.Random(7106 + seed)
    return wrap_svg("\n".join(_parts_tw_mage(rng) + _upgrade_chevron_overlay(rng)), 48, 48)


def _parts_tw_artillery(rng: random.Random) -> list[str]:
    """Cast-iron revolutionary cannonball bomb with blazing yellow fuse spark."""
    spark = wobbly_poly_pts(_star_corners(36, 11, 8.5, 3.6, 6), rng, 1, 0.25)
    body = wobbly_ellipse_pts(22, 27, 13.5, 13.5, rng, 18, 0.45)
    cap = wobbly_rect_pts(24, 12, 7.5, 5.5, rng, 0.25)
    return [
        sketch_line(29, 13, 35, 11, rng, stroke="#D4B584", stroke_w=2.6, wobble=0.35),
        sketch_shape(spark, rng, fill=YELLOW_HEX, stroke=MARIGOLD_HEX, stroke_w=1.4, double_ink=False),
        sketch_shape(cap, rng, fill="#58565E", stroke=INK_HEX, stroke_w=1.7, double_ink=False),
        sketch_shape(body, rng, fill="#3A383E", stroke=INK_HEX, stroke_w=2.3),
        f'<ellipse cx="17.5" cy="22" rx="4.2" ry="2.8" transform="rotate(-35 17.5 22)" fill="#7A7882"/>',
        sketch_line(13, 33, 31, 33, rng, stroke=_CRIMSON_HEX, stroke_w=2.8, wobble=0.25),
    ]


def svg_icon_tw_artillery(seed: int = 0) -> str:
    rng = random.Random(7107 + seed)
    return wrap_svg("\n".join(_parts_tw_artillery(rng)), 48, 48)


def svg_icon_up_artillery(seed: int = 0) -> str:
    rng = random.Random(7108 + seed)
    return wrap_svg("\n".join(_parts_tw_artillery(rng) + _upgrade_chevron_overlay(rng)), 48, 48)


# --- 12 Specialization Icons (aligned 1-to-1 with Calavera Bastion Reference Sheet) ---

def svg_icon_spec_musketeers(seed: int = 0) -> str:
    """R3C1 Sniper Watch — gleaming brass rifle bullet with marigold speed streaks (48x48)."""
    rng = random.Random(7201 + seed)
    bullet = wobbly_poly_pts([(15, 19), (32, 19), (42, 24), (32, 29), (15, 29)], rng, 1, 0.25)
    return wrap_svg("\n".join([
        sketch_line(4, 21, 13, 21, rng, stroke=YELLOW_HEX, stroke_w=2.6, wobble=0.2),
        sketch_line(6, 24, 14, 24, rng, stroke=MARIGOLD_HEX, stroke_w=2.8, wobble=0.2),
        sketch_line(4, 27, 13, 27, rng, stroke=YELLOW_HEX, stroke_w=2.6, wobble=0.2),
        sketch_shape(bullet, rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=2.2),
        sketch_line(29, 19.5, 29, 28.5, rng, stroke=INK_HEX, stroke_w=1.6, wobble=0.1),
        sketch_marigold(21, 24, 3.2, rng, fill=MARIGOLD_HEX),
    ]), 48, 48)


def svg_icon_spec_mariachi(seed: int = 0) -> str:
    """R4C1 Lantern Bolt — iron bolt tipped with blazing amber lantern (48x48)."""
    rng = random.Random(7202 + seed)
    flame = wobbly_poly_pts([(26, 7), (39, 10), (35, 22), (25, 17)], rng, 2, 0.35)
    lamp = wobbly_poly_pts([(26, 15), (34, 10), (41, 17), (33, 25)], rng, 1, 0.25)
    return wrap_svg("\n".join([
        sketch_shape(flame, rng, fill=MARIGOLD_HEX, stroke=YELLOW_HEX, stroke_w=1.4, double_ink=False),
        sketch_line(9, 39, 32, 18, rng, stroke="#4A4E5C", stroke_w=3.8, wobble=0.25),
        sketch_line(9, 39, 32, 18, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.2),
        sketch_shape(wobbly_poly_pts([(7, 36), (13, 35), (12, 41)], rng, 1, 0.2), rng, fill=_STONE_MID, stroke=INK_HEX, stroke_w=1.3, double_ink=False),
        sketch_shape(lamp, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=2.1),
        f'<circle cx="33" cy="17.5" r="3.2" fill="{SUGAR_WHITE_HEX}"/>',
    ]), 48, 48)


def svg_icon_spec_papel(seed: int = 0) -> str:
    """R4C5 Disc Spinner — vibrant 4-blade fiesta pinwheel blade disc (48x48)."""
    rng = random.Random(7203 + seed)
    parts = []
    cols = (MAGENTA_HEX, TURQUOISE_HEX, YELLOW_HEX, _EMERALD_HEX)
    for i, col in enumerate(cols):
        a = i * (math.pi * 0.5) + 0.2
        blade = [
            (24, 24),
            (24 + math.cos(a) * 18.0, 24 + math.sin(a) * 18.0),
            (24 + math.cos(a + 0.85) * 15.5, 24 + math.sin(a + 0.85) * 15.5),
        ]
        parts.append(sketch_shape(blade, rng, fill=col, stroke=INK_HEX, stroke_w=1.9, double_ink=False))
    parts.append(sketch_shape(wobbly_ellipse_pts(24, 24, 5.2, 5.2, rng, 10, 0.2), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_spec_luchador(seed: int = 0) -> str:
    """R3C6 Jaguar Lodge — golden Aztec jaguar helm with turquoise feather plume (48x48)."""
    rng = random.Random(7204 + seed)
    parts = []
    for ang, col in ((-0.65, TEAL_HEX), (-0.25, TURQUOISE_HEX), (0.25, TURQUOISE_HEX), (0.65, TEAL_HEX)):
        parts.append(sketch_line(24, 17, 24 + math.sin(ang) * 16, 17 - math.cos(ang) * 14, rng, stroke=col, stroke_w=5.0, wobble=0.3))
        parts.append(sketch_line(24, 17, 24 + math.sin(ang) * 16, 17 - math.cos(ang) * 14, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.25))
    head = wobbly_ellipse_pts(24, 29, 13.5, 11.5, rng, 16, 0.45)
    parts.append(sketch_shape(head, rng, fill=_GOLD_HEX, stroke=INK_HEX, stroke_w=2.2))
    parts.append(sketch_calavera_skull(24, 30, 0.92, rng, fill=SUGAR_WHITE_HEX, accent=TEAL_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_icon_spec_charro(seed: int = 0) -> str:
    """R3C2 Lasso Corral — golden vaquero lasso loop & desert headband (48x48)."""
    rng = random.Random(7205 + seed)
    loop = wobbly_ellipse_pts(26, 20, 14.5, 10.5, rng, 16, 0.45)
    return wrap_svg("\n".join([
        sketch_shape(loop, rng, fill=None, stroke=MARIGOLD_HEX, stroke_w=5.8, double_ink=False),
        sketch_shape(loop, rng, fill=None, stroke=INK_HEX, stroke_w=1.8, double_ink=False),
        sketch_line(19, 29, 10, 42, rng, stroke=MARIGOLD_HEX, stroke_w=4.8, wobble=0.4),
        sketch_line(19, 29, 10, 42, rng, stroke=INK_HEX, stroke_w=1.6, wobble=0.3),
        sketch_shape(wobbly_ellipse_pts(20, 29, 4.2, 3.0, rng, 8, 0.2), rng, fill=_CRIMSON_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False),
    ]), 48, 48)


def svg_icon_spec_xolo(seed: int = 0) -> str:
    """R4C3 Tidewarden Dock — sailor harpoon spear piercing turquoise cenote wave (48x48)."""
    rng = random.Random(7206 + seed)
    wave = wobbly_poly_pts([(6, 36), (16, 29), (25, 34), (34, 28), (42, 35), (42, 42), (6, 42)], rng, 2, 0.4)
    tip = wobbly_poly_pts([(30, 12), (42, 7), (37, 20), (33, 16)], rng, 1, 0.25)
    return wrap_svg("\n".join([
        sketch_shape(wave, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9),
        sketch_line(9, 36, 36, 13, rng, stroke="#7A4C2A", stroke_w=4.0, wobble=0.25),
        sketch_line(9, 36, 36, 13, rng, stroke=INK_HEX, stroke_w=1.4, wobble=0.2),
        sketch_shape(tip, rng, fill="#CFE8EE", stroke=INK_HEX, stroke_w=2.0),
    ]), 48, 48)


def svg_icon_spec_catrina(seed: int = 0) -> str:
    """R4C6 Soul Guillotine — heavy purple-gold diamond energy shard (48x48)."""
    rng = random.Random(7207 + seed)
    outer = wobbly_poly_pts([(24, 5), (38, 24), (24, 43), (10, 24)], rng, 2, 0.35)
    inner = wobbly_poly_pts([(24, 12), (31, 24), (24, 36), (17, 24)], rng, 1, 0.2)
    return wrap_svg("\n".join([
        sketch_shape(outer, rng, fill=PURPLE_HEX, stroke=_GOLD_HEX, stroke_w=2.8),
        sketch_shape(outer, rng, fill=None, stroke=INK_HEX, stroke_w=1.4, double_ink=False),
        sketch_shape(inner, rng, fill=MAGENTA_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.2, double_ink=False),
        f'<circle cx="24" cy="24" r="3.0" fill="{YELLOW_HEX}"/>',
    ]), 48, 48)


def svg_icon_spec_copal(seed: int = 0) -> str:
    """R3C5 Spirit Prism — jagged jade-turquoise spirit crystal bolt (48x48)."""
    rng = random.Random(7208 + seed)
    bolt = wobbly_poly_pts([(38, 8), (22, 19), (28, 23), (10, 39), (26, 29), (21, 24)], rng, 1, 0.3)
    return wrap_svg("\n".join([
        sketch_shape(wobbly_ellipse_pts(24, 24, 15, 15, rng, 14, 0.5), rng, fill=TEAL_HEX, fill_opacity=0.26, stroke=None, stroke_w=0, double_ink=False),
        sketch_shape(bolt, rng, fill="#4FD1A5", stroke=INK_HEX, stroke_w=2.1),
        sketch_line(34, 12, 16, 33, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.0, wobble=0.35),
    ]), 48, 48)


def svg_icon_spec_candle(seed: int = 0) -> str:
    """R3C3 Helio Spire — blazing golden sun orb shooting radiant star beam (48x48)."""
    rng = random.Random(7209 + seed)
    star = wobbly_poly_pts(_star_corners(24, 24, 18.5, 9.0, 8), rng, 1, 0.3)
    return wrap_svg("\n".join([
        sketch_shape(star, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.8),
        sketch_shape(wobbly_ellipse_pts(24, 24, 9.5, 9.5, rng, 14, 0.3), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False),
        f'<circle cx="24" cy="24" r="4.8" fill="{SUGAR_WHITE_HEX}"/>',
    ]), 48, 48)


def svg_icon_spec_castillo(seed: int = 0) -> str:
    """R3C4 Volcano Cauldron — glowing cracked volcanic magma boulder (48x48)."""
    rng = random.Random(7210 + seed)
    rock = wobbly_ellipse_pts(24, 24, 15.5, 14.5, rng, 14, 1.3)
    return wrap_svg("\n".join([
        sketch_shape(rock, rng, fill="#3D3136", stroke=INK_HEX, stroke_w=2.3),
        sketch_line(14, 19, 24, 25, rng, stroke=MARIGOLD_HEX, stroke_w=3.2, wobble=0.4),
        sketch_line(24, 25, 34, 18, rng, stroke="#F26419", stroke_w=3.0, wobble=0.4),
        sketch_line(24, 25, 22, 35, rng, stroke=YELLOW_HEX, stroke_w=2.8, wobble=0.4),
        f'<circle cx="24" cy="25" r="3.4" fill="{YELLOW_HEX}"/>',
    ]), 48, 48)


def svg_icon_spec_pinata(seed: int = 0) -> str:
    """R4C4 Steam Mortar — swirling pressurized turquoise water/steam orb (48x48)."""
    rng = random.Random(7211 + seed)
    orb = wobbly_ellipse_pts(24, 24, 15.0, 15.0, rng, 18, 0.5)
    swirl = wobbly_poly_pts([(14, 24), (20, 15), (31, 18), (33, 28), (22, 33)], rng, 2, 0.4, closed=False)
    return wrap_svg("\n".join([
        sketch_shape(orb, rng, fill="#22A7C9", stroke=INK_HEX, stroke_w=2.2),
        sketch_shape(wobbly_ellipse_pts(24, 24, 10.5, 10.5, rng, 14, 0.35), rng, fill="#5CE1E6", stroke=None, stroke_w=0, double_ink=False),
        sketch_shape(swirl, rng, fill=None, stroke=SUGAR_WHITE_HEX, stroke_w=2.6, closed=False, double_ink=False),
        f'<circle cx="18" cy="18" r="2.6" fill="{SUGAR_WHITE_HEX}"/>',
    ]), 48, 48)


def svg_icon_spec_campana(seed: int = 0) -> str:
    """R4C2 Tolling Arch — gothic bronze bell with blue sonic shockwave rings (48x48)."""
    rng = random.Random(7212 + seed)
    bell = wobbly_poly_pts([(24, 10), (32, 14), (35, 29), (39, 35), (9, 35), (13, 29), (16, 14)], rng, 2, 0.4)
    w_l = wobbly_poly_pts([(6, 17), (3.5, 24), (6, 31)], rng, 2, 0.35, closed=False)
    w_r = wobbly_poly_pts([(42, 17), (44.5, 24), (42, 31)], rng, 2, 0.35, closed=False)
    return wrap_svg("\n".join([
        sketch_shape(w_l, rng, fill=None, stroke=TURQUOISE_HEX, stroke_w=3.0, closed=False, double_ink=False),
        sketch_shape(w_r, rng, fill=None, stroke=TURQUOISE_HEX, stroke_w=3.0, closed=False, double_ink=False),
        sketch_shape(wobbly_ellipse_pts(24, 37, 4.2, 3.8, rng, 10, 0.25), rng, fill="#595238", stroke=INK_HEX, stroke_w=1.7, double_ink=False),
        sketch_shape(bell, rng, fill="#A69C68", stroke=INK_HEX, stroke_w=2.3),
        sketch_line(17, 30, 31, 30, rng, stroke=YELLOW_HEX, stroke_w=1.8, wobble=0.2),
    ]), 48, 48)


WORLD_ART_FNS: dict[str, Callable[[int], str]] = {
    # Props & Board Elements
    "prop_cactus": svg_prop_cactus,
    "prop_cow_skull": svg_prop_cow_skull,
    "prop_marigold": svg_prop_marigold,
    "prop_tombstone": svg_prop_tombstone,
    "prop_candle": svg_prop_candle,
    "prop_cross": svg_prop_cross,
    "prop_aztec_totem": svg_prop_aztec_totem,
    "prop_obsidian_brazier": svg_prop_obsidian_brazier,
    "prop_fiesta_lantern": svg_prop_fiesta_lantern,
    "prop_colonial_arch": svg_prop_colonial_arch,
    "spot_pad": svg_spot_pad,
    "ofrenda_gate": svg_ofrenda_gate,
    "ofrenda_gate_front": svg_ofrenda_gate_front,
    "papel_banner": svg_papel_banner,
    "sand_mound": svg_sand_mound,
    "contract_seal": svg_contract_seal,
    # UI & Radial Menu Icons
    "icon_heart": svg_icon_heart,
    "icon_coin": svg_icon_coin,
    "icon_skull": svg_icon_skull,
    "icon_lock": svg_icon_lock,
    "icon_sell": svg_icon_sell,
    "icon_rally": svg_icon_rally,
    "icon_meteor": svg_icon_meteor,
    "icon_militia": svg_icon_militia,
    "icon_star": svg_icon_star,
    "icon_star_empty": svg_icon_star_empty,
    "icon_pause": svg_icon_pause,
    "icon_play": svg_icon_play,
    "icon_upgrade": svg_icon_upgrade,
    "icon_sound_on": svg_icon_sound_on,
    "icon_sound_off": svg_icon_sound_off,
    "icon_flag_desert": svg_icon_flag_desert,
    "icon_flag_night": svg_icon_flag_night,
    "icon_flag_boss": svg_icon_flag_boss,
    "icon_flag_done": svg_icon_flag_done,
    "icon_flag_medium": svg_icon_flag_medium,
    "icon_flag_hard": svg_icon_flag_hard,
    "icon_flag_locked": svg_icon_flag_locked,
    "icon_bull": svg_icon_bull,
    # Radial tower / upgrade / specialization icons (Mexican & Dia de los Muertos themed)
    "icon_tw_archer": svg_icon_tw_archer,
    "icon_tw_barracks": svg_icon_tw_barracks,
    "icon_tw_mage": svg_icon_tw_mage,
    "icon_tw_artillery": svg_icon_tw_artillery,
    "icon_up_archer": svg_icon_up_archer,
    "icon_up_barracks": svg_icon_up_barracks,
    "icon_up_mage": svg_icon_up_mage,
    "icon_up_artillery": svg_icon_up_artillery,
    "icon_spec_musketeers": svg_icon_spec_musketeers,
    "icon_spec_mariachi": svg_icon_spec_mariachi,
    "icon_spec_papel": svg_icon_spec_papel,
    "icon_spec_luchador": svg_icon_spec_luchador,
    "icon_spec_charro": svg_icon_spec_charro,
    "icon_spec_xolo": svg_icon_spec_xolo,
    "icon_spec_catrina": svg_icon_spec_catrina,
    "icon_spec_copal": svg_icon_spec_copal,
    "icon_spec_candle": svg_icon_spec_candle,
    "icon_spec_castillo": svg_icon_spec_castillo,
    "icon_spec_pinata": svg_icon_spec_pinata,
    "icon_spec_campana": svg_icon_spec_campana,
}
