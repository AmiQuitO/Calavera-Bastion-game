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
    cy: float = 68.5,
) -> str:
    """Grounded isometric rounded-diamond pedestal centered at (32, cy - 1.5)."""
    parts = [
        sketch_shape(
            wobbly_ellipse_pts(32, cy + 5.0, 26.5, 8.6, rng, 18, 0.4),
            rng, fill="#593F2B", fill_opacity=0.26, stroke=None, stroke_w=0, double_ink=False,
        ),
        sketch_shape(
            wobbly_poly_pts([(6.5, cy + 2), (32, cy + 10.0), (57.5, cy + 2), (57.5, cy - 1.5), (32, cy + 6.5), (6.5, cy - 1.5)], rng, 2, 0.3),
            rng, fill=side_col, stroke=ink, stroke_w=1.8, double_ink=False,
        ),
        sketch_shape(
            wobbly_poly_pts([(6.5, cy - 1.5), (32, cy - 9.8), (57.5, cy - 1.5), (32, cy + 6.5)], rng, 2, 0.35),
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
        rng, 2, 0.25,
    )
    right_face = wobbly_poly_pts(
        [(cx, top_y + ry), (cx + rx, top_y), (cx + rx, bottom_y), (cx, bottom_y + ry)],
        rng, 2, 0.25,
    )
    top_face = wobbly_poly_pts(
        [(cx - rx, top_y), (cx, top_y - ry), (cx + rx, top_y), (cx, top_y + ry)],
        rng, 2, 0.25,
    )
    out = [
        sketch_shape(left_face, rng, fill=left_c, stroke=ink, stroke_w=stroke_w, double_ink=False),
        sketch_shape(right_face, rng, fill=right_c, stroke=ink, stroke_w=stroke_w, double_ink=False),
    ]
    if top_c and top_c != "none":
        out.append(sketch_shape(top_face, rng, fill=top_c, stroke=ink, stroke_w=stroke_w, double_ink=False))
    return "\n".join(out)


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
        rng, 1, 0.2,
    )
    parts.append(sketch_shape(body, rng, fill=body_col, stroke=ink, stroke_w=1.3, double_ink=False))
    if hat == "bandolier":
        parts.append(sketch_line(cx - 3 * s, cy - 1 * s, cx + 3 * s, cy + 4 * s, rng, stroke=_GOLD, stroke_w=1.4, wobble=0.15))
    if hat == "hood":
        hood = wobbly_ellipse_pts(cx, cy - 5.2 * s, 5.2 * s, 5.2 * s, rng, 10, 0.22)
        parts.append(sketch_shape(hood, rng, fill=body_col, stroke=ink, stroke_w=1.3, double_ink=False))
    # Crisp skull head
    parts.append(sketch_calavera_skull(cx, cy - 5.0 * s, 0.50 * s, rng, fill=_BONE, accent=body_col, stroke=ink))
    if hat in ("sombrero", "bandolier"):
        brim = wobbly_ellipse_pts(cx, cy - 8.5 * s, 7.6 * s, 2.2 * s, rng, 10, 0.22)
        crown = wobbly_poly_pts(
            [(cx - 3.5 * s, cy - 8.5 * s), (cx + 3.5 * s, cy - 8.5 * s), (cx + 2.2 * s, cy - 12.2 * s), (cx - 2.2 * s, cy - 12.2 * s)],
            rng, 1, 0.18,
        )
        parts.append(sketch_shape(brim, rng, fill=hat_col, stroke=ink, stroke_w=1.2, double_ink=False))
        parts.append(sketch_shape(crown, rng, fill=hat_col, stroke=ink, stroke_w=1.2, double_ink=False))
    elif hat == "bandana":
        parts.append(sketch_line(cx - 4.2 * s, cy - 7.5 * s, cx + 4.2 * s, cy - 7.5 * s, rng, stroke=hat_col, stroke_w=2.4, wobble=0.18))
        parts.append(sketch_line(cx + 3.5 * s, cy - 7.5 * s, cx + 6.8 * s, cy - 5.8 * s, rng, stroke=hat_col, stroke_w=1.8, wobble=0.18))
    elif hat == "goggles":
        parts.append(f'<circle cx="{cx - 1.8 * s:.1f}" cy="{cy - 5.5 * s:.1f}" r="{1.6 * s:.1f}" fill="#58D6E8" stroke="{_GOLD}" stroke-width="1.0"/>')
        parts.append(f'<circle cx="{cx + 1.8 * s:.1f}" cy="{cy - 5.5 * s:.1f}" r="{1.6 * s:.1f}" fill="#58D6E8" stroke="{_GOLD}" stroke-width="1.0"/>')
    if weapon == "bow":
        parts.append(sketch_shape([(cx + 3.5 * s, cy - 6 * s), (cx + 7.2 * s, cy - 1 * s), (cx + 3.5 * s, cy + 4 * s)], rng, fill=None, stroke=_WOOD_D, stroke_w=1.5, closed=False, double_ink=False))
        parts.append(sketch_line(cx + 3.5 * s, cy - 6 * s, cx + 3.5 * s, cy + 4 * s, rng, stroke=_BONE, stroke_w=0.9, wobble=0.1))
    elif weapon == "rifle":
        parts.append(sketch_line(cx + 2 * s, cy - 1.5 * s, cx + 18 * s, cy - 2.5 * s, rng, stroke="#2E2A28", stroke_w=2.8, wobble=0.12))
        parts.append(sketch_line(cx - 1 * s, cy + 0.2 * s, cx + 6 * s, cy - 1.0 * s, rng, stroke=_WOOD_L, stroke_w=2.5, wobble=0.12))
    elif weapon == "staff":
        parts.append(sketch_line(cx + 5 * s, cy + 5 * s, cx + 6 * s, cy - 10 * s, rng, stroke=_WOOD_L, stroke_w=1.6, wobble=0.18))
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
        # R1C1: Centered wooden stilt watchtower + canopy + 1 skeleton archer inside
        for lx, ly in ((20, 67), (44, 67), (32, 72), (32, 60)):
            parts.append(sketch_line(lx, ly, lx, ly - 25, rng, stroke=_WOOD_D, stroke_w=3.2, wobble=0.3))
        parts.append(sketch_line(20, 64, 32, 57, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
        parts.append(sketch_line(44, 64, 32, 57, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
        parts.append(_iso_box(32, 46, 15, 5.8, 4, rng, "#C99663", _WOOD_L, _WOOD_D))
        parts.append(_op_skeleton(32, 36, rng, body_col=_RUST_RED, weapon="bow", scale=0.92))
        parts.append(_iso_box(32, 43, 15, 5.4, 6, rng, "none", _WOOD_L, _WOOD_D, stroke_w=1.4))
        for px, py in ((18.5, 38), (45.5, 38), (32, 43), (32, 32)):
            parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=2.1, wobble=0.2))
        roof = wobbly_poly_pts([(14, 24), (32, 16), (50, 23), (32, 29)], rng, 2, 0.35)
        parts.append(sketch_shape(roof, rng, fill="#8C5932", stroke=_INK_WARM, stroke_w=1.9))
    elif tier == 2:
        # R1C2: Centered rounded adobe watchtower + white cloth canopy + 2 skeleton archers
        body = wobbly_poly_pts([(16, 67), (18.5, 42), (45.5, 42), (48, 67), (32, 73)], rng, 2, 0.45)
        parts.append(sketch_shape(body, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=2.0))
        shade = wobbly_poly_pts([(33, 42), (45.5, 42), (48, 67), (33, 72)], rng, 2, 0.3)
        parts.append(sketch_shape(shade, rng, fill=_ADOBE_R, fill_opacity=0.65, stroke=None, stroke_w=0, double_ink=False))
        door = wobbly_poly_pts([(35, 70), (42, 67), (42, 58), (38.5, 55), (35, 58)], rng, 1, 0.2)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append('<circle cx="24" cy="53" r="2.2" fill="#4A2B1D"/>')
        parts.append('<circle cx="29" cy="55" r="2.2" fill="#4A2B1D"/>')
        parts.append(_op_skeleton(26, 38, rng, body_col="#4E5860", weapon="bow", scale=0.84))
        parts.append(_op_skeleton(38, 38, rng, body_col=_RUST_RED, weapon="bow", scale=0.84))
        rim = wobbly_ellipse_pts(32, 42, 14.8, 5.2, rng, 14, 0.3)
        parts.append(sketch_shape(rim, rng, fill="none", stroke=_ADOBE_TOP, stroke_w=3.2, double_ink=False))
        parts.append(sketch_shape(rim, rng, fill="none", stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        for px, py in ((19, 41), (45, 41), (25, 37), (39, 37)):
            parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=1.8, wobble=0.2))
        canopy = wobbly_poly_pts([(16, 25), (32, 18), (48, 25), (32, 30)], rng, 2, 0.4)
        parts.append(sketch_shape(canopy, rng, fill="#F4EAD4", stroke=_INK_WARM, stroke_w=1.7))
    else:
        # R1C3: Centered crenellated adobe bastion + pennant + marigold garland + 2 skeleton archers
        parts.append(_iso_box(32, 65.5, 17, 7.2, 27, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Arched door seated cleanly on right face (not splitting front ridge)
        door = wobbly_poly_pts([(36, 70), (43, 67), (43, 57), (39.5, 54), (36, 57)], rng, 1, 0.2)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        for mx, my in ((20, 49), (26, 52), (32, 53.5), (38, 51.5), (44, 48.5)):
            parts.append(sketch_marigold(mx, my, 2.7, rng, _MARIGOLD))
        parts.append(_op_skeleton(25, 34, rng, body_col=_RUST_RED, hat="bandana", hat_col=_MARIGOLD, weapon="bow", scale=0.82))
        parts.append(_op_skeleton(39, 34, rng, body_col=_TURQ, hat="bandana", hat_col=_GOLD, weapon="bow", scale=0.82))
        for mx, my in ((17, 38), (24.5, 41.5), (32, 43.5), (39.5, 41.5), (47, 38)):
            parts.append(sketch_shape(wobbly_rect_pts(mx - 2.6, my - 5, 5.2, 5.5, rng, 0.2), rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        parts.append(sketch_line(32, 34, 32, 10, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.18))
        wave = 1.2 if f else -0.8
        flag = wobbly_poly_pts([(32, 11), (42 + wave, 13), (41 + wave, 22), (32, 20)], rng, 1, 0.25)
        parts.append(sketch_shape(flag, rng, fill="#EDE0C2", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(sketch_line(35, 15, 39 + wave * 0.5, 17, rng, stroke=_RUST_RED, stroke_w=1.5, wobble=0.12))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_musketeers(seed: int = 0) -> str:
    """R3C1: Sniper Watch — centered tall sandstone tower, crisp rifleman & marigold canopy."""
    rng = random.Random(1101 + seed % 2)
    parts = [_iso_pad(rng)]
    # Centered sandstone tower sitting evenly on the isometric pad
    parts.append(_iso_box(32, 65.5, 15.5, 6.8, 30, rng, "#DFD3BF", "#CFC2AC", "#A89B86"))
    # Arched doorway centered cleanly on the right wall face (zero edge seam gap)
    door = wobbly_poly_pts([(36, 70), (43, 67), (43, 57), (39.5, 54), (36, 57)], rng, 1, 0.18)
    parts.append(sketch_shape(door, rng, fill="#4A3C32", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    # Tiny window slit on left wall face
    parts.append(sketch_shape(wobbly_rect_pts(22, 48, 3.4, 7.5, rng, 0.15), rng, fill="#4A3C32", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
    # Rear canopy posts behind sniper
    for px, py in ((19, 36), (45, 36)):
        parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=1.9, wobble=0.18))
    # Skeleton sniper aiming long dark rifle clearly out to the right
    parts.append(_op_skeleton(30, 34, rng, body_col="#5C4430", hat="bandana", hat_col=_RUST_RED, weapon="rifle", scale=0.94))
    # Front crenellation merlons flush with top parapet
    for mx, my in ((18.5, 36.5), (25, 39.5), (32, 41.5), (39, 39.5), (45.5, 36.5)):
        parts.append(sketch_shape(wobbly_rect_pts(mx - 2.5, my - 4.8, 5.0, 5.2, rng, 0.18), rng, fill="#DFD3BF", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    # Crisp white tent canopy seated directly on posts + marigold finial
    canopy = wobbly_poly_pts([(16, 22), (32, 12), (48, 22), (32, 26)], rng, 2, 0.3)
    parts.append(sketch_shape(canopy, rng, fill="#F5EFE2", stroke=_INK_WARM, stroke_w=1.7))
    parts.append(sketch_marigold(32, 11, 4.2, rng, _MARIGOLD))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_mariachi(seed: int = 0) -> str:
    """R4C1: Lantern Bolt — centered dark wrought-iron turret, glowing arch, keeper & hanging lamp."""
    f = seed % 2
    rng = random.Random(1102 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_IRON)]
    parts.append(_iso_box(32, 65.5, 15.5, 6.8, 29, rng, "#5A5F6E", "#4A4E5C", "#313542", ink=_INK_IRON))
    win_l = wobbly_poly_pts([(20, 60), (28, 63), (28, 48), (24, 44), (20, 47)], rng, 1, 0.18)
    win_r = wobbly_poly_pts([(36, 63), (44, 60), (44, 47), (40, 44), (36, 48)], rng, 1, 0.18)
    parts.append(sketch_shape(win_l, rng, fill="#2A2D38", stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    parts.append(sketch_shape(win_r, rng, fill="#F5B700", fill_opacity=0.88, stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    parts.append(_op_skeleton(40, 54.5, rng, body_col="#2D303A", hat="hood", weapon="bow", ink=_INK_IRON, scale=0.76))
    roof = wobbly_poly_pts([(15, 37), (32, 14), (49, 37), (32, 43)], rng, 2, 0.3)
    parts.append(sketch_shape(roof, rng, fill="#3D4250", stroke=_INK_IRON, stroke_w=1.9))
    parts.append(sketch_line(32, 14, 32, 8, rng, stroke=_INK_IRON, stroke_w=2.0, wobble=0.12))
    sway = 0.9 if f else -0.7
    parts.append(sketch_line(47, 40, 53.5, 41, rng, stroke=_INK_IRON, stroke_w=1.8, wobble=0.12))
    parts.append(sketch_line(53.5, 41, 53.5 + sway, 47, rng, stroke=_INK_IRON, stroke_w=1.2, wobble=0.1))
    lamp = wobbly_rect_pts(50.5 + sway, 47, 6, 7.5, rng, 0.2)
    parts.append(sketch_shape(lamp, rng, fill="#FFD166", stroke=_INK_IRON, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_archer_papel(seed: int = 0) -> str:
    """R4C5: Disc Spinner — centered colorful fiesta gazebo with papel picado, side pinwheel & operator."""
    f = seed % 2
    rng = random.Random(1103 + f)
    parts = [_iso_pad(rng, top_col="#F2E2D2", side_col="#D4B5A0", ink=_INK_VOID)]
    parts.append(_iso_box(32, 66, 17.5, 7.2, 14, rng, "#FAF3E0", _MAGENTA, "#9E2A6B", ink=_INK_VOID))
    for px in (18, 26, 38, 46):
        parts.append(sketch_line(px, 53, px, 37, rng, stroke=_GOLD, stroke_w=2.0, wobble=0.18))
    parts.append(_op_skeleton(31, 47, rng, body_col=_TURQ, hat="sombrero", hat_col=_MAGENTA, scale=0.84))
    roof = wobbly_poly_pts([(13, 38), (32, 22), (51, 38), (32, 44)], rng, 2, 0.35)
    parts.append(sketch_shape(roof, rng, fill=_MARIGOLD, stroke=_INK_VOID, stroke_w=1.9))
    parts.append(sketch_line(14, 17, 50, 17, rng, stroke=_INK_VOID, stroke_w=1.3, wobble=0.35))
    for i, col in enumerate((_MAGENTA, _TURQ, _GOLD_BRIGHT, "#43AA8B", _PURPLE)):
        fx = 16 + i * 6.8
        flag = wobbly_poly_pts([(fx, 17), (fx + 5.8, 17), (fx + 5.8, 24), (fx + 2.9, 21.5), (fx, 24)], rng, 1, 0.18)
        parts.append(sketch_shape(flag, rng, fill=col, stroke=_INK_VOID, stroke_w=1.0, double_ink=False))
    wx, wy = 48.5, 58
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
        # R1C4: Centered circular wooden palisade stockade filling the pad evenly
        for px, py, h in ((14, 65, 19), (19, 67, 20), (24, 69, 21), (40, 69, 21), (45, 67, 20), (50, 65, 19), (20, 57, 18), (26, 55, 18), (32, 54, 18), (38, 55, 18), (44, 57, 18)):
            stake = wobbly_poly_pts([(px - 2.4, py), (px + 2.4, py), (px + 2.1, py - h + 4), (px, py - h), (px - 2.1, py - h + 4)], rng, 1, 0.22)
            parts.append(sketch_shape(stake, rng, fill=_WOOD_L if py > 61 else _WOOD_D, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        gate = wobbly_rect_pts(27, 55, 10, 15, rng, 0.25)
        parts.append(sketch_shape(gate, rng, fill="#7D4F2B", stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        parts.append(sketch_line(32, 55, 32, 70, rng, stroke=_INK_WARM, stroke_w=1.3, wobble=0.12))
        parts.append(sketch_calavera_skull(32, 51, 0.48, rng, _BONE, _RUST_RED, stroke=_INK_WARM))
    elif tier == 2:
        # R1C5: Centered adobe hut with thatched straw roof & lantern
        parts.append(_iso_box(32, 65.5, 18, 7.5, 17, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        door = wobbly_rect_pts(35, 56, 8, 14, rng, 0.22)
        parts.append(sketch_shape(door, rng, fill="#4E3120", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        roof = wobbly_poly_pts([(10, 50), (24, 34), (42, 33), (54, 49), (34, 55)], rng, 3, 0.6)
        parts.append(sketch_shape(roof, rng, fill="#DFB658", stroke=_INK_WARM, stroke_w=1.9))
        for rx in (19, 27, 35, 43):
            parts.append(sketch_line(rx, 38, rx - 2, 50, rng, stroke="#B58B34", stroke_w=1.3, wobble=0.3))
        parts.append(sketch_shape(wobbly_rect_pts(49, 52, 4.5, 6, rng, 0.18), rng, fill=_GOLD_BRIGHT, stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
    else:
        # R1C6: Centered fortified adobe guardhouse with shield crest, iron barred gate & garland
        parts.append(_iso_box(32, 65.5, 18, 7.6, 24, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        inner = wobbly_poly_pts([(19, 41.5), (32, 36), (45, 41.5), (32, 46.5)], rng, 1, 0.22)
        parts.append(sketch_shape(inner, rng, fill="#B87A52", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        gate = wobbly_poly_pts([(36, 70), (46, 66), (46, 55), (41, 52), (36, 55)], rng, 1, 0.18)
        parts.append(sketch_shape(gate, rng, fill="#3D261C", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        for gx in (38.5, 41, 43.5):
            parts.append(sketch_line(gx, 54, gx, 68, rng, stroke="#8B8D94", stroke_w=1.2, wobble=0.1))
        shield = wobbly_poly_pts([(19, 52), (26, 54), (25, 62), (22, 65), (19, 61)], rng, 1, 0.18)
        parts.append(sketch_shape(shield, rng, fill="#A87A50", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        for mx, my in ((37, 48), (41.5, 47), (46, 45)):
            parts.append(sketch_marigold(mx, my, 2.3, rng, _MARIGOLD))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_charro(seed: int = 0) -> str:
    """R3C2: Lasso Corral — centered adobe ranch enclosure with awning, coiled ropes & cactus."""
    rng = random.Random(2102 + seed % 2)
    parts = [_iso_pad(rng)]
    back_l = wobbly_poly_pts([(13, 59), (32, 51), (32, 60), (13, 67)], rng, 2, 0.3)
    back_r = wobbly_poly_pts([(32, 51), (51, 59), (51, 67), (32, 60)], rng, 2, 0.3)
    parts.append(sketch_shape(back_l, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    parts.append(sketch_shape(back_r, rng, fill=_ADOBE_R, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(44, 44, 4.5, 13, rng, 0.22), rng, fill="#4E9456", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    parts.append(sketch_line(48.5, 50, 51.5, 48, rng, stroke="#4E9456", stroke_w=2.4, wobble=0.15))
    for px, py in ((16, 59), (32, 52), (26, 65), (40, 59)):
        parts.append(sketch_line(px, py, px, py - 19, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.22))
    awning = wobbly_poly_pts([(14, 40), (33, 31), (43, 39), (25, 47)], rng, 2, 0.4)
    parts.append(sketch_shape(awning, rng, fill="#B5653B", stroke=_INK_WARM, stroke_w=1.8))
    parts.append(sketch_line(14, 65, 31, 72, rng, stroke=_ADOBE_TOP, stroke_w=3.2, wobble=0.25))
    parts.append(sketch_line(35, 72, 50, 65, rng, stroke=_WOOD_L, stroke_w=2.6, wobble=0.25))
    parts.append(f'<ellipse cx="22" cy="68" rx="4.2" ry="4.8" fill="none" stroke="{_GOLD}" stroke-width="2.0"/>')
    parts.append(f'<ellipse cx="34" cy="59" rx="4.5" ry="2.5" fill="none" stroke="{_GOLD}" stroke-width="1.8"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_luchador(seed: int = 0) -> str:
    """R3C6: Jaguar Lodge — centered Aztec stepped pyramid, carved jaguar head, plume & grounded spears."""
    rng = random.Random(2101 + seed % 2)
    parts = [_iso_pad(rng, top_col="#D8CEB6", side_col="#A69B84", ink=_INK_AZTEC)]
    # 3 tightly stacked Aztec pyramid tiers centered on pad (zero seam gaps!)
    parts.append(_iso_box(32, 65.5, 21, 8.2, 8.5, rng, "#DCD0B4", "#C9BC9E", "#A4977C", ink=_INK_AZTEC, stroke_w=1.5))
    parts.append(_iso_box(32, 57.0, 15.5, 6.2, 8.5, rng, "#E2D7BE", "#CEC1A3", "#A99B80", ink=_INK_AZTEC, stroke_w=1.5))
    parts.append(_iso_box(32, 48.5, 10.2, 4.4, 9.0, rng, "#E8DEC6", "#D4C7AA", "#AE9F84", ink=_INK_AZTEC, stroke_w=1.6))
    # Flush staircase on right face down to base
    stair = wobbly_poly_pts([(34, 49), (41, 46), (48, 66.5), (38.5, 71)], rng, 2, 0.25)
    parts.append(sketch_shape(stair, rng, fill="#D5C8AC", stroke=_INK_AZTEC, stroke_w=1.4, double_ink=False))
    for sy in (52.5, 57, 61.5, 66):
        parts.append(sketch_line(35 + (sy - 52.5) * 0.25, sy, 42 + (sy - 52.5) * 0.3, sy - 2.4, rng, stroke=_INK_AZTEC, stroke_w=1.1, wobble=0.1))
    # Carved golden jaguar head nestled tightly on left step
    jag = wobbly_ellipse_pts(22, 56.5, 6.8, 5.8, rng, 12, 0.35)
    parts.append(sketch_shape(jag, rng, fill=_GOLD, stroke=_INK_AZTEC, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_ellipse_pts(21, 58.5, 3.2, 2.8, rng, 8, 0.18), rng, fill="#2A1D16", stroke=_INK_AZTEC, stroke_w=1.0, double_ink=False))
    # Ceremonial spears planted directly into left & right pad corners
    parts.append(sketch_line(13.5, 65.5, 11.5, 39, rng, stroke=_WOOD_L, stroke_w=1.9, wobble=0.18))
    parts.append(sketch_shape(wobbly_poly_pts([(10, 40), (11.5, 34), (13, 40)], rng, 1, 0.15), rng, fill="#8F9BA0", stroke=_INK_AZTEC, stroke_w=1.1, double_ink=False))
    parts.append(sketch_line(50.5, 65.5, 53.0, 39, rng, stroke=_WOOD_L, stroke_w=1.9, wobble=0.18))
    parts.append(sketch_shape(wobbly_poly_pts([(51.5, 40), (53.2, 34), (54.5, 40)], rng, 1, 0.15), rng, fill="#8F9BA0", stroke=_INK_AZTEC, stroke_w=1.1, double_ink=False))
    # Turquoise feather plume seated cleanly on summit
    for ang, col in ((-0.55, _TURQ), (-0.2, _JADE), (0.15, _TURQ), (0.5, "#1E7A68")):
        fx = 32 + math.sin(ang) * 11
        fy = 31 - math.cos(ang) * 11
        parts.append(sketch_line(32, 35.5, fx, fy, rng, stroke=col, stroke_w=3.2, wobble=0.2))
        parts.append(sketch_line(32, 35.5, fx, fy, rng, stroke=_INK_AZTEC, stroke_w=1.1, wobble=0.15))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_xolo(seed: int = 0) -> str:
    """R4C3: Tidewarden Dock — centered cenote pool, wooden plank pier, rope bollards & shell."""
    f = seed % 2
    rng = random.Random(2103 + f)
    parts = [_iso_pad(rng, top_col="#C6D4D6", side_col="#879BA1", ink=_INK_SEA)]
    pool = wobbly_poly_pts([(11, 67), (32, 60), (53, 67), (32, 74)], rng, 2, 0.35)
    parts.append(sketch_shape(pool, rng, fill="#58C4D4", stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    parts.append(_iso_box(23, 63, 10.5, 4.6, 13, rng, "#C2CBCF", "#A6B4BA", "#7C8E96", ink=_INK_SEA, stroke_w=1.6))
    shell = wobbly_ellipse_pts(20, 48, 5.2, 4.2, rng, 10, 0.3)
    parts.append(sketch_shape(shell, rng, fill="#E8DFCE", stroke=_INK_SEA, stroke_w=1.3, double_ink=False))
    deck = wobbly_poly_pts([(22, 62), (36, 56), (50, 63), (36, 70)], rng, 2, 0.28)
    parts.append(sketch_shape(deck, rng, fill="#9C6B43", stroke=_INK_SEA, stroke_w=1.7, double_ink=False))
    for i in range(3):
        t = (i + 1) / 4.0
        parts.append(sketch_line(22 + 14 * t, 62 - 6 * t, 36 + 14 * t, 70 - 7 * t, rng, stroke=_WOOD_D, stroke_w=1.2, wobble=0.12))
    for px, py in ((27, 65), (36, 70), (49, 63), (39, 57)):
        parts.append(sketch_line(px, py + 4, px, py - 9, rng, stroke=_WOOD_D, stroke_w=2.8, wobble=0.18))
    parts.append(sketch_line(36, 62, 49, 56, rng, stroke="#D9C398", stroke_w=1.6, wobble=0.35))
    parts.append(sketch_line(27, 58, 39, 51, rng, stroke="#D9C398", stroke_w=1.6, wobble=0.35))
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
        # R2C1: Centered stone altar, vigil candle, marigold pile & acolyte firmly on pad
        parts.append(_iso_box(31, 67, 14, 5.8, 10, rng, "#D4CEC6", "#B6AEA4", "#8E877E", ink=_INK_STONE))
        for mx, my, col in ((42, 67, _MARIGOLD), (46, 69, "#E86F1C"), (39, 70, _GOLD_BRIGHT), (44, 65, _MARIGOLD)):
            parts.append(sketch_marigold(mx, my, 2.8, rng, col))
        parts.append(sketch_shape(wobbly_rect_pts(28.5, 43, 5.5, 13, rng, 0.22), rng, fill=_BONE, stroke=_INK_STONE, stroke_w=1.4, double_ink=False))
        parts.append(f'<circle cx="31.2" cy="39" r="{5.5 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.35"/>')
        flame = wobbly_poly_pts([(31.2, 33), (34, 40), (31.2, 43), (28.4, 40)], rng, 1, 0.18)
        parts.append(sketch_shape(flame, rng, fill=_MARIGOLD, stroke=_INK_STONE, stroke_w=1.2, double_ink=False))
        parts.append(_op_skeleton(18, 63, rng, body_col="#7A5A8C", hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    elif tier == 2:
        # R2C2: Centered 2-tier altar with skull, smoking bowl, offering & acolyte on pad
        parts.append(_iso_box(33, 67, 17.5, 7.0, 7.5, rng, "#CEC7BE", "#ADA69C", "#878077", ink=_INK_STONE))
        parts.append(_iso_box(33, 59.5, 13.5, 5.2, 8.0, rng, "#DBD4CB", "#B8B1A7", "#918A81", ink=_INK_STONE))
        parts.append(sketch_shape(wobbly_rect_pts(34, 58, 7, 4.5, rng, 0.18), rng, fill=_RUST_RED, stroke=_INK_STONE, stroke_w=1.1, double_ink=False))
        parts.append(sketch_calavera_skull(27, 47.5, 0.52, rng, _BONE, _MARIGOLD, stroke=_INK_STONE))
        bowl = wobbly_ellipse_pts(39, 47.5, 5.8, 3.0, rng, 10, 0.22)
        parts.append(sketch_shape(bowl, rng, fill="#7D5233", stroke=_INK_STONE, stroke_w=1.4, double_ink=False))
        sway = 1.4 if f else -1.0
        parts.append(sketch_shape([(39, 44.5), (36 + sway, 38.5), (42 - sway, 32.5), (39, 27.5)], rng, fill=None, stroke="#E6DFD2", stroke_w=2.4, closed=False, double_ink=False))
        parts.append(_op_skeleton(17.5, 62.5, rng, body_col=_PURPLE, hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    else:
        # R2C3: Centered stone archway shrine, floating skull, candles & priest grounded on pad
        arch = wobbly_poly_pts([(17, 68), (17, 33), (24, 21), (40, 21), (47, 33), (47, 68), (41, 68), (41, 35), (36, 27), (28, 27), (23, 35), (23, 68)], rng, 2, 0.35)
        parts.append(sketch_shape(arch, rng, fill="#B5AFA6", stroke=_INK_STONE, stroke_w=1.8))
        parts.append(f'<circle cx="32" cy="43" r="{9.5 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.34"/>')
        parts.append(sketch_calavera_skull(32, 43, 0.72, rng, _GOLD_BRIGHT, _MARIGOLD, stroke=_INK_STONE, glow_eyes=_BONE))
        for cx, cy in ((25, 67), (30.5, 69), (36, 69), (41.5, 67)):
            parts.append(sketch_shape(wobbly_rect_pts(cx - 1.6, cy - 8, 3.2, 8, rng, 0.15), rng, fill=_BONE, stroke=_INK_STONE, stroke_w=1.0, double_ink=False))
            parts.append(f'<circle cx="{cx}" cy="{cy - 9.5}" r="2.2" fill="{_GOLD_BRIGHT}"/>')
        parts.append(_op_skeleton(15.5, 63, rng, body_col=_PURPLE, hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_candle(seed: int = 0) -> str:
    """R3C3: Helio Spire — centered terracotta sun pylon, 3 golden rings, sun orb & grounded priest."""
    f = seed % 2
    rng = random.Random(3103 + f)
    parts = [_iso_pad(rng)]
    pylon = wobbly_poly_pts([(21, 70), (43, 70), (38, 41), (26, 41)], rng, 2, 0.35)
    parts.append(sketch_shape(pylon, rng, fill="#C96A42", stroke=_INK_WARM, stroke_w=1.9))
    door = wobbly_poly_pts([(29, 70), (35, 70), (35, 60), (32, 57), (29, 60)], rng, 1, 0.18)
    parts.append(sketch_shape(door, rng, fill="#59321F", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    for ry, rx in ((42, 10.5), (35, 13.0), (28, 11.0)):
        parts.append(sketch_shape(wobbly_ellipse_pts(32, ry, rx, 3.4, rng, 14, 0.22), rng, fill=_GOLD, stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
    rad = 8.2 if f else 7.4
    parts.append(f'<circle cx="32" cy="21" r="{rad + 4:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.32"/>')
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 21, rad, rad, rng, 14, 0.25), rng, fill=_GOLD_BRIGHT, stroke=_INK_WARM, stroke_w=1.7, double_ink=False))
    parts.append(_op_skeleton(18, 63.5, rng, body_col=_MARIGOLD, hat="hood", weapon="staff", ink=_INK_WARM, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_copal(seed: int = 0) -> str:
    """R3C5: Spirit Prism — centered dark obsidian stepped altar, jade trim, cauldron & grounded acolyte."""
    f = seed % 2
    rng = random.Random(3102 + f)
    parts = [_iso_pad(rng, top_col="#7C8285", side_col="#494E52", ink=_INK_AZTEC)]
    parts.append(_iso_box(32, 66.5, 20.5, 8.0, 7.5, rng, "#5A6064", "#454A4F", "#2F3338", ink=_INK_AZTEC, stroke_w=1.6))
    parts.append(_iso_box(32, 58.5, 15.5, 6.0, 7.5, rng, "#646B70", "#4A5157", "#34393E", ink=_INK_AZTEC, stroke_w=1.6))
    parts.append(sketch_line(20, 59, 32, 64, rng, stroke=_JADE, stroke_w=2.0, wobble=0.18))
    parts.append(sketch_line(32, 64, 44, 59, rng, stroke=_TURQ, stroke_w=2.0, wobble=0.18))
    cauld = wobbly_ellipse_pts(32, 44, 9.0, 7.2, rng, 14, 0.3)
    parts.append(sketch_shape(cauld, rng, fill="#3D4347", stroke=_INK_AZTEC, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 39.5, 7.6, 2.8, rng, 12, 0.18), rng, fill=_JADE, stroke=_INK_AZTEC, stroke_w=1.3, double_ink=False))
    sway = 1.6 if f else -1.4
    parts.append(sketch_shape([(30, 37), (27 + sway, 29), (34 - sway, 21), (31, 15)], rng, fill=None, stroke="#A6F4DC", stroke_w=2.6, closed=False, double_ink=False))
    parts.append(_op_skeleton(17, 62, rng, body_col="#1E7A68", hat="hood", weapon="staff", ink=_INK_AZTEC, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_mage_catrina(seed: int = 0) -> str:
    """R4C6: Soul Guillotine — centered gilded purple domed pavilion, spirit inside & crystal spire."""
    f = seed % 2
    rng = random.Random(3101 + f)
    parts = [_iso_pad(rng, top_col="#DFD6E8", side_col="#9C8AA8", ink=_INK_VOID)]
    parts.append(_iso_box(32, 67, 17, 6.8, 8, rng, _GOLD, "#C99630", "#9E7020", ink=_INK_VOID, stroke_w=1.6))
    for px in (19, 27, 37, 45):
        parts.append(sketch_line(px, 59, px, 37, rng, stroke=_GOLD, stroke_w=2.4, wobble=0.18))
    parts.append(_op_skeleton(32, 51, rng, body_col="#4E2A78", hat="hood", ink=_INK_VOID, scale=0.92))
    dome = wobbly_poly_pts([(15, 38), (19, 25), (32, 20), (45, 25), (49, 38), (32, 43)], rng, 2, 0.35)
    parts.append(sketch_shape(dome, rng, fill=_PURPLE, stroke=_INK_VOID, stroke_w=1.9))
    parts.append(sketch_line(32, 20, 24, 40, rng, stroke=_GOLD, stroke_w=1.3, wobble=0.18))
    parts.append(sketch_line(32, 20, 40, 40, rng, stroke=_GOLD, stroke_w=1.3, wobble=0.18))
    fy = -1.2 if f else 0.8
    gem = wobbly_poly_pts([(32, 7 + fy), (36.5, 13 + fy), (32, 19 + fy), (27.5, 13 + fy)], rng, 1, 0.18)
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
        # R2C4: Centered field cannon on spoked wheel + grounded gunner + small cannonball stack
        parts.append(_op_skeleton(20, 62, rng, body_col=_RUST_RED, hat="sombrero", weapon="torch", scale=0.84))
        # Wooden trail carriage grounded cleanly across center of pad
        parts.append(sketch_line(22, 69, 42, 60, rng, stroke=_WOOD_L, stroke_w=5.4, wobble=0.25))
        parts.append(sketch_line(22, 69, 42, 60, rng, stroke=_INK_WARM, stroke_w=1.6, wobble=0.18))
        # Cast-iron barrel centered cleanly
        barrel = wobbly_poly_pts([(28, 56), (46, 45), (51, 53), (34, 64)], rng, 2, 0.25)
        parts.append(sketch_shape(barrel, rng, fill="#48464C", stroke=_INK_WARM, stroke_w=1.9))
        parts.append(f'<ellipse cx="48.5" cy="49" rx="3.3" ry="5.0" transform="rotate(-32 48.5 49)" fill="#222026" stroke="{_INK_WARM}" stroke-width="1.4"/>')
        # Solid wooden spoked wheel centered on pad
        parts.append(sketch_shape(wobbly_ellipse_pts(33, 66, 9.0, 9.2, rng, 14, 0.3), rng, fill="#8F5930", stroke=_INK_WARM, stroke_w=1.9, double_ink=False))
        parts.append(sketch_shape(wobbly_ellipse_pts(33, 66, 5.2, 5.4, rng, 12, 0.2), rng, fill="#C9A87C", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        for ang in (0, 1.05, 2.1):
            parts.append(sketch_line(33 - math.cos(ang) * 7.2, 66 - math.sin(ang) * 7.2, 33 + math.cos(ang) * 7.2, 66 + math.sin(ang) * 7.2, rng, stroke=_WOOD_D, stroke_w=1.4, wobble=0.1))
        parts.append(f'<circle cx="33" cy="66" r="2.2" fill="{_WOOD_D}" stroke="{_INK_WARM}" stroke-width="1.0"/>')
        # Small 3-ball ammo pile filling the front-right pad corner cleanly
        for bx, by in ((44, 69.5), (48.5, 69.5), (46.2, 66.2)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="2.4" fill="#323136" stroke="{_INK_WARM}" stroke-width="1.0"/>')
    elif tier == 2:
        # R2C5: Centered sandbag bunker snugly filling the pad + sombrero gunner + cannon
        parts.append(_op_skeleton(22.5, 57, rng, body_col="#4E3828", hat="bandolier", hat_col="#DFB864", scale=0.88))
        # Wooden mount behind sandbags so barrel never floats
        parts.append(sketch_shape(wobbly_rect_pts(29, 55, 14, 9, rng, 0.2), rng, fill=_WOOD_D, stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        barrel = wobbly_poly_pts([(30, 54), (49, 44), (53, 53), (34, 62)], rng, 2, 0.25)
        parts.append(sketch_shape(barrel, rng, fill="#434248", stroke=_INK_WARM, stroke_w=1.9))
        parts.append(f'<ellipse cx="51" cy="48.5" rx="3.5" ry="5.1" transform="rotate(-26 51 48.5)" fill="#1E1C22" stroke="{_INK_WARM}" stroke-width="1.4"/>')
        # Full curved sandbag parapet centered cleanly over the front of the pad
        for sx, sy in ((18, 67), (26, 70), (35, 71.5), (44, 69.5), (49, 65.5), (22, 63), (31, 65.5), (41, 64.5)):
            bag = wobbly_ellipse_pts(sx, sy, 6.8, 3.6, rng, 10, 0.25)
            parts.append(sketch_shape(bag, rng, fill="#DEC19B", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    else:
        # R2C6: Centered heavy revolutionary cannon + grounded red-scarf gunner + cannonball pyramid
        parts.append(_op_skeleton(18.5, 61, rng, body_col=_RUST_RED, hat="bandolier", hat_col="#D4A338", weapon="torch", scale=0.84))
        parts.append(_iso_box(34, 66.5, 13.5, 5.6, 9, rng, _WOOD_L, _WOOD_L, _WOOD_D))
        barrel = wobbly_poly_pts([(24, 53), (49, 40), (53, 49), (29, 61)], rng, 2, 0.3)
        parts.append(sketch_shape(barrel, rng, fill="#7D5238", stroke=_INK_WARM, stroke_w=2.0))
        parts.append(sketch_line(35.5, 47, 38.5, 56, rng, stroke=_RUST_RED, stroke_w=3.2, wobble=0.18))
        parts.append(f'<ellipse cx="51" cy="44.5" rx="3.8" ry="5.4" transform="rotate(-26 51 44.5)" fill="#241B16" stroke="{_GOLD}" stroke-width="1.8"/>')
        parts.append(sketch_shape(wobbly_ellipse_pts(30, 67, 6.4, 6.6, rng, 12, 0.25), rng, fill=_WOOD_D, stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
        parts.append(f'<circle cx="30" cy="67" r="2.0" fill="{_GOLD}" stroke="{_INK_WARM}" stroke-width="0.9"/>')
        for bx, by in ((42, 69.5), (46.5, 69.5), (51, 69.5), (44.2, 65.5), (48.8, 65.5), (46.5, 62.0)):
            parts.append(f'<circle cx="{bx}" cy="{by}" r="2.7" fill="#323136" stroke="{_INK_WARM}" stroke-width="1.0"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_castillo(seed: int = 0) -> str:
    """R3C4: Volcano Cauldron — centered Aztec magma pyramid & grounded fire tender."""
    f = seed % 2
    rng = random.Random(4101 + f)
    parts = [_iso_pad(rng, top_col="#DED3BC", side_col="#A89C84", ink=_INK_STONE)]
    parts.append(_iso_box(32, 66, 20.5, 8.2, 7.5, rng, "#DFD3B6", "#CBBF9F", "#A6997B", ink=_INK_STONE, stroke_w=1.5))
    parts.append(_iso_box(32, 58.5, 15.5, 6.2, 7.5, rng, "#E5DABF", "#D1C4A5", "#AD9F81", ink=_INK_STONE, stroke_w=1.5))
    parts.append(_iso_box(32, 51.0, 10.5, 4.4, 6.5, rng, "#EBE1C8", "#D6C9AA", "#B3A586", ink=_INK_STONE, stroke_w=1.5))
    cauld = wobbly_ellipse_pts(32, 39.5, 11.0, 9.0, rng, 16, 0.35)
    parts.append(sketch_shape(cauld, rng, fill="#35343B", stroke=_INK_STONE, stroke_w=1.9))
    lava = wobbly_ellipse_pts(32, 34.0, 9.2, 3.8, rng, 12, 0.22)
    parts.append(sketch_shape(lava, rng, fill="#F26419", stroke=_GOLD, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(wobbly_ellipse_pts(32, 34.0, 5.5, 2.0, rng, 10, 0.18), rng, fill=_GOLD_BRIGHT if f else _MARIGOLD, stroke=None, stroke_w=0, double_ink=False))
    parts.append(_op_skeleton(17, 62, rng, body_col="#6E3524", hat="hood", weapon="torch", ink=_INK_STONE, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_campana(seed: int = 0) -> str:
    """R4C2: Tolling Arch — centered gothic stone belfry arch, swinging bronze bell & grounded bell-ringer."""
    f = seed % 2
    rng = random.Random(4103 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_IRON)]
    arch = wobbly_poly_pts([(17, 69), (17, 32), (32, 14), (47, 32), (47, 69), (40, 69), (40, 34), (32, 23), (24, 34), (24, 69)], rng, 2, 0.35)
    parts.append(sketch_shape(arch, rng, fill="#B2ACB6", stroke=_INK_IRON, stroke_w=1.9))
    sw = 2.0 if f else -2.0
    bell = wobbly_poly_pts([(32, 28), (37 + sw * 0.5, 37), (40 + sw, 50), (24 + sw, 50), (27 + sw * 0.5, 37)], rng, 2, 0.3)
    parts.append(sketch_shape(bell, rng, fill="#968E60", stroke=_INK_IRON, stroke_w=1.8))
    parts.append(f'<circle cx="{32 + sw:.1f}" cy="52" r="2.6" fill="#595238" stroke="{_INK_IRON}" stroke-width="1.2"/>')
    parts.append(sketch_shape([(12, 37), (9, 44), (12, 51)], rng, fill=None, stroke="#72D6E8", stroke_w=2.0, closed=False, double_ink=False))
    parts.append(sketch_shape([(52, 37), (55, 44), (52, 51)], rng, fill=None, stroke="#72D6E8", stroke_w=2.0, closed=False, double_ink=False))
    parts.append(sketch_line(35 + sw * 0.4, 47, 46, 61, rng, stroke="#D4C29A", stroke_w=1.3, wobble=0.18))
    parts.append(_op_skeleton(47.5, 63, rng, body_col="#484359", hat="hood", ink=_INK_IRON, scale=0.76))
    return wrap_svg("\n".join(parts), 64, 80)


def svg_artillery_pinata(seed: int = 0) -> str:
    """R4C4: Steam Mortar — centered copper boiler mortar, cyan gauge, steam puff & grounded engineer."""
    f = seed % 2
    rng = random.Random(4102 + f)
    parts = [_iso_pad(rng, top_col="#C6D0D4", side_col="#87969C", ink=_INK_SEA)]
    parts.append(_iso_box(32, 67, 17, 6.8, 8, rng, "#859399", "#69777D", "#4D5A60", ink=_INK_SEA, stroke_w=1.6))
    boiler = wobbly_ellipse_pts(30.5, 48.5, 13.5, 11.5, rng, 16, 0.35)
    parts.append(sketch_shape(boiler, rng, fill="#C98448", stroke=_INK_SEA, stroke_w=1.9))
    mouth = wobbly_poly_pts([(14.5, 38.5), (24.5, 31.5), (30.5, 39.5), (20.5, 46.5)], rng, 1, 0.22)
    parts.append(sketch_shape(mouth, rng, fill="#A66834", stroke=_INK_SEA, stroke_w=1.8, double_ink=False))
    parts.append(f'<ellipse cx="19.5" cy="35" rx="5.5" ry="3.2" transform="rotate(-36 19.5 35)" fill="#243038" stroke="{_INK_SEA}" stroke-width="1.5"/>')
    parts.append(f'<circle cx="33.5" cy="51.5" r="4.8" fill="#5CE1E6" stroke="{_GOLD}" stroke-width="1.8"/>')
    parts.append(sketch_line(33.5, 51.5, 36.0, 49.0, rng, stroke=_INK_SEA, stroke_w=1.2, wobble=0.1))
    parts.append(sketch_shape(wobbly_rect_pts(41.5, 33.5, 5, 13, rng, 0.18), rng, fill=_GOLD, stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    puff = wobbly_ellipse_pts(46.5 + (1.4 if f else -1.0), 25.5, 5.5, 3.6, rng, 10, 0.35)
    parts.append(sketch_shape(puff, rng, fill="#E8F6F8", stroke="#8BAAB5", stroke_w=1.2, double_ink=False))
    parts.append(_op_skeleton(47, 61.5, rng, body_col="#4E5D66", hat="goggles", ink=_INK_SEA, scale=0.82))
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
