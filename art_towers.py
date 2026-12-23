"""Procedural hand-drawn isometric Dia de los Muertos SVG generators for all 12 base tiers & 12 specializations."""

from __future__ import annotations

import math
import random
from typing import Callable

from art_core import (
    sketch_calavera_skull,
    sketch_line,
    sketch_marigold,
    sketch_shape,
    wobbly_ellipse_pts,
    wobbly_poly_pts,
    wobbly_rect_pts,
    wrap_svg,
)

# Isometric warm-ink & watercolor palette matching the Calavera Bastion reference sheet
_INK_WARM = "#2B1D16"
_INK_STONE = "#2B2118"
_INK_IRON = "#1D1B29"
_INK_SEA = "#0E2433"
_INK_AZTEC = "#1B2422"
_INK_VOID = "#1A1426"

_BONE = "#F3E8D2"
_SAND_TOP = "#EAD7B7"
_SAND_SIDE = "#C7AA82"
_STONE_TOP = "#C7C0B8"
_STONE_SIDE = "#8F8780"
_DARK_STONE_TOP = "#6B7074"
_DARK_STONE_SIDE = "#454A4F"
_ADOBE_L = "#D9946A"
_ADOBE_R = "#B66F48"
_ADOBE_TOP = "#E8B088"
_WOOD_L = "#966037"
_WOOD_D = "#663D20"
_GOLD = "#F0C042"
_GOLD_BRIGHT = "#FFE169"
_MARIGOLD = "#F59E0B"
_RUST_RED = "#B83A2D"
_TURQ = "#2AB7B7"
_JADE = "#3FD1A5"
_PURPLE = "#7B3FA0"
_MAGENTA = "#E03888"


def _iso_pad(
    rng: random.Random,
    top_col: str = _SAND_TOP,
    side_col: str = _SAND_SIDE,
    ink: str = _INK_WARM,
    cy: float = 69.0,
) -> str:
    """Grounded isometric rounded-diamond pedestal base matching the reference sheet."""
    parts = [
        sketch_shape(
            wobbly_ellipse_pts(32, cy + 5.5, 27.0, 9.0, rng, 18, 0.45),
            rng, fill="#593F2B", fill_opacity=0.28, stroke=None, stroke_w=0, double_ink=False,
        ),
        sketch_shape(
            wobbly_poly_pts([(6, cy + 2), (32, cy + 10.5), (58, cy + 2), (58, cy - 1.5), (32, cy + 6.5), (6, cy - 1.5)], rng, 2, 0.35),
            rng, fill=side_col, stroke=ink, stroke_w=1.8, double_ink=False,
        ),
        sketch_shape(
            wobbly_poly_pts([(6, cy - 1.5), (32, cy - 10.0), (58, cy - 1.5), (32, cy + 6.5)], rng, 2, 0.4),
            rng, fill=top_col, stroke=ink, stroke_w=1.9, double_ink=False,
        ),
    ]
    return "\n".join(parts)


def _iso_box(
    cx: float,
    bottom_y: float,
    rx: float,
    ry: float,
    h: float,
    rng: random.Random,
    top_c: str,
    left_c: str,
    right_c: str,
    ink: str = _INK_WARM,
    stroke_w: float = 1.7,
) -> str:
    """Draw a clean 3D isometric rectangular prism centered at (cx, bottom_y)."""
    top_y = bottom_y - h
    left_face = wobbly_poly_pts(
        [(cx - rx, top_y), (cx, top_y + ry), (cx, bottom_y + ry), (cx - rx, bottom_y)],
        rng, 2, 0.3,
    )
    right_face = wobbly_poly_pts(
        [(cx, top_y + ry), (cx + rx, top_y), (cx + rx, bottom_y), (cx, bottom_y + ry)],
        rng, 2, 0.3,
    )
    top_face = wobbly_poly_pts(
        [(cx - rx, top_y), (cx, top_y - ry), (cx + rx, top_y), (cx, top_y + ry)],
        rng, 2, 0.3,
    )
    return "\n".join([
        sketch_shape(left_face, rng, fill=left_c, stroke=ink, stroke_w=stroke_w, double_ink=False),
        sketch_shape(right_face, rng, fill=right_c, stroke=ink, stroke_w=stroke_w, double_ink=False),
        sketch_shape(top_face, rng, fill=top_c, stroke=ink, stroke_w=stroke_w, double_ink=False),
    ])


