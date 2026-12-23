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
    """Cohesive terracotta-adobe watchtowers growing progressively taller from T1 to T3."""
    f = seed % 2
    rng = random.Random(1000 + tier * 37 + f)
    parts = [_iso_pad(rng)]
    if tier == 1:
        # T1: Low terracotta-adobe watchtower (h=16) + wooden top rail + 1 skeleton archer
        parts.append(_iso_box(32, 66, 15.5, 6.5, 16, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Arched doorway cleanly on right wall face + tiny slit on left face
        door = wobbly_poly_pts([(36, 70), (42.5, 67.5), (42.5, 59), (39.2, 56.5), (36, 59)], rng, 1, 0.18)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        parts.append(sketch_shape(wobbly_rect_pts(22, 56, 3.0, 5.2, rng, 0.14), rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        # Skeleton archer standing on parapet
        parts.append(_op_skeleton(32, 46, rng, body_col=_RUST_RED, hat="bandana", hat_col=_MARIGOLD, weapon="bow", scale=0.86))
        # Low wooden front parapet railing
        parts.append(sketch_line(17.5, 50, 32, 56, rng, stroke=_WOOD_D, stroke_w=2.4, wobble=0.2))
        parts.append(sketch_line(32, 56, 46.5, 50, rng, stroke=_WOOD_D, stroke_w=2.4, wobble=0.2))
        for px, py in ((18.5, 50), (32, 56), (45.5, 50)):
            parts.append(sketch_line(px, py + 1, px, py - 4.5, rng, stroke=_WOOD_D, stroke_w=1.8, wobble=0.15))
        parts.append(sketch_line(18.5, 45.8, 32, 51.8, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
        parts.append(sketch_line(32, 51.8, 45.5, 45.8, rng, stroke=_WOOD_L, stroke_w=1.8, wobble=0.2))
    elif tier == 2:
        # T2: Taller terracotta-adobe watchtower (h=24) + twin archers + cloth sun canopy
        parts.append(_iso_box(32, 66, 16.5, 6.8, 24, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Terracotta base plinth band & arched door on right face + twin slits on left
        parts.append(sketch_line(16.5, 63, 32, 69.5, rng, stroke=_ADOBE_R, stroke_w=2.2, wobble=0.2))
        parts.append(sketch_line(32, 69.5, 47.5, 63, rng, stroke="#9E623D", stroke_w=2.2, wobble=0.2))
        door = wobbly_poly_pts([(36, 70), (43, 67), (43, 57), (39.5, 54.5), (36, 57)], rng, 1, 0.18)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(sketch_shape(wobbly_rect_pts(20.5, 50, 2.8, 5.8, rng, 0.14), rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        parts.append(sketch_shape(wobbly_rect_pts(26, 52.5, 2.8, 5.8, rng, 0.14), rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        # Subtle terracotta-colored parapet lip + 3 marigolds
        for mx, my in ((23, 47.5), (32, 51), (41, 47.5)):
            parts.append(sketch_marigold(mx, my, 2.3, rng, _MARIGOLD))
        # Rear canopy posts behind archers
        for px, py in ((18.5, 42), (45.5, 42), (24, 38), (40, 38)):
            parts.append(sketch_line(px, py, px, py - 15, rng, stroke=_WOOD_D, stroke_w=1.8, wobble=0.18))
        # Twin skeleton archers
        parts.append(_op_skeleton(26, 37.5, rng, body_col="#4E5860", hat="bandana", hat_col=_RUST_RED, weapon="bow", scale=0.82))
        parts.append(_op_skeleton(38, 37.5, rng, body_col=_RUST_RED, hat="bandana", hat_col=_GOLD, weapon="bow", scale=0.82))
        # Adobe front parapet rim
        for mx, my in ((19, 43), (25.5, 46), (32, 48), (38.5, 46), (45, 43)):
            parts.append(sketch_shape(wobbly_rect_pts(mx - 2.3, my - 3.6, 4.6, 3.8, rng, 0.16), rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        # Taut cream cloth sun canopy on top
        canopy = wobbly_poly_pts([(15.5, 27), (32, 19), (48.5, 27), (32, 32)], rng, 2, 0.35)
        parts.append(sketch_shape(canopy, rng, fill="#F4EAD4", stroke=_INK_WARM, stroke_w=1.7))
    else:
        # T3: Tallest fortified terracotta-adobe bastion (h=32) + crenellations + marigold garland + pennant
        parts.append(_iso_box(32, 66, 17.2, 7.2, 32, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Reinforced base trim + arched iron-studded door on right face + twin arrow slits on left
        parts.append(sketch_line(16, 63, 32, 70, rng, stroke=_ADOBE_R, stroke_w=2.4, wobble=0.2))
        parts.append(sketch_line(32, 70, 48, 63, rng, stroke="#9E623D", stroke_w=2.4, wobble=0.2))
        door = wobbly_poly_pts([(36, 70), (43.5, 67), (43.5, 56.5), (39.8, 53.5), (36, 56.5)], rng, 1, 0.18)
        parts.append(sketch_shape(door, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        parts.append(sketch_line(36.5, 62, 43, 59.5, rng, stroke="#8B8D94", stroke_w=1.2, wobble=0.1))
        parts.append(sketch_shape(wobbly_rect_pts(20, 48, 2.8, 6.2, rng, 0.14), rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
        parts.append(sketch_shape(wobbly_rect_pts(26, 50.8, 2.8, 6.2, rng, 0.14), rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
        # Festive marigold garland draped across upper walls
        for mx, my in ((19.5, 41.5), (25.5, 44.5), (32, 46.5), (38.5, 44.5), (44.5, 41.5)):
            parts.append(sketch_marigold(mx, my, 2.6, rng, _MARIGOLD))
        # Tall flagpole behind archers + waving crimson-trimmed pennant
        parts.append(sketch_line(32, 33, 32, 7.5, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.18))
        wave = 1.2 if f else -0.8
        flag = wobbly_poly_pts([(32, 8.5), (43 + wave, 10.5), (42 + wave, 19.5), (32, 17.5)], rng, 1, 0.25)
        parts.append(sketch_shape(flag, rng, fill="#EDE0C2", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(sketch_line(35, 13, 40 + wave * 0.5, 15, rng, stroke=_RUST_RED, stroke_w=1.6, wobble=0.12))
        # Two elite skeleton archers on high parapet
        parts.append(_op_skeleton(25, 29.5, rng, body_col=_RUST_RED, hat="bandana", hat_col=_MARIGOLD, weapon="bow", scale=0.82))
        parts.append(_op_skeleton(39, 29.5, rng, body_col=_TURQ, hat="bandana", hat_col=_GOLD, weapon="bow", scale=0.82))
        # Heavy adobe crenellation merlons crowning the bastion
        for mx, my in ((17, 34), (24.5, 37.5), (32, 39.5), (39.5, 37.5), (47, 34)):
            parts.append(sketch_shape(wobbly_rect_pts(mx - 2.6, my - 5.2, 5.2, 5.6, rng, 0.2), rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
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
    # Skeleton sniper aiming a long, prominently visible sniper rifle far past the right parapet
    parts.append(_op_skeleton(29, 34, rng, body_col="#5C4430", hat="bandana", hat_col=_RUST_RED, weapon="", scale=0.94))
    # Front crenellation merlons flush with top parapet
    for mx, my in ((18.5, 36.5), (25, 39.5), (32, 41.5), (39, 39.5), (45.5, 36.5)):
        parts.append(sketch_shape(wobbly_rect_pts(mx - 2.5, my - 4.8, 5.0, 5.2, rng, 0.18), rng, fill="#DFD3BF", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    # Prominent long sniper rifle resting across parapet & extending cleanly out past the tower edge
    parts.append(sketch_line(28.5, 35.2, 40.5, 34.4, rng, stroke=_INK_WARM, stroke_w=4.4, wobble=0.1))
    parts.append(sketch_line(28.5, 35.2, 40.5, 34.4, rng, stroke="#7D4F2B", stroke_w=2.4, wobble=0.1))
    parts.append(sketch_line(37.5, 34.0, 61.5, 33.4, rng, stroke=_INK_WARM, stroke_w=3.6, wobble=0.1))
    parts.append(sketch_line(37.5, 34.0, 61.5, 33.4, rng, stroke="#4A4D56", stroke_w=1.8, wobble=0.1))
    parts.append(sketch_line(39.0, 33.4, 60.0, 32.9, rng, stroke="#B5BDC7", stroke_w=0.8, wobble=0.06))
    # Brass scope & muzzle tip
    parts.append(sketch_shape(wobbly_rect_pts(37.5, 30.8, 7.2, 2.2, rng, 0.1), rng, fill="#353842", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
    parts.append(sketch_line(59.8, 32.0, 59.8, 35.0, rng, stroke=_GOLD, stroke_w=1.8, wobble=0.06))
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
    """Mexican Revolution adobe buildings: T1 Casa de Adobe -> T2 Puesto Rebelde (canopy on posts) -> T3 Cuartel Revolucionario (tricolor flag)."""
    f = seed % 2
    rng = random.Random(2000 + tier * 41 + f)
    parts = [_iso_pad(rng)]
    if tier == 1:
        # T1: Simple Mexican adobe house (Casa de Adobe) with wooden vigas, door, window & red rebel kerchief
        parts.append(_iso_box(32, 66, 16.5, 6.8, 14, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Shallow recessed flat roof
        roof_in = wobbly_poly_pts([(20, 52), (32, 47.2), (44, 52), (32, 56.8)], rng, 1, 0.2)
        parts.append(sketch_shape(roof_in, rng, fill="#C4895D", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        # Projecting wooden roof beams (vigas) along left & right eaves
        for vx, vy in ((19, 55.5), (24, 57.5), (29, 59.5)):
            parts.append(f'<circle cx="{vx}" cy="{vy}" r="1.4" fill="{_WOOD_D}" stroke="{_INK_WARM}" stroke-width="0.8"/>')
        for vx, vy in ((36, 59.5), (41, 57.5), (46, 55.5)):
            parts.append(f'<circle cx="{vx}" cy="{vy}" r="1.4" fill="{_WOOD_D}" stroke="{_INK_WARM}" stroke-width="0.8"/>')
        # Plain wooden door on right face + small window on left face
        door = wobbly_rect_pts(36.5, 58, 7.2, 11.5, rng, 0.2)
        parts.append(sketch_shape(door, rng, fill="#5E3A24", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
        parts.append(sketch_line(40.1, 58, 40.1, 69.5, rng, stroke=_INK_WARM, stroke_w=1.0, wobble=0.1))
        win = wobbly_rect_pts(20.5, 59.5, 5.5, 5.2, rng, 0.16)
        parts.append(sketch_shape(win, rng, fill="#4A2B1D", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        # Red revolutionary kerchief banner draped beside entrance + warm wall lantern
        scarf = wobbly_poly_pts([(33.5, 58.5), (36, 59.5), (35.5, 65.5), (33.5, 64)], rng, 1, 0.18)
        parts.append(sketch_shape(scarf, rng, fill="#C93B2B", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
        parts.append(sketch_shape(wobbly_rect_pts(44.5, 59.5, 3.2, 4.2, rng, 0.14), rng, fill=_GOLD_BRIGHT, stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
    elif tier == 2:
        # T2: Upgraded rebel outpost (Puesto Rebelde) — taller adobe building + canopy roof on 4 posts + sandbags + crate
        parts.append(_iso_box(32, 65.5, 17, 7.0, 18.5, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Wooden vigas along eaves
        for vx, vy in ((19, 50.5), (24.5, 52.8), (30, 55.0)):
            parts.append(f'<circle cx="{vx}" cy="{vy}" r="1.3" fill="{_WOOD_D}" stroke="{_INK_WARM}" stroke-width="0.8"/>')
        # Arched reinforced doorway on right face + barred window on left
        door = wobbly_poly_pts([(36, 70), (43.5, 67), (43.5, 57), (39.8, 54.5), (36, 57)], rng, 1, 0.18)
        parts.append(sketch_shape(door, rng, fill="#4E3120", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        win = wobbly_rect_pts(20.5, 55, 5.8, 5.5, rng, 0.16)
        parts.append(sketch_shape(win, rng, fill="#3D2418", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        parts.append(sketch_line(23.4, 55, 23.4, 60.5, rng, stroke="#8B8D94", stroke_w=1.1, wobble=0.1))
        # Marigold trim above doorway
        for mx, my in ((36.5, 52.5), (40.5, 51), (44.5, 49.5)):
            parts.append(sketch_marigold(mx, my, 2.2, rng, _MARIGOLD))
        # Low sandbag barricade along front-left base + wooden supply crate on front-right
        for sx, sy in ((18, 65.5), (23, 68), (28, 70)):
            bag = wobbly_ellipse_pts(sx, sy, 3.8, 2.1, rng, 8, 0.2)
            parts.append(sketch_shape(bag, rng, fill="#DFCAA2", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
        crate = wobbly_rect_pts(44.5, 63, 5.5, 5.0, rng, 0.18)
        parts.append(sketch_shape(crate, rng, fill="#9A683B", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        parts.append(sketch_line(44.5, 65.5, 50, 65.5, rng, stroke=_INK_WARM, stroke_w=0.9, wobble=0.1))
        # Canopy roof held up on 4 wooden posts (daszek na słupkach)
        for px, py in ((18, 47.5), (32, 53), (46, 47.5), (32, 41.5)):
            parts.append(sketch_line(px, py, px, py - 12.5, rng, stroke=_WOOD_D, stroke_w=2.1, wobble=0.18))
        # Sloped terracotta/ochre revolutionary awning canopy
        canopy = wobbly_poly_pts([(13.5, 36.5), (32, 28.5), (50.5, 36.5), (32, 42.5)], rng, 2, 0.32)
        parts.append(sketch_shape(canopy, rng, fill="#C95838", stroke=_INK_WARM, stroke_w=1.8))
        parts.append(sketch_line(22, 33, 22, 39, rng, stroke="#9E3C22", stroke_w=1.2, wobble=0.15))
        parts.append(sketch_line(32, 29.5, 32, 42, rng, stroke="#9E3C22", stroke_w=1.2, wobble=0.15))
        parts.append(sketch_line(42, 33, 42, 39, rng, stroke="#9E3C22", stroke_w=1.2, wobble=0.15))
        # Small red revolutionary pennant on right roof post
        wave = 1.0 if f else -0.8
        parts.append(sketch_line(46, 35, 46, 25, rng, stroke=_WOOD_D, stroke_w=1.5, wobble=0.12))
        penn = wobbly_poly_pts([(46, 25.5), (54 + wave, 27.5), (46, 30.5)], rng, 1, 0.18)
        parts.append(sketch_shape(penn, rng, fill="#C93B2B", stroke=_INK_WARM, stroke_w=1.1, double_ink=False))
    else:
        # T3: Fortified Revolutionary HQ (Cuartel Revolucionario) — tall adobe fortress, iron gate, bell, crest & Mexican tricolor flag
        parts.append(_iso_box(32, 65.5, 18, 7.6, 25, rng, _ADOBE_TOP, _ADOBE_L, _ADOBE_R))
        # Recessed inner roof court + roof sandbags
        inner = wobbly_poly_pts([(19, 40.5), (32, 35), (45, 40.5), (32, 45.5)], rng, 1, 0.22)
        parts.append(sketch_shape(inner, rng, fill="#B87A52", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        for sx, sy in ((22, 42.5), (27, 44.5), (37, 44.5), (42, 42.5)):
            bag = wobbly_ellipse_pts(sx, sy, 3.2, 1.8, rng, 8, 0.18)
            parts.append(sketch_shape(bag, rng, fill="#DFCAA2", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        # Arched wrought-iron barred gateway on right wall face
        gate = wobbly_poly_pts([(36, 70), (46, 66), (46, 54.5), (41, 51.5), (36, 54.5)], rng, 1, 0.18)
        parts.append(sketch_shape(gate, rng, fill="#3D261C", stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
        for gx in (38.5, 41, 43.5):
            parts.append(sketch_line(gx, 53.5, gx, 68, rng, stroke="#9AA0A8", stroke_w=1.2, wobble=0.1))
        parts.append(sketch_line(36.5, 61, 45.5, 58, rng, stroke="#9AA0A8", stroke_w=1.1, wobble=0.1))
        # Revolutionary skull emblem shield on left wall face
        shield = wobbly_poly_pts([(18.5, 50.5), (26.5, 53), (25.5, 61.5), (22.5, 65), (19, 60.5)], rng, 1, 0.18)
        parts.append(sketch_shape(shield, rng, fill="#8C3326", stroke=_GOLD, stroke_w=1.4, double_ink=False))
        parts.append(sketch_calavera_skull(22.5, 57, 0.34, rng, _BONE, _GOLD, stroke=_INK_WARM))
        # Marigold garland over iron gate
        for mx, my in ((36.5, 48.5), (41, 47), (45.5, 45)):
            parts.append(sketch_marigold(mx, my, 2.3, rng, _MARIGOLD))
        # Fortified roof crenellations
        for mx, my in ((16.5, 40.5), (24, 43.8), (32, 46), (40, 43.8), (47.5, 40.5)):
            parts.append(sketch_shape(wobbly_rect_pts(mx - 2.5, my - 4.6, 5.0, 4.8, rng, 0.18), rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
        # Small adobe bell-gable + brass alarm bell on back-left roof
        gable = wobbly_poly_pts([(19, 36), (19, 26), (23, 23), (27, 26), (27, 36)], rng, 1, 0.18)
        parts.append(sketch_shape(gable, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
        parts.append(sketch_shape(wobbly_ellipse_pts(23, 30.5, 2.2, 2.8, rng, 8, 0.15), rng, fill="#3D261C", stroke=_INK_WARM, stroke_w=0.9, double_ink=False))
        parts.append(f'<circle cx="23" cy="31" r="1.5" fill="{_GOLD_BRIGHT}"/>')
        # Tall flagpole with waving Mexican Tricolor flag (Green - White - Red + gold crest)
        parts.append(sketch_line(33, 37, 33, 8.5, rng, stroke=_WOOD_D, stroke_w=2.0, wobble=0.16))
        wave = 1.2 if f else -0.8
        # Green stripe (hoist)
        f_green = wobbly_poly_pts([(33, 9.5), (38.5, 10.2), (38.5, 19.2), (33, 18.5)], rng, 1, 0.15)
        # White stripe (center)
        f_white = wobbly_poly_pts([(38.5, 10.2), (44.0 + wave * 0.5, 10.8), (44.0 + wave * 0.5, 19.8), (38.5, 19.2)], rng, 1, 0.15)
        # Red stripe (fly)
        f_red = wobbly_poly_pts([(44.0 + wave * 0.5, 10.8), (49.5 + wave, 11.4), (49.5 + wave, 20.4), (44.0 + wave * 0.5, 19.8)], rng, 1, 0.15)
        parts.append(sketch_shape(f_green, rng, fill="#1E8449", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        parts.append(sketch_shape(f_white, rng, fill="#FAF3E0", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        parts.append(sketch_shape(f_red, rng, fill="#C93B2B", stroke=_INK_WARM, stroke_w=1.0, double_ink=False))
        # Tiny golden eagle/emblem dot in center white band
        parts.append(f'<circle cx="{41.2 + wave * 0.25:.1f}" cy="15.0" r="1.4" fill="{_GOLD}"/>')
    return wrap_svg("\n".join(parts), 64, 80)


def svg_barracks_charro(seed: int = 0) -> str:
    """R3C2: Lasso Corral — rebuilt isometric desert ranch corral with 3D adobe walls, wooden gate, shaded awning, saguaro & coiled lassos."""
    rng = random.Random(2102 + seed % 2)
    parts = [_iso_pad(rng)]
    # Sandy dirt corral yard interior
    yard = wobbly_poly_pts([(12, 65), (32, 57), (52, 65), (32, 73)], rng, 2, 0.25)
    parts.append(sketch_shape(yard, rng, fill="#DEC397", stroke=_INK_WARM, stroke_w=1.2, double_ink=False))
    # 3D Back-left adobe corral wall (inner face + thick adobe top rim)
    bl_face = wobbly_poly_pts([(12, 64), (32, 56), (32, 46.5), (12, 54.5)], rng, 2, 0.25)
    bl_top = wobbly_poly_pts([(10.5, 53.5), (32, 45), (34, 46.2), (12.5, 54.8)], rng, 2, 0.2)
    parts.append(sketch_shape(bl_face, rng, fill=_ADOBE_R, stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(bl_top, rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    # 3D Back-right adobe corral wall
    br_face = wobbly_poly_pts([(32, 56), (51, 63.5), (51, 54.5), (32, 46.5)], rng, 2, 0.25)
    br_top = wobbly_poly_pts([(30, 46.2), (32, 45), (52.5, 53.5), (50.5, 54.8)], rng, 2, 0.2)
    parts.append(sketch_shape(br_face, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(br_top, rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    # Classic saguaro cactus with two arms & crimson blossom at right ranch corner
    parts.append(sketch_shape(wobbly_rect_pts(45.5, 39, 4.6, 17, rng, 0.2), rng, fill="#488E50", stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    parts.append(sketch_line(45.5, 48, 42.2, 47, rng, stroke="#488E50", stroke_w=3.2, wobble=0.1))
    parts.append(sketch_line(42.2, 47, 42.2, 42.5, rng, stroke="#488E50", stroke_w=3.2, wobble=0.1))
    parts.append(sketch_line(45.5, 48, 42.2, 47, rng, stroke=_INK_WARM, stroke_w=1.0, wobble=0.1))
    parts.append(sketch_line(50.1, 46, 53.2, 45, rng, stroke="#488E50", stroke_w=3.2, wobble=0.1))
    parts.append(sketch_line(53.2, 45, 53.2, 41, rng, stroke="#488E50", stroke_w=3.2, wobble=0.1))
    parts.append(f'<circle cx="47.8" cy="38.5" r="1.8" fill="{_RUST_RED}" stroke="{_INK_WARM}" stroke-width="0.8"/>')
    # Ranch saddle barrel & vaquero wrangler inside the corral
    barrel = wobbly_ellipse_pts(35.5, 58.5, 4.2, 3.0, rng, 10, 0.18)
    parts.append(sketch_shape(barrel, rng, fill="#966138", stroke=_INK_WARM, stroke_w=1.3, double_ink=False))
    parts.append(_op_skeleton(25.5, 60.5, rng, body_col="#7D4A2B", hat="sombrero", hat_col="#DFB864", scale=0.80))
    # Sturdy timber ranch shade awning over the left half of the corral (4 clean isometric posts)
    for px, py in ((14.5, 54.5), (30.5, 47.5), (24.5, 62), (39.5, 55.5)):
        parts.append(sketch_line(px, py, px, py - 15.5, rng, stroke=_WOOD_D, stroke_w=2.1, wobble=0.16))
    awning = wobbly_poly_pts([(12.5, 39.5), (31, 31.5), (42.5, 39.5), (24, 47.5)], rng, 2, 0.3)
    parts.append(sketch_shape(awning, rng, fill="#BA6236", stroke=_INK_WARM, stroke_w=1.8))
    parts.append(sketch_line(19, 36.8, 30.5, 44.5, rng, stroke="#8F4320", stroke_w=1.3, wobble=0.15))
    parts.append(sketch_line(25.5, 34, 37, 41.8, rng, stroke="#8F4320", stroke_w=1.3, wobble=0.15))
    # 3D Front-left adobe corral wall (closing the yard cleanly)
    fl_face = wobbly_poly_pts([(12, 65.5), (31, 73.5), (31, 65.5), (12, 57.5)], rng, 2, 0.22)
    fl_top = wobbly_poly_pts([(12, 57.5), (14, 56.5), (33, 64.5), (31, 65.5)], rng, 2, 0.18)
    parts.append(sketch_shape(fl_face, rng, fill=_ADOBE_L, stroke=_INK_WARM, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(fl_top, rng, fill=_ADOBE_TOP, stroke=_INK_WARM, stroke_w=1.4, double_ink=False))
    # Two bold coiled golden lassos hanging on the front-left wall (dark ink halo + bright rope!)
    for lx, ly in ((18.5, 66), (25.5, 69)):
        parts.append(f'<ellipse cx="{lx}" cy="{ly}" rx="3.5" ry="4.1" fill="none" stroke="{_INK_WARM}" stroke-width="3.6"/>')
        parts.append(f'<ellipse cx="{lx}" cy="{ly}" rx="3.5" ry="4.1" fill="none" stroke="{_GOLD_BRIGHT}" stroke-width="1.8"/>')
    # Front-right wooden corral gate (twin gateposts + two horizontal timber fence rails)
    for gx, gy in ((33.5, 73.5), (50.5, 65.5)):
        parts.append(sketch_line(gx, gy, gx, gy - 11.5, rng, stroke=_WOOD_D, stroke_w=2.8, wobble=0.15))
    parts.append(sketch_line(33.5, 69.5, 50.5, 61.5, rng, stroke=_INK_WARM, stroke_w=3.6, wobble=0.14))
    parts.append(sketch_line(33.5, 69.5, 50.5, 61.5, rng, stroke=_WOOD_L, stroke_w=2.0, wobble=0.14))
    parts.append(sketch_line(33.5, 64.8, 50.5, 56.8, rng, stroke=_INK_WARM, stroke_w=3.6, wobble=0.14))
    parts.append(sketch_line(33.5, 64.8, 50.5, 56.8, rng, stroke=_WOOD_L, stroke_w=2.0, wobble=0.14))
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
    """R4C3: Tidewarden Dock — pure wooden pier centered over turquoise cenote water (no stone block)."""
    f = seed % 2
    rng = random.Random(2103 + f)
    parts = [_iso_pad(rng, top_col="#C6D4D6", side_col="#879BA1", ink=_INK_SEA)]
    # Shimmering turquoise cenote water pool across the pad
    pool = wobbly_poly_pts([(10, 67), (32, 59.2), (54, 67), (32, 74.5)], rng, 2, 0.3)
    parts.append(sketch_shape(pool, rng, fill="#4EC2D4", stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    parts.append(sketch_line(17, 67.5, 25, 67.5, rng, stroke="#A6EEF7", stroke_w=1.1, wobble=0.18))
    parts.append(sketch_line(39, 68.5, 47, 68.5, rng, stroke="#A6EEF7", stroke_w=1.1, wobble=0.18))
    # Rear pilings standing in water
    for px, py in ((32, 55.5), (17, 62), (47, 62)):
        parts.append(sketch_line(px, py + 7, px, py - 10, rng, stroke=_INK_SEA, stroke_w=4.4, wobble=0.12))
        parts.append(sketch_line(px, py + 7, px, py - 10, rng, stroke="#694529", stroke_w=2.4, wobble=0.12))
    # 3D centered wooden pier deck (front thickness beams + plank top)
    edge_l = wobbly_poly_pts([(14, 61.5), (32, 69), (32, 72.5), (14, 65)], rng, 2, 0.2)
    edge_r = wobbly_poly_pts([(32, 69), (50, 61.5), (50, 65), (32, 72.5)], rng, 2, 0.2)
    parts.append(sketch_shape(edge_l, rng, fill="#7D5230", stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    parts.append(sketch_shape(edge_r, rng, fill="#633F24", stroke=_INK_SEA, stroke_w=1.4, double_ink=False))
    deck = wobbly_poly_pts([(14, 61.5), (32, 54), (50, 61.5), (32, 69)], rng, 2, 0.25)
    parts.append(sketch_shape(deck, rng, fill="#A67347", stroke=_INK_SEA, stroke_w=1.7, double_ink=False))
    # Crisp wooden plank lines across the pier
    for i in range(1, 5):
        t = i / 5.0
        parts.append(sketch_line(14 + 18 * t, 61.5 - 7.5 * t, 32 + 18 * t, 69 - 7.5 * t, rng, stroke="#6E482A", stroke_w=1.2, wobble=0.1))
    # Small coiled rope on pier deck
    parts.append(f'<ellipse cx="26" cy="61.5" rx="4.0" ry="2.2" fill="none" stroke="{_INK_SEA}" stroke-width="3.0"/>')
    parts.append(f'<ellipse cx="26" cy="61.5" rx="4.0" ry="2.2" fill="none" stroke="#E0C692" stroke-width="1.5"/>')
    # Front-center & side bollards + sagging hemp dock ropes
    for px, py in ((17, 62.5), (32, 69.5), (47, 62.5)):
        parts.append(sketch_line(px, py + 4.5, px, py - 10.5, rng, stroke=_INK_SEA, stroke_w=4.4, wobble=0.14))
        parts.append(sketch_line(px, py + 4.5, px, py - 10.5, rng, stroke="#855834", stroke_w=2.4, wobble=0.14))
        parts.append(f'<ellipse cx="{px}" cy="{py + 5.0}" rx="3.4" ry="1.2" fill="none" stroke="#B5F2FA" stroke-width="1.0"/>')
    parts.append(sketch_line(17, 54.5, 32, 48, rng, stroke="#DFC592", stroke_w=1.7, wobble=0.35))
    parts.append(sketch_line(32, 48, 47, 54.5, rng, stroke="#DFC592", stroke_w=1.7, wobble=0.35))
    parts.append(sketch_line(17, 55.5, 32, 62.5, rng, stroke="#DFC592", stroke_w=1.6, wobble=0.35))
    # Hanging brass dock lantern on back-center piling
    sway = 0.8 if f else -0.6
    parts.append(sketch_line(32, 46, 32 + sway, 51, rng, stroke=_INK_SEA, stroke_w=1.1, wobble=0.08))
    parts.append(sketch_shape(wobbly_rect_pts(30 + sway, 50.5, 4.0, 4.8, rng, 0.14), rng, fill=_GOLD_BRIGHT, stroke=_INK_SEA, stroke_w=1.1, double_ink=False))
    return wrap_svg("\n".join(parts), 64, 80)


# ===========================================================================
# 3. INCENSE SHRINE (T1, T2, T3 + Helio Spire, Spirit Prism, Soul Guillotine)
# ===========================================================================

def _wax_candle(cx: float, base_y: float, h: float, rng: random.Random, ink: str = _INK_STONE, glow_r: float = 1.0) -> str:
    """Natural-looking wax vigil candle with melted top, dark wick & teardrop flame."""
    top_y = base_y - h
    parts = []
    # Cream wax cylinder with subtle shadow & melted rim
    body = wobbly_rect_pts(cx - 1.5, top_y, 3.0, h, rng, 0.12)
    parts.append(sketch_shape(body, rng, fill="#FAF0DA", stroke=ink, stroke_w=0.95, double_ink=False))
    parts.append(f'<ellipse cx="{cx:.1f}" cy="{top_y:.1f}" rx="1.5" ry="0.65" fill="#EDE0C2" stroke="{ink}" stroke-width="0.7"/>')
    # Tiny dark wick connecting wax cleanly to flame
    parts.append(sketch_line(cx, top_y, cx, top_y - 1.4, rng, stroke=ink, stroke_w=0.9, wobble=0.05))
    # Soft warm flame halo + crisp teardrop outer & inner flame
    fy = top_y - 3.0
    parts.append(f'<circle cx="{cx:.1f}" cy="{fy:.1f}" r="{3.1 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.26"/>')
    flame_out = [(cx, top_y - 5.4), (cx + 1.65, top_y - 2.6), (cx, top_y - 1.2), (cx - 1.65, top_y - 2.6)]
    flame_in = [(cx, top_y - 4.1), (cx + 0.85, top_y - 2.5), (cx, top_y - 1.7), (cx - 0.85, top_y - 2.5)]
    parts.append(sketch_shape(flame_out, rng, fill=_MARIGOLD, stroke=ink, stroke_w=0.65, double_ink=False))
    parts.append(sketch_shape(flame_in, rng, fill="#FFF2A6", stroke=None, stroke_w=0, double_ink=False))
    return "\n".join(parts)


def svg_mage_t(tier: int, seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(3000 + tier * 43 + f)
    parts = [_iso_pad(rng, top_col=_STONE_TOP, side_col=_STONE_SIDE, ink=_INK_STONE)]
    glow_r = 1.15 if f else 0.95
    if tier == 1:
        # T1: Low stone step with floating spirit skull at the EXACT same position as T2 & T3 (32, 41) + hooded acolyte
        parts.append(_iso_box(32, 67.5, 14.8, 6.0, 4.5, rng, "#D4CEC6", "#B6AEA4", "#8E877E", ink=_INK_STONE))
        parts.append(f'<ellipse cx="32" cy="62.2" rx="5.6" ry="2.0" fill="{_GOLD_BRIGHT}" fill-opacity="0.24"/>')
        parts.append(f'<circle cx="32" cy="41.0" r="{6.8 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.28"/>')
        parts.append(sketch_calavera_skull(32, 41.0, 0.58, rng, _BONE, _MARIGOLD, stroke=_INK_STONE, glow_eyes=_GOLD_BRIGHT))
        parts.append(_op_skeleton(17.0, 63, rng, body_col="#7A5A8C", hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    elif tier == 2:
        # T2: Lowered 2-tier steps + side stone pillars curving inward as nascent T3 arch + floating skull at (32, 41) + 3 wax candles
        parts.append(_iso_box(32, 67.5, 17.5, 6.8, 4.5, rng, "#CEC7BE", "#ADA69C", "#878077", ink=_INK_STONE))
        parts.append(_iso_box(32, 63.0, 12.2, 4.8, 4.0, rng, "#DBD4CB", "#B8B1A7", "#918A81", ink=_INK_STONE))
        # Left & right partial stone arch pillars matching T3's column positions & curving slightly inward at the top
        pillar_l = wobbly_poly_pts([(17, 67), (17, 42.5), (20.8, 36.5), (25.2, 38.8), (23, 43.5), (23, 67)], rng, 2, 0.25)
        pillar_r = wobbly_poly_pts([(47, 67), (47, 42.5), (43.2, 36.5), (38.8, 38.8), (41, 43.5), (41, 67)], rng, 2, 0.25)
        parts.append(sketch_shape(pillar_l, rng, fill="#B8B2A9", stroke=_INK_STONE, stroke_w=1.6))
        parts.append(sketch_shape(pillar_r, rng, fill="#B8B2A9", stroke=_INK_STONE, stroke_w=1.6))
        # Subtle stone block seams on the growing pillars
        for sy in (56, 47):
            parts.append(sketch_line(17.5, sy, 22.5, sy, rng, stroke=_INK_STONE, stroke_w=0.9, wobble=0.08))
            parts.append(sketch_line(41.5, sy, 46.5, sy, rng, stroke=_INK_STONE, stroke_w=0.9, wobble=0.08))
        # Subtle levitation glow on upper step proving clear open air under the skull
        parts.append(f'<ellipse cx="32" cy="58.2" rx="5.8" ry="2.1" fill="{_GOLD_BRIGHT}" fill-opacity="0.28"/>')
        parts.append(f'<circle cx="32" cy="41.0" r="{8.2 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.32"/>')
        parts.append(sketch_calavera_skull(32, 41.0, 0.65, rng, _BONE, _MARIGOLD, stroke=_INK_STONE, glow_eyes=_GOLD_BRIGHT))
        # 3 natural teardrop-flame candles neatly spaced between the side pillars (fewer than T3's 4 candles)
        for cx, cy, ch in ((25.8, 66.5, 5.6), (32.0, 68.5, 6.2), (38.2, 66.5, 5.6)):
            parts.append(_wax_candle(cx, cy, ch, rng, _INK_STONE, glow_r))
        parts.append(_op_skeleton(15.5, 63, rng, body_col=_PURPLE, hat="hood", weapon="staff", ink=_INK_STONE, scale=0.76))
    else:
        # T3: Stone archway shrine, floating golden skull aligned with T2 at (32, 41), 4 natural wax candles & priest
        arch = wobbly_poly_pts([(17, 68), (17, 33), (24, 21), (40, 21), (47, 33), (47, 68), (41, 68), (41, 35), (36, 27), (28, 27), (23, 35), (23, 68)], rng, 2, 0.35)
        parts.append(sketch_shape(arch, rng, fill="#B5AFA6", stroke=_INK_STONE, stroke_w=1.8))
        parts.append(f'<circle cx="32" cy="41.0" r="{9.5 * glow_r:.1f}" fill="{_GOLD_BRIGHT}" fill-opacity="0.34"/>')
        parts.append(sketch_calavera_skull(32, 41.0, 0.72, rng, _GOLD_BRIGHT, _MARIGOLD, stroke=_INK_STONE, glow_eyes=_BONE))
        for cx, cy, ch in ((24.5, 67.5, 6.2), (29.5, 69.5, 7.2), (34.5, 69.5, 6.8), (39.5, 67.5, 6.0)):
            parts.append(_wax_candle(cx, cy, ch, rng, _INK_STONE, glow_r))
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
    """R4C4: Steam Mortar — larger right-facing copper boiler mortar seated directly on pad (no step), cyan gauge, rear steam pipe & grounded engineer."""
    f = seed % 2
    rng = random.Random(4102 + f)
    parts = [_iso_pad(rng, top_col="#C6D0D4", side_col="#87969C", ink=_INK_SEA)]
    # Rear brass steam pipe + animated puff on the left side
    parts.append(sketch_shape(wobbly_rect_pts(18.5, 31, 5.5, 16, rng, 0.18), rng, fill=_GOLD, stroke=_INK_SEA, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(17.5, 29.5, 7.5, 2.8, rng, 0.12), rng, fill="#B88728", stroke=_INK_SEA, stroke_w=1.2, double_ink=False))
    puff = wobbly_ellipse_pts(18.5 + (-1.4 if f else 1.2), 23.0, 6.2, 4.0, rng, 10, 0.35)
    parts.append(sketch_shape(puff, rng, fill="#E8F6F8", stroke="#8BAAB5", stroke_w=1.2, double_ink=False))
    # Heavy cast-iron cradle feet seated directly on the isometric pad (no stone step!)
    cradle = wobbly_poly_pts([(21, 66), (45, 66), (48, 70), (19, 70)], rng, 2, 0.22)
    parts.append(sketch_shape(cradle, rng, fill="#4E5B63", stroke=_INK_SEA, stroke_w=1.6, double_ink=False))
    # Enlarged copper boiler body centered cleanly on pad
    boiler = wobbly_ellipse_pts(33.5, 53.5, 15.8, 14.0, rng, 16, 0.35)
    parts.append(sketch_shape(boiler, rng, fill="#CE8749", stroke=_INK_SEA, stroke_w=2.0))
    # Riveted copper belly band
    parts.append(sketch_line(19, 54, 48, 54, rng, stroke="#9E602E", stroke_w=2.4, wobble=0.2))
    # Wide copper mortar barrel facing UP-RIGHT
    mouth = wobbly_poly_pts([(37, 41), (48.5, 32), (55.5, 41), (43.5, 50)], rng, 1, 0.24)
    parts.append(sketch_shape(mouth, rng, fill="#AD6A34", stroke=_INK_SEA, stroke_w=1.9, double_ink=False))
    parts.append(f'<ellipse cx="52.0" cy="36.5" rx="6.2" ry="3.6" transform="rotate(38 52.0 36.5)" fill="#222E36" stroke="{_GOLD}" stroke-width="1.8"/>')
    parts.append(f'<ellipse cx="52.0" cy="36.5" rx="6.8" ry="4.2" transform="rotate(38 52.0 36.5)" fill="none" stroke="{_INK_SEA}" stroke-width="1.2"/>')
    # Large glowing cyan pressure gauge + needle on front of boiler
    parts.append(f'<circle cx="32.5" cy="56.5" r="5.6" fill="#5CE1E6" stroke="{_GOLD}" stroke-width="2.0"/>')
    parts.append(f'<circle cx="32.5" cy="56.5" r="6.3" fill="none" stroke="{_INK_SEA}" stroke-width="1.1"/>')
    parts.append(sketch_line(32.5, 56.5, 35.8, 53.5, rng, stroke=_INK_SEA, stroke_w=1.4, wobble=0.08))
    parts.append(f'<circle cx="32.5" cy="56.5" r="1.2" fill="{_INK_SEA}"/>')
    # Grounded skeleton steam engineer with goggles on the left corner of the pad
    parts.append(_op_skeleton(16.5, 62.5, rng, body_col="#4E5D66", hat="goggles", ink=_INK_SEA, scale=0.84))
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