def _op_skeleton(
    cx: float,
    cy: float,
    rng: random.Random,
    body_col: str = _RUST_RED,
    hat: str | None = None,
    hat_col: str = "#D9AE59",
    weapon: str | None = None,
    ink: str = _INK_WARM,
    scale: float = 1.0,
) -> str:
    """Compact expressive calavera operator tending a tower (archer, gunner, priest, engineer)."""
    s = scale
    parts = []
    # Cloak / tunic body
    body = wobbly_poly_pts(
        [(cx - 4.2 * s, cy + 5 * s), (cx + 4.2 * s, cy + 5 * s), (cx + 3.2 * s, cy - 2 * s), (cx - 3.2 * s, cy - 2 * s)],
        rng, 1, 0.25,
    )
    parts.append(sketch_shape(body, rng, fill=body_col, stroke=ink, stroke_w=1.3, double_ink=False))
    if hat == "bandolier":
        parts.append(sketch_line(cx - 3 * s, cy - 1 * s, cx + 3 * s, cy + 4 * s, rng, stroke=_GOLD, stroke_w=1.3, wobble=0.15))
    # Hood behind skull if mystic priest
    if hat == "hood":
        hood = wobbly_ellipse_pts(cx, cy - 5.2 * s, 5.2 * s, 5.2 * s, rng, 10, 0.25)
        parts.append(sketch_shape(hood, rng, fill=body_col, stroke=ink, stroke_w=1.3, double_ink=False))
    # Crisp skull head
    parts.append(sketch_calavera_skull(cx, cy - 5.0 * s, 0.48 * s, rng, fill=_BONE, accent=body_col, stroke=ink))
    # Headgear
    if hat in ("sombrero", "bandolier"):
        brim = wobbly_ellipse_pts(cx, cy - 8.5 * s, 7.6 * s, 2.2 * s, rng, 10, 0.25)
        crown = wobbly_poly_pts(
            [(cx - 3.5 * s, cy - 8.5 * s), (cx + 3.5 * s, cy - 8.5 * s), (cx + 2.2 * s, cy - 12.2 * s), (cx - 2.2 * s, cy - 12.2 * s)],
            rng, 1, 0.2,
        )
        parts.append(sketch_shape(brim, rng, fill=hat_col, stroke=ink, stroke_w=1.2, double_ink=False))
        parts.append(sketch_shape(crown, rng, fill=hat_col, stroke=ink, stroke_w=1.2, double_ink=False))
    elif hat == "bandana":
        parts.append(sketch_line(cx - 4.2 * s, cy - 7.5 * s, cx + 4.2 * s, cy - 7.5 * s, rng, stroke=hat_col, stroke_w=2.4, wobble=0.2))
        parts.append(sketch_line(cx + 3.5 * s, cy - 7.5 * s, cx + 7.0 * s, cy - 5.8 * s, rng, stroke=hat_col, stroke_w=1.8, wobble=0.2))
    elif hat == "goggles":
        parts.append(f'<circle cx="{cx - 1.8 * s:.1f}" cy="{cy - 5.5 * s:.1f}" r="{1.6 * s:.1f}" fill="#58D6E8" stroke="{_GOLD}" stroke-width="1.0"/>')
        parts.append(f'<circle cx="{cx + 1.8 * s:.1f}" cy="{cy - 5.5 * s:.1f}" r="{1.6 * s:.1f}" fill="#58D6E8" stroke="{_GOLD}" stroke-width="1.0"/>')
    elif hat == "feather":
        parts.append(sketch_line(cx, cy - 9 * s, cx - 2 * s, cy - 13.5 * s, rng, stroke=_TURQ, stroke_w=2.0, wobble=0.2))
        parts.append(sketch_line(cx, cy - 9 * s, cx + 2.5 * s, cy - 13.2 * s, rng, stroke=_GOLD, stroke_w=2.0, wobble=0.2))
    # Weapon / tool
    if weapon == "bow":
        parts.append(sketch_shape([(cx + 3.5 * s, cy - 6 * s), (cx + 7.2 * s, cy - 1 * s), (cx + 3.5 * s, cy + 4 * s)], rng, fill=None, stroke=_WOOD_D, stroke_w=1.5, closed=False, double_ink=False))
        parts.append(sketch_line(cx + 3.5 * s, cy - 6 * s, cx + 3.5 * s, cy + 4 * s, rng, stroke=_BONE, stroke_w=0.9, wobble=0.1))
    elif weapon == "rifle":
        parts.append(sketch_line(cx + 1 * s, cy - 1 * s, cx + 15 * s, cy - 2.5 * s, rng, stroke="#3D3734", stroke_w=2.6, wobble=0.15))
        parts.append(sketch_line(cx - 1 * s, cy + 0.5 * s, cx + 5 * s, cy - 0.5 * s, rng, stroke=_WOOD_L, stroke_w=2.4, wobble=0.15))
    elif weapon == "staff":
        parts.append(sketch_line(cx + 5 * s, cy + 5 * s, cx + 6 * s, cy - 10 * s, rng, stroke=_WOOD_L, stroke_w=1.6, wobble=0.2))
        parts.append(f'<circle cx="{cx + 6 * s:.1f}" cy="{cy - 11 * s:.1f}" r="{2.1 * s:.1f}" fill="{_GOLD_BRIGHT}" stroke="{ink}" stroke-width="0.9"/>')
    elif weapon == "torch":
        parts.append(sketch_line(cx + 4.5 * s, cy + 3 * s, cx + 6.5 * s, cy - 5 * s, rng, stroke=_WOOD_D, stroke_w=1.7, wobble=0.15))
        parts.append(f'<circle cx="{cx + 6.8 * s:.1f}" cy="{cy - 6.8 * s:.1f}" r="{2.4 * s:.1f}" fill="{_MARIGOLD}"/>')
        parts.append(f'<circle cx="{cx + 6.8 * s:.1f}" cy="{cy - 7.0 * s:.1f}" r="{1.2 * s:.1f}" fill="{_GOLD_BRIGHT}"/>')
    return "\n".join(parts)


# ===========================================================================
# 1. BONE ARCHER WATCH (T1, T2, T3 + Sniper Watch, Lantern Bolt, Disc Spinner)
# ===========================================================================

def svg_archer_t(tier: int, seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(1000 + tier * 37 + f)
    parts = [_iso_pad(rng)]
    if tier == 1:
        # R1C1: Wooden stilt watchtower + canopy + 1 skeleton archer inside
        for lx, ly in ((20, 66), (44, 66), (32, 71), (32, 57)):
            parts.append(sketch_line(lx, ly, lx, ly - 24, rng, stroke=_WOOD_D, stroke_w=3.2, wobble=0.35))
        parts.append(sketch_line(20, 62, 32, 55, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.25))
        parts.append(sketch_line(44, 62, 32, 55, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.25))
        parts.append(_iso_box(32, 44, 14, 5.5, 4, rng, "#C99663", _WOOD_L, _WOOD_D))
        parts.append(_op_skeleton(32, 34, rng, body_col=_RUST_RED, weapon="bow", scale=0.92))
        # Wooden railing & slanted canopy roof
        parts.append(_iso_box(32, 41, 14, 5.2, 6, rng, "none", _WOOD_L, _WOOD_D, stroke_w=1.4))
        for px, py in ((19, 36), (45, 36), (32, 41), (32, 30)):
            parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=2.1, wobble=0.25))
        roof = wobbly_poly_pts([(15, 22), (32, 14), (49, 21), (32, 27)], rng, 2, 0.4)
        parts.append(sketch_shape(roof, rng, fill="#8C5932", stroke=_INK_WARM, stroke_w=1.9))
    elif tier == 2:
        # R1C2: Rounded adobe watchtower + white cloth canopy + 2 skeleton archers
        body = wobbly_poly_pts([(17, 65), (19, 40), (45, 40), (47, 65), (32, 71)], rng, 2, 0.5)
        parts.append(sketch_shape(body, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=2.0))
        shade = wobbly_poly_pts([(33, 40), (45, 40), (47, 65), (33, 70)], rng, 2, 0.35)
        parts.append(sketch_shape(shade, rng, fill=_ADOBE_R, fill_opacity=0.65, stroke=None, stroke_w=0, double_ink=False))
        # Arched doorway & tiny firing slits
        door = wobbly_poly_pts([(35, 68), (42, 65), (42, 56), (38.5, 53), (35, 56)], rng, 1, 0.25)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(f'<circle cx="24" cy="51" r="2.2" fill="#4A2B1D"/>')
        parts.append(f'<circle cx="29" cy="53" r="2.2" fill="#4A2B1D"/>')
        # 2 skeleton archers standing inside parapet
        parts.append(_op_skeleton(26, 36, rng, body_col="#4E5860", weapon="bow", scale=0.82))
        parts.append(_op_skeleton(38, 36, rng, body_col=_RUST_RED, weapon="bow", scale=0.82))
        # Parapet rim + 4 poles + pale sun canopy
        rim = wobbly_ellipse_pts(32, 40, 14.5, 5.2, rng, 14, 0.35)
        parts.append(sketch_shape(rim, rng, fill="none", stroke=_ADOBE_TOP, stroke_w=3.2, double_ink=False))
        parts.append(sketch_shape(rim, rng, fill="none", stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        for px, py in ((19, 39), (45, 39), (25, 35), (39, 35)):
            parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=1.8, wobble=0.25))
        canopy = wobbly_poly_pts([(17, 23), (32, 16), (47, 23), (32, 28)], rng, 2, 0.45)
        parts.append(sketch_shape(canopy, rng, fill="#F4EAD4", stroke=_INK_WARM, stroke_w=1.7))
    else:
        # R1C3: Crenellated adobe/stone bastion + pennant banner + marigold garland + 2 ADDED skeleton archers!
        parts.append(_iso_box(32, 62, 16, 7.0, 26, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Arched door & marigold garland across front
        door = wobbly_poly_pts([(29, 68), (35, 66), (35, 56), (32, 53), (29, 56)], rng, 1, 0.25)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        for mx, my in ((21, 47), (26, 50), (32, 51), (38, 49), (43, 46)):
            parts.append(sketch_marigold(mx, my, 2.7, rng, _MARIGOLD))
        # 2 Skeleton archers on battlements (explicitly added per user request!)
        parts.append(_op_skeleton(25, 31, rng, body_col=_RUST_RED, hat="bandana", hat_col=_MARIGOLD, weapon="bow", scale=0.80))
        parts.append(_op_skeleton(39, 31, rng, body_col=_TURQ, hat="bandana", hat_col=_GOLD, weapon="bow", scale=0.80))
        # Crenellation merlons along front rim
        for mx, my in ((18, 35), (25, 38), (32, 40), (39, 38), (46, 35)):
            parts.append(sketch_shape(wobbly_rect_pts(mx - 2.6, my - 5, 5.2, 5.5, rng, 0.25), rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        # Tall pennant pole with banner
        parts.append(sketch_line(32, 31, 32, 8, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.2))
        wave = 1.2 if f else -0.8
        flag = wobbly_poly_pts([(32, 9), (42 + wave, 11), (41 + wave, 20), (32, 18)], rng, 1, 0.3)
        parts.append(sketch_shape(flag, rng, fill="#EDE0C2", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(sketch_line(35, 13, 39 + wave * 0.5, 15, rng, stroke=_RUST_RED, stroke_w=1.5, wobble=0.15))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_musketeers(seed: int = 0) -> str:
    """R3C1: Sniper Watch — tall stone watchtower, white canopy, marigold crest & skeleton rifleman."""
    rng = random.Random(1101 + seed % 2)
    parts = [_iso_pad(rng)]
    # Tall pale sandstone tower body
    parts.append(_iso_box(32, 62, 13.5, 6.2, 29, rng, "#DFD3BF", "#CFC2AC", "#A89B86"))
    # Arched doorway + crenellations
    door = wobbly_poly_pts([(29, 67), (35, 65), (35, 57), (32, 54), (29, 57)], rng, 1, 0.2)
    parts.append(sketch_shape(door, rng, fill="#4A3C32", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    # Skeleton sniper aiming long rifle
    parts.append(_op_skeleton(29, 32, rng, body_col="#5C4430", hat="bandana", hat_col=_RUST_RED, weapon="rifle", scale=0.90))
    for mx, my in ((20, 34), (27, 37), (34, 37), (42, 34)):
        parts.append(sketch_shape(wobbly_rect_pts(mx - 2.4, my - 4.5, 4.8, 5.0, rng, 0.2), rng, fill="#DFD3BF", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    # White canopy with marigold finial
    for px, py in ((21, 31), (43, 31)):
        parts.append(sketch_line(px, py, px, py - 14, rng, stroke=_WOOD_D, stroke_w=1.7, wobble=0.2))
    canopy = wobbly_poly_pts([(17, 19), (32, 9), (47, 19), (32, 22)], rng, 2, 0.35)
    parts.append(sketch_shape(canopy, rng, fill="#F5EFE2", stroke=_INK_WARM, stroke_w=1.7))
    parts.append(sketch_marigold(32, 8, 4.2, rng, _MARIGOLD))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_mariachi(seed: int = 0) -> str:
    """R4C1: Lantern Bolt — dark wrought-iron octagonal turret, hanging lamp & skeleton lantern-keeper."""
    f = seed % 2
    rng = random.Random(1102 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_IRON)]
    # Dark wrought-iron octagonal body
    parts.append(_iso_box(32, 62, 14, 6.2, 28, rng, "#5A5F6E", "#4A4E5C", "#313542", ink=_INK_IRON))
    # Glowing gothic arched windows
    win_l = wobbly_poly_pts([(21, 56), (28, 59), (28, 45), (24.5, 41), (21, 44)], rng, 1, 0.2)
    win_r = wobbly_poly_pts([(36, 59), (43, 56), (43, 44), (39.5, 41), (36, 45)], rng, 1, 0.2)
    parts.append(sketch_shape(win_l, rng, fill="#2A2D38", stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    parts.append(sketch_shape(win_r, rng, fill="#F5B700", fill_opacity=0.82, stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    # Added skeleton lantern crossbowman peeking inside right arch
    parts.append(_op_skeleton(39.5, 51, rng, body_col="#2D303A", hat="hood", weapon="bow", ink=_INK_IRON, scale=0.76))
    # Pointed iron cupola roof + finial
    roof = wobbly_poly_pts([(16, 35), (32, 12), (48, 35), (32, 41)], rng, 2, 0.35)
    parts.append(sketch_shape(roof, rng, fill="#3D4250", stroke=_INK_IRON, stroke_w=1.9))
    parts.append(sketch_line(32, 12, 32, 6, rng, stroke=_INK_IRON, stroke_w=2.0, wobble=0.15))
    # Hanging amber oil lantern on side bracket
    sway = 1.0 if f else -0.8
    parts.append(sketch_line(46, 38, 53, 39, rng, stroke=_INK_IRON, stroke_w=1.8, wobble=0.15))
    parts.append(sketch_line(53, 39, 53 + sway, 45, rng, stroke=_INK_IRON, stroke_w=1.2, wobble=0.1))
    lamp = wobbly_rect_pts(50 + sway, 45, 6, 7.5, rng, 0.25)
    parts.append(sketch_shape(lamp, rng, fill="#FFD166", stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_papel(seed: int = 0) -> str:
    """R4C5: Disc Spinner — colorful fiesta gazebo with papel picado, side pinwheel & skeleton operator."""
    f = seed % 2
    rng = random.Random(1103 + f)
    parts = [_iso_pad(rng, top_col="#F2E2D2", side_col="#D4B5A0", ink=_INK_VOID)]
    # Colorful hexagonal kiosk base
    parts.append(_iso_box(32, 63, 17, 7.0, 14, rng, "#FAF3E0", _MAGENTA, "#9E2A6B", ink=_INK_VOID))
    # Wooden support pillars + ADDED festive skeleton operator inside kiosk
    for px in (18, 26, 38, 46):
        parts.append(sketch_line(px, 51, px, 35, rng, stroke=_GOLD, stroke_w=2.0, wobble=0.2))
    parts.append(_op_skeleton(31, 45, rng, body_col=_TURQ, hat="sombrero", hat_col=_MAGENTA, scale=0.82))
    # Ornate marigold gazebo roof
    roof = wobbly_poly_pts([(13, 36), (32, 20), (51, 36), (32, 42)], rng, 2, 0.4)
    parts.append(sketch_shape(roof, rng, fill=_MARIGOLD, stroke=_INK_VOID, stroke_w=1.9))
    # Papel picado pennant strings fluttering above roof
    parts.append(sketch_line(14, 15, 50, 15, rng, stroke=_INK_VOID, stroke_w=1.3, wobble=0.4))
    for i, col in enumerate((_MAGENTA, _TURQ, _GOLD_BRIGHT, "#43AA8B", _PURPLE)):
        fx = 16 + i * 6.8
        flag = wobbly_poly_pts([(fx, 15), (fx + 5.8, 15), (fx + 5.8, 22), (fx + 2.9, 19.5), (fx, 22)], rng, 1, 0.2)
        parts.append(sketch_shape(flag, rng, fill=col, stroke=_INK_VOID, stroke_w=1.0, double_ink=False))
    # Spinning multicolor pinwheel mounted on right side
    wx, wy = 49, 55
    rot = 0.45 if f else 0.0
    for i, col in enumerate((_MAGENTA, _TURQ, _GOLD_BRIGHT, "#43AA8B")):
        a = rot + i * (math.pi * 0.5)
        blade = [(wx, wy), (wx + math.cos(a) * 7.5, wy + math.sin(a) * 7.5), (wx + math.cos(a + 0.65) * 6.5, wy + math.sin(a + 0.65) * 6.5)]
        parts.append(sketch_shape(blade, rng, fill=col, stroke=_INK_VOID, stroke_w=1.1, double_ink=False))
    parts.append(f'<circle cx="{wx}" cy="{wy}" r="2.0" fill="{_BONE}" stroke="{_INK_VOID}" stroke-width="1.0"/>')
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 2. PILGRIM GUARDHOUSE (T1, T2, T3 + Jaguar Lodge, Lasso Corral, Tidewarden Dock)
# ===========================================================================

def svg_barracks_t(tier: int, seed: int = 0) -> str:
    rng = random.Random(2000 + tier * 41 + seed % 2)
    parts = [_iso_pad(rng)]
    if tier == 1:
        # R1C4: Circular wooden palisade stockade with tiny skull gate emblem
        for px, py, h in ((14, 62, 18), (19, 64, 19), (24, 66, 20), (39, 66, 20), (44, 64, 19), (49, 62, 18), (20, 54, 17), (26, 52, 17), (32, 51, 17), (38, 52, 17), (44, 54, 17)):
            stake = wobbly_poly_pts([(px - 2.3, py), (px + 2.3, py), (px + 2.0, py - h + 4), (px, py - h), (px - 2.0, py - h + 4)], rng, 1, 0.25)
            parts.append(sketch_shape(stake, rng, fill=_WOOD_L if py > 58 else _WOOD_D, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        # Double wooden front gate + skull badge
        gate = wobbly_rect_pts(27, 52, 10, 15, rng, 0.3)
        parts.append(sketch_shape(gate, rng, fill="#7D4F2B", stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        parts.append(sketch_line(32, 52, 32, 67, rng, stroke=_INK_WARM, stroke_w=1.3, wobble=0.15))
        parts.append(sketch_calavera_skull(32, 48, 0.48, rng, _BONE, _RUST_RED, stroke=_INK_WARM))
    elif tier == 2:
        # R1C5: Adobe hut with golden thatched straw roof & hanging lantern
        parts.append(_iso_box(32, 62, 17, 7.2, 17, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        door = wobbly_rect_pts(35, 53, 8, 14, rng, 0.25)
        parts.append(sketch_shape(door, rng, fill="#4E3120", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        # Thick golden straw thatch roof
        roof = wobbly_poly_pts([(11, 47), (25, 31), (42, 30), (54, 46), (34, 52)], rng, 3, 0.65)
        parts.append(sketch_shape(roof, rng, fill="#DFB658", stroke=_INK_WARM, stroke_w=1.9))
        for rx in (19, 27, 35, 43):
            parts.append(sketch_line(rx, 35, rx - 2, 47, rng, stroke="#B58B34", stroke_w=1.3, wobble=0.35))
        # Small hanging lantern on right eave
        parts.append(sketch_shape(wobbly_rect_pts(49, 49, 4.5, 6, rng, 0.2), rng, fill=_GOLD_BRIGHT, stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
    else:
        # R1C6: Fortified adobe guardhouse with shield crest, iron barred gate & marigold garland
        parts.append(_iso_box(32, 62, 17, 7.5, 24, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Recessed roof parapet
        inner = wobbly_poly_pts([(20, 38), (32, 33), (44, 38), (32, 43)], rng, 1, 0.25)
        parts.append(sketch_shape(inner, rng, fill="#B87A52", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        # Iron-barred archway gate on right face
        gate = wobbly_poly_pts([(36, 67), (45, 63), (45, 52), (40.5, 49), (36, 52)], rng, 1, 0.2)
        parts.append(sketch_shape(gate, rng, fill="#3D261C", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        for gx in (38.5, 41, 43.2):
            parts.append(sketch_line(gx, 51, gx, 65, rng, stroke="#8B8D94", stroke_w=1.2, wobble=0.1))
        # Shield emblem on left wall + garland on right
        shield = wobbly_poly_pts([(20, 49), (26, 51), (25, 59), (22.5, 62), (20, 58)], rng, 1, 0.2)
        parts.append(sketch_shape(shield, rng, fill="#A87A50", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        for mx, my in ((37, 45), (41, 44), (45, 42)):
            parts.append(sketch_marigold(mx, my, 2.3, rng, _MARIGOLD))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_charro(seed: int = 0) -> str:
    """R3C2: Lasso Corral — adobe ranch enclosure with cloth awning, coiled ropes & cactus."""
    rng = random.Random(2102 + seed % 2)
    parts = [_iso_pad(rng)]
    # Low adobe corral walls (open isometric yard)
    back_l = wobbly_poly_pts([(13, 56), (32, 48), (32, 57), (13, 64)], rng, 2, 0.35)
    back_r = wobbly_poly_pts([(32, 48), (51, 56), (51, 64), (32, 57)], rng, 2, 0.35)
    parts.append(sketch_shape(back_l, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    parts.append(sketch_shape(back_r, rng, fill=_ADOBE_R, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    # Tiny saguaro cactus on right corner
    parts.append(sketch_shape(wobbly_rect_pts(44, 41, 4.5, 13, rng, 0.25), rng, fill="#4E9456", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    parts.append(sketch_line(48.5, 47, 51.5, 45, rng, stroke="#4E9456", stroke_w=2.4, wobble=0.15))
    # Wooden posts + draped terracotta shade awning
    for px, py in ((16, 56), (32, 49), (26, 62), (40, 56)):
        parts.append(sketch_line(px, py, px, py - 19, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.25))
    awning = wobbly_poly_pts([(14, 37), (33, 28), (43, 36), (25, 44)], rng, 2, 0.45)
    parts.append(sketch_shape(awning, rng, fill="#B5653B", stroke=_INK_WARM, stroke_w=1.8))
    # Front fence rails + coiled rope lassos
    parts.append(sketch_line(14, 62, 31, 69, rng, stroke=_ADOBE_TOP, stroke_w=3.2, wobble=0.3))
    parts.append(sketch_line(35, 69, 50, 62, rng, stroke=_WOOD_L, stroke_w=2.6, wobble=0.3))
    parts.append(f'<ellipse cx="22" cy="65" rx="4.2" ry="5.0" fill="none" stroke="{_GOLD}" stroke-width="2.0"/>')
    parts.append(f'<ellipse cx="34" cy="56" rx="4.5" ry="2.5" fill="none" stroke="{_GOLD}" stroke-width="1.8"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_luchador(seed: int = 0) -> str:
    """R3C6: Jaguar Lodge — Aztec stepped pyramid shrine with carved jaguar head, turquoise plume & spears."""
    rng = random.Random(2101 + seed % 2)
    parts = [_iso_pad(rng, top_col="#D8CEB6", side_col="#A69B84", ink=_INK_AZTEC)]
    # 3-stepped Aztec limestone pyramid
    parts.append(_iso_box(32, 62, 20, 8.2, 8, rng, "#DCD0B4", "#C9BC9E", "#A4977C", ink=_INK_AZTEC, stroke_w=1.5))
    parts.append(_iso_box(32, 53, 15, 6.2, 8, rng, "#E2D7BE", "#CEC1A3", "#A99B80", ink=_INK_AZTEC, stroke_w=1.5))
    parts.append(_iso_box(32, 44, 10, 4.4, 9, rng, "#E8DEC6", "#D4C7AA", "#AE9F84", ink=_INK_AZTEC, stroke_w=1.6))
    # Central staircase on right face
    stair = wobbly_poly_pts([(34, 45), (41, 42), (48, 63), (38, 68)], rng, 2, 0.3)
    parts.append(sketch_shape(stair, rng, fill="#D5C8AC", stroke=_INK_AZTEC, stroke_w=1.4, double_ink=False))
    for sy in (49, 54, 59, 64):
        parts.append(sketch_line(35 + (sy - 49) * 0.25, sy, 42 + (sy - 49) * 0.3, sy - 2.5, rng, stroke=_INK_AZTEC, stroke_w=1.1, wobble=0.1))
    # Carved golden jaguar head on left flank + dark maw
    jag = wobbly_ellipse_pts(22, 53, 6.8, 5.8, rng, 12, 0.4)
    parts.append(sketch_shape(jag, rng, fill=_GOLD, stroke=_INK_AZTEC, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_ellipse_pts(21, 55, 3.2, 2.8, rng, 8, 0.2), rng, fill="#2A1D16", stroke=_INK_AZTEC, stroke_w=1.0, double_ink=False))
    # Ceremonial spears flanking pyramid + turquoise feather crest on roof
    parts.append(sketch_line(13, 60, 11, 35, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
    parts.append(sketch_line(51, 60, 54, 36, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
    for ang, col in ((-0.55, _TURQ), (-0.2, _JADE), (0.15, _TURQ), (0.5, "#1E7A68")):
        fx = 32 + math.sin(ang) * 11
        fy = 27 - math.cos(ang) * 11
        parts.append(sketch_line(32, 31, fx, fy, rng, stroke=col, stroke_w=3.2, wobble=0.25))
        parts.append(sketch_line(32, 31, fx, fy, rng, stroke=_INK_AZTEC, stroke_w=1.1, wobble=0.2))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_xolo(seed: int = 0) -> str:
    """R4C3: Tidewarden Dock — limestone cenote pool, wooden plank pier, rope bollards & shell."""
    f = seed % 2
    rng = random.Random(2103 + f)
    parts = [_iso_pad(rng, top_col="#C6D4D6", side_col="#879BA1", ink=_INK_SEA)]
    # Glowing turquoise cenote water basin
    pool = wobbly_poly_pts([(11, 67), (32, 60), (53, 67), (32, 74)], rng, 2, 0.4)
    parts.append(sketch_shape(pool, rng, fill="#58C4D4", stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    # Limestone back wall & giant pearl shell ornament
    parts.append(_iso_box(23, 61, 10, 4.6, 13, rng, "#C2CBCF", "#A6B4BA", "#7C8E96", ink=_INK_SEA, stroke_w=1.6))
    shell = wobbly_ellipse_pts(20, 46, 5.2, 4.2, rng, 10, 0.35)
    parts.append(sketch_shape(shell, rng, fill="#E8DFCE", stroke=_INK_SEA, stroke_w=1.3, double_ink=False))
    # Wooden plank pier extending over water
    deck = wobbly_poly_pts([(22, 60), (36, 54), (50, 61), (36, 68)], rng, 2, 0.3)
    parts.append(sketch_shape(deck, rng, fill="#9C6B43", stroke=_INK_SEA, stroke_w=1.7, double_ink=False))
    for i in range(3):
        t = (i + 1) / 4.0
        parts.append(sketch_line(22 + 14 * t, 60 - 6 * t, 36 + 14 * t, 68 - 7 * t, rng, stroke=_WOOD_D, stroke_w=1.2, wobble=0.15))
    # Dock pilings & rope railing
    for px, py in ((27, 63), (36, 68), (49, 61), (39, 55)):
        parts.append(sketch_line(px, py + 4, px, py - 9, rng, stroke=_WOOD_D, stroke_w=2.8, wobble=0.2))
    parts.append(sketch_line(36, 60, 49, 54, rng, stroke="#D9C398", stroke_w=1.6, wobble=0.4))
    parts.append(sketch_line(27, 56, 39, 49, rng, stroke="#D9C398", stroke_w=1.6, wobble=0.4))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 3. INCENSE SHRINE (T1, T2, T3 + Helio Spire, Spirit Prism, Soul Guillotine)
# ===========================================================================

def svg_mage_t(tier: int, seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3000 + tier * 43 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_STONE)]
    glow_r = 1.15 if f else 0.95
    if tier == 1:
        # R2C1: Low stepped stone altar, lone vigil candle, marigold petal pile + small hooded acolyte
        parts.append(_iso_box(28, 65, 13, 5.5, 9, rng, "#D4CEC6", "#B6AEA4", "#8E877E", ink=_INK_STONE))
        # Marigold petal pile on right
        for mx, my, col in ((40, 66, _MARIGOLD), (44, 68, "#E86F1C"), (37, 69, _GOLD_BRIGHT), (42, 64, _MARIGOLD)):
            parts.append(sketch_marigold(mx, my, 2.8, rng, col))
        # Vigil candle & flickering flame
        parts.append(sketch_shape(wobbly_rect_pts(25.5, 42, 5.5, 12, rng, 0.25), rng, fill=_BONE, stroke=_INK_STONE, stroke_w=1.4, double_ink=False))
        parts.append(f'<circle cx="28.2" cy="38" r="{5.5 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.35"/>')
        flame = wobbly_poly_pts([(28.2, 32), (31, 39), (28.2, 42), (25.4, 39)], rng, 1, 0.2)
        parts.append(sketch_shape(flame, rng, fill=_MARIGOLD, stroke=_INK_STONE, stroke_w=1.2, double_ink=False))
        # Added small mystic skeleton acolyte beside altar
        parts.append(_op_skeleton(15, 57, rng, body_col="#7A5A8C", hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    elif tier == 2:
        # R2C2: 2-tier stone altar with skull, smoking copal bowl, woven offering + hooded acolyte
        parts.append(_iso_box(32, 66, 17, 7.0, 7, rng, "#CEC7BE", "#ADA69C", "#878077", ink=_INK_STONE))
        parts.append(_iso_box(32, 57, 13, 5.2, 8, rng, "#DBD4CB", "#B8B1A7", "#918A81", ink=_INK_STONE))
        # Small glowing offering niche
        parts.append(sketch_shape(wobbly_rect_pts(33, 56, 7, 4.5, rng, 0.2), rng, fill=_RUST_RED, stroke=_INK_STONE, stroke_w=1.1, double_ink=False))
        # Skull + smoking copal bowl on top
        parts.append(sketch_calavera_skull(26, 45, 0.52, rng, _BONE, _MARIGOLD, stroke=_INK_STONE))
        bowl = wobbly_ellipse_pts(38, 45, 5.8, 3.0, rng, 10, 0.25)
        parts.append(sketch_shape(bowl, rng, fill="#7D5233", stroke=_INK_STONE, stroke_w=1.4, double_ink=False))
        sway = 1.5 if f else -1.0
        parts.append(sketch_shape([(38, 42), (35 + sway, 36), (41 - sway, 30), (38, 25)], rng, fill=None, stroke="#E6DFD2", stroke_w=2.4, closed=False, double_ink=False))
        # Added mystic skeleton acolyte
        parts.append(_op_skeleton(15, 56, rng, body_col=_PURPLE, hat="hood", weapon="staff", ink=_INK_STONE, scale=0.78))
    else:
        # R2C3: Stone archway shrine, floating glowing skull, 4 vigil candles + hooded skeleton priest
        arch = wobbly_poly_pts([(17, 64), (17, 30), (24, 18), (40, 18), (47, 30), (47, 64), (41, 64), (41, 32), (36, 24), (28, 24), (23, 32), (23, 64)], rng, 2, 0.4)
        parts.append(sketch_shape(arch, rng, fill="#B5AFA6", stroke=_INK_STONE, stroke_w=1.8))
        # Floating blazing golden skull in archway center
        parts.append(f'<circle cx="32" cy="40" r="{9.5 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.34"/>')
        parts.append(sketch_calavera_skull(32, 40, 0.72, rng, _GOLD_BRIGHT, _MARIGOLD, stroke=_INK_STONE, glow_eyes=_BONE))
        # 4 glowing candles at base
        for cx, cy in ((25, 62), (31, 64), (37, 64), (43, 62)):
            parts.append(sketch_shape(wobbly_rect_pts(cx - 1.6, cy - 8, 3.2, 8, rng, 0.15), rng, fill=_BONE, stroke=_INK_STONE, stroke_w=1.0, double_ink=False))
            parts.append(f'<circle cx="{cx}" cy="{cy - 9.5}" r="2.2" fill="{_GOLD_BRIGHT}"/>')
        # Added skeleton shrine priest standing left of arch
        parts.append(_op_skeleton(12, 57, rng, body_col=_PURPLE, hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_candle(seed: int = 0) -> str:
    """R3C3: Helio Spire — terracotta sun pylon, 3 golden rings, blazing sun orb & sun priest."""
    f = seed % 2
    rng = random.Random(3103 + f)
    parts = [_iso_pad(rng)]
    # Conical terracotta pylon base
    pylon = wobbly_poly_pts([(21, 66), (43, 66), (38, 38), (26, 38)], rng, 2, 0.4)
    parts.append(sketch_shape(pylon, rng, fill="#C96A42", stroke=_INK_WARM, stroke_w=1.9))
    door = wobbly_poly_pts([(29, 66), (35, 66), (35, 56), (32, 53), (29, 56)], rng, 1, 0.2)
    parts.append(sketch_shape(door, rng, fill="#59321F", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    # 3 golden solar rings
    for ry, rx in ((39, 10.5), (32, 13.0), (25, 11.0)):
        parts.append(sketch_shape(wobbly_ellipse_pts(32, ry, rx, 3.4, rng, 14, 0.25), rng, fill=_GOLD, stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
    # Blazing sun sphere at crown
    rad = 8.2 if f else 7.4
    parts.append(f'<circle cx="32" cy="18" r="{rad + 4:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.32"/>')
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 18, rad, rad, rng, 14, 0.3), rng, fill=_GOLD_BRIGHT, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    # Added small robed Sun Priest tending the spire
    parts.append(_op_skeleton(15, 58, rng, body_col=_MARIGOLD, hat="hood", weapon="staff", ink=_INK_WARM, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_copal(seed: int = 0) -> str:
    """R3C5: Spirit Prism — dark obsidian stepped altar, glowing jade bands, steaming cauldron & jade acolyte."""
    f = seed % 2
    rng = random.Random(3102 + f)
    parts = [_iso_pad(rng, top_col="#7C8285", side_col="#494E52", ink=_INK_AZTEC)]
    # 3 obsidian stepped tiers with glowing turquoise/jade runes
    parts.append(_iso_box(32, 64, 20, 8.0, 7, rng, "#5A6064", "#454A4F", "#2F3338", ink=_INK_AZTEC, stroke_w=1.6))
    parts.append(_iso_box(32, 55, 15, 6.0, 7, rng, "#646B70", "#4A5157", "#34393E", ink=_INK_AZTEC, stroke_w=1.6))
    parts.append(sketch_line(20, 56, 32, 61, rng, stroke=_JADE, stroke_w=2.0, wobble=0.2))
    parts.append(sketch_line(32, 61, 44, 56, rng, stroke=_TURQ, stroke_w=2.0, wobble=0.2))
    # Steaming jade obsidian cauldron on summit
    cauld = wobbly_ellipse_pts(32, 41, 9.0, 7.2, rng, 14, 0.35)
    parts.append(sketch_shape(cauld, rng, fill="#3D4347", stroke=_INK_AZTEC, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 36.5, 7.6, 2.8, rng, 12, 0.2), rng, fill=_JADE, stroke=_INK_AZTEC, stroke_w=1.3, double_ink=False))
    sway = 1.6 if f else -1.4
    parts.append(sketch_shape([(30, 34), (27 + sway, 26), (34 - sway, 18), (31, 12)], rng, fill=None, stroke="#A6F4DC", stroke_w=2.6, closed=False, double_ink=False))
    # Added jade skeleton acolyte
    parts.append(_op_skeleton(14, 55, rng, body_col="#1E7A68", hat="hood", weapon="staff", ink=_INK_AZTEC, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_catrina(seed: int = 0) -> str:
    """R4C6: Soul Guillotine — ornate gold & purple domed pavilion, hooded spirit inside & crystal finial."""
    f = seed % 2
    rng = random.Random(3101 + f)
    parts = [_iso_pad(rng, top_col="#DFD6E8", side_col="#9C8AA8", ink=_INK_VOID)]
    # Golden octagonal base + 4 slender gilded pillars
    parts.append(_iso_box(32, 65, 16, 6.6, 8, rng, _GOLD, "#C99630", "#9E7020", ink=_INK_VOID, stroke_w=1.6))
    for px in (19, 27, 37, 45):
        parts.append(sketch_line(px, 57, px, 35, rng, stroke=_GOLD, stroke_w=2.4, wobble=0.2))
    # Hooded violet soul guardian inside pavilion
    parts.append(_op_skeleton(32, 49, rng, body_col="#4E2A78", hat="hood", ink=_INK_VOID, scale=0.92))
    # Purple scalloped dome roof with gold ribs
    dome = wobbly_poly_pts([(15, 36), (19, 23), (32, 18), (45, 23), (49, 36), (32, 41)], rng, 2, 0.4)
    parts.append(sketch_shape(dome, rng, fill=_PURPLE, stroke=_INK_VOID, stroke_w=1.9))
    parts.append(sketch_line(32, 18, 24, 38, rng, stroke=_GOLD, stroke_w=1.3, wobble=0.2))
    parts.append(sketch_line(32, 18, 40, 38, rng, stroke=_GOLD, stroke_w=1.3, wobble=0.2))
    # Floating violet-turquoise crystal diamond at top
    fy = -1.2 if f else 0.8
    gem = wobbly_poly_pts([(32, 5 + fy), (36.5, 11 + fy), (32, 17 + fy), (27.5, 11 + fy)], rng, 1, 0.2)
    parts.append(sketch_shape(gem, rng, fill=_MAGENTA, stroke=_GOLD_BRIGHT, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 4. REBEL CANNON (T1, T2, T3 + Volcano Cauldron, Tolling Arch, Steam Mortar)
# ===========================================================================

def svg_artillery_t(tier: int, seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(4000 + tier * 47 + f)
    parts = [_iso_pad(rng)]
    if tier == 1:
        # R2C4: Cast-iron field cannon on spoked wooden wheels + ADDED skeleton gunner
        parts.append(_op_skeleton(18, 55, rng, body_col=_RUST_RED, hat="sombrero", weapon="torch", scale=0.82))
        # Wooden trail carriage
        parts.append(sketch_line(22, 63, 39, 54, rng, stroke=_WOOD_L, stroke_w=5.2, wobble=0.3))
        parts.append(sketch_line(22, 63, 39, 54, rng, stroke=_INK_WARM, stroke_w=1.6, wobble=0.2))
        # Cast-iron barrel
        barrel = wobbly_poly_pts([(26, 52), (43, 41), (48, 49), (32, 60)], rng, 2, 0.3)
        parts.append(sketch_shape(barrel, rng, fill="#48464C", stroke=_INK_WARM, stroke_w=1.9))
        parts.append(f'<ellipse cx="45.5" cy="45" rx="3.2" ry="4.8" transform="rotate(-32 45.5 45)" fill="#222026" stroke="{_INK_WARM}" stroke-width="1.4"/>')
        # Big spoked wooden wheel in foreground
        parts.append(sketch_shape(wobbly_ellipse_pts(31, 61, 8.8, 9.2, rng, 14, 0.35), rng, fill="#8F5930", stroke=_INK_WARM, stroke_w=1.9, double_ink=False))
        parts.append(sketch_shape(wobbly_ellipse_pts(31, 61, 5.2, 5.5, rng, 12, 0.25), rng, fill=_SAND_TOP, stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        for ang in (0, 1.05, 2.1):
            parts.append(sketch_line(31 - math.cos(ang) * 7, 61 - math.sin(ang) * 7, 31 + math.cos(ang) * 7, 61 + math.sin(ang) * 7, rng, stroke=_WOOD_D, stroke_w=1.3, wobble=0.1))
    elif tier == 2:
        # R2C5: Sandbag bunker + heavy cannon + skeleton gunner in sombrero & bandolier
        parts.append(_op_skeleton(21, 50, rng, body_col="#4E3828", hat="bandolier", hat_col="#DFB864", scale=0.88))
        barrel = wobbly_poly_pts([(28, 49), (47, 39), (51, 48), (33, 57)], rng, 2, 0.3)
        parts.append(sketch_shape(barrel, rng, fill="#434248", stroke=_INK_WARM, stroke_w=1.9))
        parts.append(f'<ellipse cx="49" cy="43.5" rx="3.4" ry="5.0" transform="rotate(-26 49 43.5)" fill="#1E1C22" stroke="{_INK_WARM}" stroke-width="1.4"/>')
        # Stacked sandbag parapet in front
        for sx, sy in ((18, 63), (27, 66), (37, 67), (46, 63), (23, 59), (33, 61), (42, 59)):
            bag = wobbly_ellipse_pts(sx, sy, 6.8, 3.6, rng, 10, 0.3)
            parts.append(sketch_shape(bag, rng, fill="#DEC19B", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    else:
        # R2C6: Heavy brass-rimmed revolutionary cannon + cannonball pyramid + ADDED red-scarf gunner
        parts.append(_op_skeleton(16, 53, rng, body_col=_RUST_RED, hat="bandolier", hat_col="#D4A338", weapon="torch", scale=0.84))
        # Heavy wooden naval-style carriage
        parts.append(_iso_box(33, 62, 13, 5.5, 9, rng, _WOOD_L, _WOOD_L, _WOOD_D))
        # Massive bronze/brass-trimmed barrel + red revolutionary ribbon
        barrel = wobbly_poly_pts([(22, 49), (48, 36), (52, 45), (27, 57)], rng, 2, 0.35)
        parts.append(sketch_shape(barrel, rng, fill="#7D5238", stroke=_INK_WARM, stroke_w=2.0))
        parts.append(sketch_line(34, 43, 37, 52, rng, stroke=_RUST_RED, stroke_w=3.0, wobble=0.2))
        parts.append(f'<ellipse cx="50" cy="40.5" rx="3.8" ry="5.4" transform="rotate(-26 50 40.5)" fill="#241B16" stroke="{_GOLD}" stroke-width="1.8"/>')
        # Wheel + pyramid of black iron cannonballs
        parts.append(sketch_shape(wobbly_ellipse_pts(29, 62, 6.2, 6.5, rng, 12, 0.3), rng, fill=_WOOD_D, stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        for bx, by in ((42, 65), (46.5, 65), (51, 65), (44.2, 61), (48.8, 61), (46.5, 57.5)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="2.7" fill="#323136" stroke="{_INK_WARM}" stroke-width="1.0"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_castillo(seed: int = 0) -> str:
    """R3C4: Volcano Cauldron — Aztec stepped pyramid with glowing magma cauldron & fire tender."""
    f = seed % 2
    rng = random.Random(4101 + f)
    parts = [_iso_pad(rng, top_col="#DED3BC", side_col="#A89C84", ink=_INK_STONE)]
    # 3-stepped golden sandstone Aztec pyramid
    parts.append(_iso_box(32, 64, 20, 8.2, 7, rng, "#DFD3B6", "#CBBF9F", "#A6997B", ink=_INK_STONE, stroke_w=1.5))
    parts.append(_iso_box(32, 55, 15, 6.2, 7, rng, "#E5DABF", "#D1C4A5", "#AD9F81", ink=_INK_STONE, stroke_w=1.5))
    parts.append(_iso_box(32, 47, 10, 4.4, 6, rng, "#EBE1C8", "#D6C9AA", "#B3A586", ink=_INK_STONE, stroke_w=1.5))
    # Iron cauldron brimming with glowing orange-gold magma
    cauld = wobbly_ellipse_pts(32, 36, 11.0, 9.2, rng, 16, 0.4)
    parts.append(sketch_shape(cauld, rng, fill="#35343B", stroke=_INK_STONE, stroke_w=1.9))
    lava = wobbly_ellipse_pts(32, 30.5, 9.2, 3.8, rng, 12, 0.25)
    parts.append(sketch_shape(lava, rng, fill="#F26419", stroke=_GOLD, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 30.5, 5.5, 2.0, rng, 10, 0.2), rng, fill=_GOLD_BRIGHT if f else _MARIGOLD, stroke=None, stroke_w=0, double_ink=False))
    # Added small obsidian fire-tender skeleton beside cauldron
    parts.append(_op_skeleton(14, 56, rng, body_col="#6E3524", hat="hood", weapon="torch", ink=_INK_STONE, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_campana(seed: int = 0) -> str:
    """R4C2: Tolling Arch — stone gothic belfry archway, swinging bronze bell & bell-ringer skeleton."""
    f = seed % 2
    rng = random.Random(4103 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_IRON)]
    # Pointed stone gothic arch
    arch = wobbly_poly_pts([(17, 66), (17, 29), (32, 11), (47, 29), (47, 66), (40, 66), (40, 31), (32, 20), (24, 31), (24, 66)], rng, 2, 0.4)
    parts.append(sketch_shape(arch, rng, fill="#B2ACB6", stroke=_INK_IRON, stroke_w=1.9))
    # Hanging bronze bell (subtle swing on frame 1)
    sw = 2.0 if f else -2.0
    bell = wobbly_poly_pts([(32, 25), (37 + sw * 0.5, 34), (40 + sw, 47), (24 + sw, 47), (27 + sw * 0.5, 34)], rng, 2, 0.35)
    parts.append(sketch_shape(bell, rng, fill="#968E60", stroke=_INK_IRON, stroke_w=1.8))
    parts.append(f'<circle cx="{32 + sw:.1f}" cy="49" r="2.6" fill="#595238" stroke="{_INK_IRON}" stroke-width="1.2"/>')
    # Soundwave ripple arcs flanking arch
    parts.append(sketch_shape([(12, 34), (9, 41), (12, 48)], rng, fill=None, stroke="#72D6E8", stroke_w=2.0, closed=False, double_ink=False))
    parts.append(sketch_shape([(52, 34), (55, 41), (52, 48)], rng, fill=None, stroke="#72D6E8", stroke_w=2.0, closed=False, double_ink=False))
    # Added skeleton bell-ringer pulling bell rope
    parts.append(sketch_line(35 + sw * 0.4, 44, 48, 56, rng, stroke="#D4C29A", stroke_w=1.3, wobble=0.2))
    parts.append(_op_skeleton(50, 58, rng, body_col="#484359", hat="hood", ink=_INK_IRON, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_pinata(seed: int = 0) -> str:
    """R4C4: Steam Mortar — riveted copper steam-boiler mortar, turquoise gauge, steam chimney & engineer."""
    f = seed % 2
    rng = random.Random(4102 + f)
    parts = [_iso_pad(rng, top_col="#C6D0D4", side_col="#87969C", ink=_INK_SEA)]
    # Steel mounting base
    parts.append(_iso_box(32, 65, 16, 6.6, 8, rng, "#859399", "#69777D", "#4D5A60", ink=_INK_SEA, stroke_w=1.6))
    # Copper boiler mortar angled left-upward
    boiler = wobbly_ellipse_pts(31, 46, 13.5, 11.5, rng, 16, 0.4)
    parts.append(sketch_shape(boiler, rng, fill="#C98448", stroke=_INK_SEA, stroke_w=1.9))
    mouth = wobbly_poly_pts([(15, 36), (25, 29), (31, 37), (21, 44)], rng, 1, 0.25)
    parts.append(sketch_shape(mouth, rng, fill="#A66834", stroke=_INK_SEA, stroke_w=1.8, double_ink=False))
    parts.append(f'<ellipse cx="20" cy="32.5" rx="5.5" ry="3.2" transform="rotate(-36 20 32.5)" fill="#243038" stroke="{_INK_SEA}" stroke-width="1.5"/>')
    # Glowing turquoise pressure gauge on front
    parts.append(f'<circle cx="34" cy="49" r="4.8" fill="#5CE1E6" stroke="{_GOLD}" stroke-width="1.8"/>')
    parts.append(sketch_line(34, 49, 36.5, 46.5, rng, stroke=_INK_SEA, stroke_w=1.2, wobble=0.1))
    # Brass steam whistle chimney + rising puff
    parts.append(sketch_shape(wobbly_rect_pts(42, 31, 5, 13, rng, 0.2), rng, fill=_GOLD, stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    puff = wobbly_ellipse_pts(47 + (1.5 if f else -1.0), 23, 5.5, 3.6, rng, 10, 0.4)
    parts.append(sketch_shape(puff, rng, fill="#E8F6F8", stroke="#8BAAB5", stroke_w=1.2, double_ink=False))
    # Added skeleton steam-engineer with brass goggles
    parts.append(_op_skeleton(49, 54, rng, body_col="#4E5D66", hat="goggles", ink=_INK_SEA, scale=0.84))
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
