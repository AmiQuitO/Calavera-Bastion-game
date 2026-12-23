"""Procedural hand-drawn Dia de los Muertos SVG generators for enemies, bosses, and soldiers."""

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
    INK_HEX,
    MAGENTA_HEX,
    MARIGOLD_HEX,
    PURPLE_HEX,
    SUGAR_WHITE_HEX,
    TEAL_HEX,
    TURQUOISE_HEX,
    YELLOW_HEX,
)


def _ground_shadow(cx: float, cy: float, rx: float, ry: float, rng: random.Random, col: str = "#8f6b47") -> str:
    pts = wobbly_ellipse_pts(cx, cy, rx, ry, rng, 14, 0.5)
    return sketch_shape(pts, rng, fill=col, fill_opacity=0.40, stroke_w=0, double_ink=False)


def _glow_halo(
    pts: list[tuple[float, float]],
    rng: random.Random,
    glow_col: str = TURQUOISE_HEX,
    stroke_w: float = 4.4,
    opacity: float = 0.55,
    closed: bool = True,
) -> str:
    """Soft bright outer contour so Biome 2 night spirits pop clearly against #5b4a6b/#8a7896."""
    d_pts = " ".join(
        ([f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"] + [f"L {x:.2f} {y:.2f}" for x, y in pts[1:]] + (["Z"] if closed else []))
        if pts
        else []
    )
    if not d_pts:
        return ""
    return (
        f'<path d="{d_pts}" fill="none" stroke="{glow_col}" stroke-opacity="{opacity:.2f}" '
        f'stroke-width="{stroke_w:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _night_shape(
    pts: list[tuple[float, float]],
    rng: random.Random,
    fill: str,
    contour: str = SUGAR_WHITE_HEX,
    glow: str | None = TURQUOISE_HEX,
    stroke_w: float = 2.0,
    closed: bool = True,
    fill_opacity: float = 1.0,
) -> str:
    """Draws a Biome 2 shape with bright halo + crisp luminous contour."""
    parts = []
    if glow:
        parts.append(_glow_halo(pts, rng, glow_col=glow, stroke_w=stroke_w + 2.4, opacity=0.45, closed=closed))
    parts.append(
        sketch_shape(
            pts,
            rng,
            fill=fill,
            stroke=contour,
            stroke_w=stroke_w,
            closed=closed,
            fill_opacity=fill_opacity,
            double_ink=False,
        )
    )
    return "\n".join(parts)


# ===========================================================================
# BIOME 1 ENEMIES (Marigold Desert, 48x48)
# ===========================================================================

def svg_scarab(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2001 + f)
    bob = -0.8 if f else 0.7
    parts = [_ground_shadow(24, 39, 13, 4.5, rng)]
    # Six scuttling beetle legs
    for side in (-1, 1):
        for idx, ly in enumerate((19, 25, 31)):
            lift = (-1.4 if (idx + f) % 2 == 0 else 1.0)
            x0, x1, x2 = 24 + side * 8, 24 + side * 16, 24 + side * 18
            parts.append(sketch_line(x0, ly, x1, ly - 2 + lift, rng, stroke=INK_HEX, stroke_w=2.0, wobble=0.35))
            parts.append(sketch_line(x1, ly - 2 + lift, x2, ly + 3 + lift, rng, stroke=INK_HEX, stroke_w=1.8, wobble=0.35))
    # Golden-teal carapace
    shell = wobbly_ellipse_pts(24, 25 + bob, 11.5, 13, rng, 18, 0.75)
    parts.append(sketch_shape(shell, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=2.1))
    # Wing split & marigold folk-art markings
    parts.append(sketch_line(24, 17 + bob, 24, 37 + bob, rng, stroke=INK_HEX, stroke_w=1.7, wobble=0.3))
    parts.append(sketch_marigold(24, 25 + bob, 5.2, rng, MARIGOLD_HEX))
    for sx in (18.5, 29.5):
        parts.append(f'<circle cx="{sx:.1f}" cy="{31 + bob:.1f}" r="2.2" fill="{YELLOW_HEX}" stroke="{INK_HEX}" stroke-width="1.0"/>')
    # Head & golden horns
    head = wobbly_ellipse_pts(24, 12.5 + bob, 6.5, 4.5, rng, 12, 0.45)
    parts.append(sketch_shape(head, rng, fill="#e69d24", stroke=INK_HEX, stroke_w=1.9, double_ink=False))
    horn_l = wobbly_poly_pts([(19, 10 + bob), (15, 5 + bob), (21, 8 + bob)], rng, 2, 0.3)
    horn_r = wobbly_poly_pts([(29, 10 + bob), (33, 5 + bob), (27, 8 + bob)], rng, 2, 0.3)
    parts.append(sketch_shape(horn_l, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(horn_r, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_eyes(24, 12 + bob, 4.6, 1.4, rng, angry=True, glow=YELLOW_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_coyote(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2002 + f)
    stride = 2.5 if f else -2.5
    parts = [_ground_shadow(24, 41, 15, 4, rng)]
    # Tail plumed in magenta/bone
    tail = wobbly_poly_pts([(13, 25), (5, 19 - stride * 0.4), (7, 25 - stride * 0.3), (14, 29)], rng, 2, 0.5)
    parts.append(sketch_shape(tail, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Running legs
    for lx, dx in ((15, -stride), (20, stride), (28, -stride), (32, stride)):
        parts.append(sketch_line(lx, 30, lx + dx, 40, rng, stroke=SUGAR_WHITE_HEX, stroke_w=3.0, wobble=0.4))
        parts.append(sketch_line(lx, 30, lx + dx, 40, rng, stroke=INK_HEX, stroke_w=1.6, wobble=0.3))
    # Skeletal torso
    torso = wobbly_ellipse_pts(23, 25, 11.5, 6.8, rng, 16, 0.65)
    parts.append(sketch_shape(torso, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.1))
    # Turquoise & magenta painted rib stripes
    for rx, col in ((18, TURQUOISE_HEX), (22, MAGENTA_HEX), (26, TURQUOISE_HEX)):
        parts.append(sketch_line(rx, 20.5, rx - 1, 29.5, rng, stroke=col, stroke_w=2.2, wobble=0.3))
        parts.append(sketch_line(rx, 20.5, rx - 1, 29.5, rng, stroke=INK_HEX, stroke_w=0.9, wobble=0.2))
    # Coyote skull head with pointed ears & snout
    ear1 = wobbly_poly_pts([(29, 13), (27, 5), (33, 10)], rng, 2, 0.3)
    ear2 = wobbly_poly_pts([(34, 13), (36, 5), (38, 12)], rng, 2, 0.3)
    parts.append(sketch_shape(ear1, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    parts.append(sketch_shape(ear2, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    head = wobbly_poly_pts([(28, 13), (37, 12), (44, 17), (43, 21), (32, 22), (27, 18)], rng, 2, 0.45)
    parts.append(sketch_shape(head, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.0))
    parts.append(f'<circle cx="36.5" cy="15.5" r="2.0" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="36.8" cy="15.2" r="0.9" fill="{MARIGOLD_HEX}"/>')
    parts.append(sketch_line(38, 19.5, 43, 19.5, rng, stroke=INK_HEX, stroke_w=1.4, wobble=0.2))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_armadillo(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2003 + f)
    bob = -0.6 if f else 0.6
    parts = [_ground_shadow(24, 40, 16, 4.5, rng)]
    # Stubby clawed feet
    for fx in (14, 21, 29, 34):
        shift = 1.0 if ((fx + f) % 2 == 0) else -0.5
        foot = wobbly_ellipse_pts(fx + shift, 37.5, 3.2, 2.4, rng, 10, 0.3)
        parts.append(sketch_shape(foot, rng, fill="#8f5034", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    # Armored tail
    tail = wobbly_poly_pts([(10, 31 + bob), (4, 34 + bob), (9, 35 + bob)], rng, 2, 0.4)
    parts.append(sketch_shape(tail, rng, fill="#b86b3a", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Terracotta & brass banded dome shell
    shell = wobbly_poly_pts([(8, 33 + bob), (11, 20 + bob), (20, 13 + bob), (30, 14 + bob), (36, 25 + bob), (35, 34 + bob)], rng, 3, 0.7)
    parts.append(sketch_shape(shell, rng, fill="#c95b3c", stroke=INK_HEX, stroke_w=2.3))
    # Brass armor bands
    for bx, col in ((16, "#eab447"), (22, "#d9922b"), (28, "#eab447")):
        band = wobbly_poly_pts([(bx - 2, 16 + bob), (bx + 2, 15 + bob), (bx + 3, 33 + bob), (bx - 2, 33 + bob)], rng, 2, 0.35)
        parts.append(sketch_shape(band, rng, fill=col, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # Painted skull crest on shell flank
    parts.append(sketch_calavera_skull(22, 24 + bob, 0.65, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX))
    # Armored snout head
    head = wobbly_poly_pts([(33, 25 + bob), (43, 28 + bob), (43, 33 + bob), (34, 34 + bob)], rng, 2, 0.4)
    parts.append(sketch_shape(head, rng, fill="#d9922b", stroke=INK_HEX, stroke_w=2.0, double_ink=False))
    parts.append(f'<circle cx="38" cy="29.5" r="1.6" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="38.2" cy="29.2" r="0.7" fill="{YELLOW_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_buzzard(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2004 + f)
    flap = -6.0 if f else 5.0
    parts = [_ground_shadow(24, 42, 11, 3, rng)]
    # Spread wings (top & bottom/side folk-art feathers)
    lw = wobbly_poly_pts([(21, 22), (5, 13 + flap), (7, 22 + flap * 0.5), (18, 27)], rng, 3, 0.7)
    rw = wobbly_poly_pts([(27, 22), (43, 13 + flap), (41, 22 + flap * 0.5), (30, 27)], rng, 3, 0.7)
    parts.append(sketch_shape(lw, rng, fill="#45322e", stroke=INK_HEX, stroke_w=2.1))
    parts.append(sketch_shape(rw, rng, fill="#45322e", stroke=INK_HEX, stroke_w=2.1))
    # Teal & marigold wing tip bars
    parts.append(sketch_line(8, 17 + flap * 0.8, 16, 23, rng, stroke=TURQUOISE_HEX, stroke_w=2.2, wobble=0.3))
    parts.append(sketch_line(40, 17 + flap * 0.8, 32, 23, rng, stroke=TURQUOISE_HEX, stroke_w=2.2, wobble=0.3))
    # Tail fan
    tail = wobbly_poly_pts([(20, 31), (28, 31), (31, 39), (17, 39)], rng, 2, 0.5)
    parts.append(sketch_shape(tail, rng, fill="#382825", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Body & vivid marigold feather ruff
    body = wobbly_ellipse_pts(24, 26, 7.5, 9, rng, 14, 0.6)
    parts.append(sketch_shape(body, rng, fill="#543c36", stroke=INK_HEX, stroke_w=2.1))
    ruff = wobbly_ellipse_pts(24, 18, 7, 4.2, rng, 12, 0.7)
    parts.append(sketch_shape(ruff, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    # Pale bone-pink vulture head & hooked beak
    head = wobbly_ellipse_pts(24, 12, 4.8, 4.5, rng, 12, 0.4)
    parts.append(sketch_shape(head, rng, fill="#e87a70", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    beak = wobbly_poly_pts([(27, 10), (35, 13), (28, 15)], rng, 2, 0.3)
    parts.append(sketch_shape(beak, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(f'<circle cx="25.5" cy="11.5" r="1.5" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="25.8" cy="11.2" r="0.6" fill="{SUGAR_WHITE_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_gila_shaman(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2005 + f)
    bob = -0.7 if f else 0.7
    parts = [_ground_shadow(24, 41, 12, 4, rng)]
    # Lizard tail curling out
    tail = wobbly_poly_pts([(15, 34), (7, 36 + bob), (9, 39 + bob), (17, 37)], rng, 2, 0.45)
    parts.append(sketch_shape(tail, rng, fill="#d97236", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    # Shaman robe + magenta sash
    robe = wobbly_poly_pts([(14, 39), (33, 39), (30, 20 + bob), (17, 20 + bob)], rng, 3, 0.6)
    parts.append(sketch_shape(robe, rng, fill="#356e68", stroke=INK_HEX, stroke_w=2.1))
    sash = wobbly_rect_pts(16, 27 + bob, 15, 4.5, rng, 0.35)
    parts.append(sketch_shape(sash, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # Hooded Gila monster head (spotted orange & black)
    hood = wobbly_poly_pts([(14, 21 + bob), (24, 6 + bob), (33, 21 + bob)], rng, 3, 0.55)
    parts.append(sketch_shape(hood, rng, fill="#9c4268", stroke=INK_HEX, stroke_w=2.0))
    snout = wobbly_ellipse_pts(24, 16.5 + bob, 6.5, 4.8, rng, 12, 0.45)
    parts.append(sketch_shape(snout, rng, fill="#e87e38", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    parts.append(sketch_eyes(24, 15.5 + bob, 5.2, 1.5, rng, glow=TURQUOISE_HEX))
    # Glowing teal healing staff
    parts.append(sketch_line(37, 39, 39, 13 + bob, rng, stroke="#7a4c28", stroke_w=2.5, wobble=0.35))
    orb_r = 5.2 if f else 4.2
    parts.append(f'<circle cx="39" cy="{11 + bob:.1f}" r="{orb_r + 2.2:.1f}" fill="{TURQUOISE_HEX}" fill-opacity="0.35"/>')
    orb = wobbly_ellipse_pts(39, 11 + bob, orb_r, orb_r, rng, 12, 0.45)
    parts.append(sketch_shape(orb, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(f'<circle cx="39" cy="{11 + bob:.1f}" r="1.8" fill="{SUGAR_WHITE_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_tumbleweed(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2006 + f)
    rot = 0.25 if f else -0.15
    parts = [_ground_shadow(24, 40, 12, 3.8, rng)]
    # Tangled thorny ball
    ball = wobbly_ellipse_pts(24, 24, 13.5, 13, rng, 20, 2.2)
    parts.append(sketch_shape(ball, rng, fill="#b88848", stroke="#5c3e1e", stroke_w=2.0))
    # Inner tangled twigs & magenta/marigold thorns
    for i in range(7):
        a = rot + i * (math.tau / 7)
        x1 = 24 + 5 * math.cos(a)
        y1 = 24 + 5 * math.sin(a)
        x2 = 24 + 14.5 * math.cos(a + 0.5)
        y2 = 24 + 14.5 * math.sin(a + 0.5)
        parts.append(sketch_line(x1, y1, x2, y2, rng, stroke="#6e4b26", stroke_w=1.7, wobble=1.1))
    # Inner ring swirl
    swirl = wobbly_ellipse_pts(24, 24, 8, 7.5, rng, 14, 1.3)
    parts.append(sketch_shape(swirl, rng, fill=None, stroke="#7d562c", stroke_w=1.4, double_ink=False))
    # Mischievous glowing eyes
    parts.append(f'<circle cx="19.5" cy="23" r="2.6" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="28.5" cy="23" r="2.6" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="19.5" cy="23" r="1.4" fill="{YELLOW_HEX}"/>')
    parts.append(f'<circle cx="28.5" cy="23" r="1.4" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_line(17, 19.5, 22, 21, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.2))
    parts.append(sketch_line(31, 19.5, 26, 21, rng, stroke=INK_HEX, stroke_w=1.5, wobble=0.2))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_rattler(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2007 + f)
    sway = 1.4 if f else -1.2
    parts = [_ground_shadow(24, 41, 15, 4.2, rng)]
    # Coiled serpent body
    coil_bot = wobbly_ellipse_pts(23, 34, 13, 5.8, rng, 18, 0.7)
    coil_mid = wobbly_ellipse_pts(22, 27, 10, 4.8, rng, 16, 0.6)
    parts.append(sketch_shape(coil_bot, rng, fill="#7c9c43", stroke=INK_HEX, stroke_w=2.1))
    parts.append(sketch_shape(coil_mid, rng, fill="#92b84f", stroke=INK_HEX, stroke_w=2.0))
    # Folk-art diamond bands
    for dx in (15, 22, 29):
        parts.append(sketch_shape(wobbly_poly_pts([(dx, 31), (dx + 2.5, 34), (dx, 37), (dx - 2.5, 34)], rng, 1, 0.2), rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.0, double_ink=False))
    # Shaking rattle tail on left
    for idx, rx in enumerate((9, 6.5, 4.5)):
        rt = wobbly_ellipse_pts(rx, 25 - idx * 2.5 + sway * 0.5, 2.3, 2.0, rng, 8, 0.25)
        parts.append(sketch_shape(rt, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    # Neck & horned viper head
    neck = wobbly_poly_pts([(24, 26), (30, 16 + sway * 0.4), (34, 18 + sway * 0.4), (29, 28)], rng, 2, 0.4)
    parts.append(sketch_shape(neck, rng, fill="#92b84f", stroke=INK_HEX, stroke_w=1.9, double_ink=False))
    head = wobbly_poly_pts([(26, 13 + sway * 0.4), (39, 13 + sway * 0.4), (42, 18 + sway * 0.4), (32, 20 + sway * 0.4)], rng, 2, 0.45)
    parts.append(sketch_shape(head, rng, fill="#a4cc5c", stroke=INK_HEX, stroke_w=2.0))
    # Horns & magenta/lime fangs + forked tongue
    parts.append(sketch_line(29, 13 + sway * 0.4, 27, 8 + sway * 0.4, rng, stroke=INK_HEX, stroke_w=1.8, wobble=0.2))
    parts.append(sketch_line(34, 13 + sway * 0.4, 33, 8 + sway * 0.4, rng, stroke=INK_HEX, stroke_w=1.8, wobble=0.2))
    parts.append(f'<circle cx="34.5" cy="{15.5 + sway * 0.4:.1f}" r="1.8" fill="{MAGENTA_HEX}" stroke="{INK_HEX}" stroke-width="0.9"/>')
    parts.append(sketch_line(40, 18 + sway * 0.4, 45, 20 + sway * 0.4, rng, stroke=MAGENTA_HEX, stroke_w=1.5, wobble=0.3))
    parts.append(sketch_line(38, 19 + sway * 0.4, 38, 23 + sway * 0.4, rng, stroke="#b8ff4f", stroke_w=1.7, wobble=0.1))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_saguaro_golem(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2008 + f)
    stomp = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 43, 15, 4.2, rng)]
    # Left & right saguaro arms
    l_arm = wobbly_poly_pts([(15, 26), (7, 26), (7, 13 + stomp), (12, 13 + stomp), (12, 21), (16, 21)], rng, 2, 0.5)
    r_arm = wobbly_poly_pts([(33, 24), (41, 24), (41, 12 - stomp), (36, 12 - stomp), (36, 19), (32, 19)], rng, 2, 0.5)
    parts.append(sketch_shape(l_arm, rng, fill="#4d9444", stroke=INK_HEX, stroke_w=2.1))
    parts.append(sketch_shape(r_arm, rng, fill="#4d9444", stroke=INK_HEX, stroke_w=2.1))
    # Bulky torso + legs
    leg_l = wobbly_rect_pts(16, 33, 6, 9 + stomp * 0.5, rng, 0.4)
    leg_r = wobbly_rect_pts(26, 33, 6, 9 - stomp * 0.5, rng, 0.4)
    parts.append(sketch_shape(leg_l, rng, fill="#3f7d38", stroke=INK_HEX, stroke_w=2.0, double_ink=False))
    parts.append(sketch_shape(leg_r, rng, fill="#3f7d38", stroke=INK_HEX, stroke_w=2.0, double_ink=False))
    trunk = wobbly_poly_pts([(15, 36), (33, 36), (32, 9), (24, 6), (16, 9)], rng, 3, 0.65)
    parts.append(sketch_shape(trunk, rng, fill="#58a84e", stroke=INK_HEX, stroke_w=2.3))
    # Cactus vertical ribs
    for rx in (20, 24, 28):
        parts.append(sketch_line(rx, 10, rx, 34, rng, stroke="#356e2f", stroke_w=1.3, wobble=0.35))
    # Marigold garland around chest & top blossom
    for mx, my in ((18, 25), (24, 27), (30, 25)):
        parts.append(sketch_marigold(mx, my, 3.8, rng, MARIGOLD_HEX))
    parts.append(sketch_marigold(24, 6.5, 4.0, rng, MAGENTA_HEX))
    # Glowing yellow eyes
    parts.append(f'<circle cx="20.5" cy="16" r="2.6" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="27.5" cy="16" r="2.6" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="20.5" cy="16" r="1.5" fill="{YELLOW_HEX}"/>')
    parts.append(f'<circle cx="27.5" cy="16" r="1.5" fill="{YELLOW_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_cactling(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2009 + f)
    hop = -1.2 if f else 0.5
    parts = [_ground_shadow(24, 40, 9, 3.2, rng)]
    # Little stub feet
    parts.append(sketch_line(20, 34 + hop, 18, 39, rng, stroke="#3d7835", stroke_w=2.6, wobble=0.25))
    parts.append(sketch_line(28, 34 + hop, 30, 39, rng, stroke="#3d7835", stroke_w=2.6, wobble=0.25))
    # Chubby cactus body
    body = wobbly_ellipse_pts(24, 26 + hop, 8.5, 9.5, rng, 14, 0.7)
    parts.append(sketch_shape(body, rng, fill="#68ba59", stroke=INK_HEX, stroke_w=2.0))
    # Spines
    for sx, sy, dx, dy in ((15, 22, -3, -1), (15, 29, -3, 1), (33, 22, 3, -1), (33, 29, 3, 1)):
        parts.append(sketch_line(sx, sy + hop, sx + dx, sy + dy + hop, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.4, wobble=0.1))
    # Flower tuft & grumpy eyes
    parts.append(sketch_marigold(24, 15.5 + hop, 3.6, rng, MARIGOLD_HEX))
    parts.append(sketch_eyes(24, 25 + hop, 5.8, 1.8, rng, angry=True, glow=YELLOW_HEX))
    parts.append(sketch_line(21, 30 + hop, 27, 29 + hop, rng, stroke=INK_HEX, stroke_w=1.6, wobble=0.2))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_dust_devil(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2010 + f)
    sw = 2.0 if f else -2.0
    parts = [_ground_shadow(24, 41, 12, 3.8, rng)]
    # Swirling tornado funnel tiers bottom-to-top
    tiers = [
        (24, 37, 5.5, 2.8, "#c79a5b"),
        (24 + sw * 0.4, 31, 8.5, 3.6, "#d9ad6c"),
        (24 - sw * 0.5, 24, 11.5, 4.4, "#e6be7e"),
        (24 + sw * 0.4, 16, 14.5, 5.2, "#f0cf95"),
        (24, 10, 11.5, 4.0, "#f5dcab"),
    ]
    for cx, cy, rx, ry, col in tiers:
        ring = wobbly_ellipse_pts(cx, cy, rx, ry, rng, 16, 0.9)
        parts.append(sketch_shape(ring, rng, fill=col, fill_opacity=0.88, stroke="#7a5832", stroke_w=1.7, double_ink=False))
    # Swirling debris specks & marigold petals caught in vortex
    for px, py, col in ((12, 20, MARIGOLD_HEX), (36, 18, "#8c6538"), (15, 29, MAGENTA_HEX), (33, 27, MARIGOLD_HEX)):
        parts.append(f'<circle cx="{px + sw * 0.5:.1f}" cy="{py:.1f}" r="1.8" fill="{col}" stroke="{INK_HEX}" stroke-width="0.8"/>')
    # Glowing eyes inside top cloud
    parts.append(sketch_eyes(24, 16, 7.5, 1.9, rng, angry=True, glow=MARIGOLD_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_vulture_matriarch(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2011 + f)
    flap = -5.5 if f else 4.5
    parts = [_ground_shadow(24, 42, 15, 4, rng)]
    # Large armored wings
    lw = wobbly_poly_pts([(20, 22), (4, 11 + flap), (6, 24 + flap * 0.4), (17, 29)], rng, 3, 0.7)
    rw = wobbly_poly_pts([(28, 22), (44, 11 + flap), (42, 24 + flap * 0.4), (31, 29)], rng, 3, 0.7)
    parts.append(sketch_shape(lw, rng, fill="#3b2b30", stroke=INK_HEX, stroke_w=2.2))
    parts.append(sketch_shape(rw, rng, fill="#3b2b30", stroke=INK_HEX, stroke_w=2.2))
    # Bone armor plates on wing shoulders
    parts.append(sketch_shape(wobbly_poly_pts([(12, 17 + flap * 0.5), (19, 19), (16, 24)], rng, 2, 0.3), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(wobbly_poly_pts([(36, 17 + flap * 0.5), (29, 19), (32, 24)], rng, 2, 0.3), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # Armored chest & magenta/gold ruff
    body = wobbly_ellipse_pts(24, 27, 8.5, 10, rng, 16, 0.6)
    parts.append(sketch_shape(body, rng, fill="#4f393e", stroke=INK_HEX, stroke_w=2.2))
    plate = wobbly_poly_pts([(18, 24), (30, 24), (27, 34), (21, 34)], rng, 2, 0.4)
    parts.append(sketch_shape(plate, rng, fill="#d9a441", stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    ruff = wobbly_ellipse_pts(24, 18, 8.5, 4.0, rng, 14, 0.65)
    parts.append(sketch_shape(ruff, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    # Bone-crowned skull head
    parts.append(sketch_calavera_skull(24, 12, 0.72, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    crown = wobbly_poly_pts([(18, 7), (21, 3), (24, 6), (27, 3), (30, 7)], rng, 1, 0.25)
    parts.append(sketch_shape(crown, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 48, 48)


# ===========================================================================
# BIOME 2 ENEMIES (Panteon Night Spirits — bright glowing outlines, 48x48)
# ===========================================================================

def svg_lantern_moth(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2101 + f)
    flap = 3.0 if f else -2.5
    parts = [_ground_shadow(24, 42, 10, 3, rng, "#2b1f38")]
    # Glowing cyan/gold wings with papel-picado diamond cutouts
    lw = wobbly_poly_pts([(22, 22), (6, 12 + flap), (7, 29 - flap * 0.4), (21, 29)], rng, 3, 0.65)
    rw = wobbly_poly_pts([(26, 22), (42, 12 + flap), (41, 29 - flap * 0.4), (27, 29)], rng, 3, 0.65)
    parts.append(_night_shape(lw, rng, fill="#245f75", contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=1.9))
    parts.append(_night_shape(rw, rng, fill="#245f75", contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=1.9))
    # Papel-picado bright wing spots
    for sx, sy, col in ((13, 19 + flap * 0.4, YELLOW_HEX), (13, 25, MAGENTA_HEX), (35, 19 + flap * 0.4, YELLOW_HEX), (35, 25, MAGENTA_HEX)):
        parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="2.6" fill="{col}" stroke="{SUGAR_WHITE_HEX}" stroke-width="0.9"/>')
    # Moth body & glowing lantern abdomen
    body = wobbly_ellipse_pts(24, 24, 4.2, 8.5, rng, 12, 0.45)
    parts.append(_night_shape(body, rng, fill="#3b264d", contour=SUGAR_WHITE_HEX, glow=YELLOW_HEX, stroke_w=1.7))
    lantern = wobbly_ellipse_pts(24, 30, 3.6, 4.2, rng, 10, 0.35)
    parts.append(sketch_shape(lantern, rng, fill=YELLOW_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.3, double_ink=False))
    # Feathered antennae & glowing eyes
    parts.append(sketch_line(22, 16, 17, 9, rng, stroke=TURQUOISE_HEX, stroke_w=1.6, wobble=0.3))
    parts.append(sketch_line(26, 16, 31, 9, rng, stroke=TURQUOISE_HEX, stroke_w=1.6, wobble=0.3))
    parts.append(f'<circle cx="22.5" cy="18" r="1.4" fill="{YELLOW_HEX}"/>')
    parts.append(f'<circle cx="25.5" cy="18" r="1.4" fill="{YELLOW_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_calaca_debtor(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2102 + f)
    bob = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 42, 12, 3.5, rng, "#2b1f38")]
    # Skeletal legs
    parts.append(sketch_line(20, 32, 19, 41 + bob * 0.4, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.4, wobble=0.3))
    parts.append(sketch_line(28, 32, 29, 41 - bob * 0.4, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.4, wobble=0.3))
    # Tattered purple poncho with bright pale outline
    poncho = wobbly_poly_pts([(12, 33 + bob), (17, 30 + bob), (21, 34 + bob), (27, 34 + bob), (31, 30 + bob), (36, 33 + bob), (31, 20 + bob), (17, 20 + bob)], rng, 2, 0.5)
    parts.append(_night_shape(poncho, rng, fill=PURPLE_HEX, contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=1.9))
    # Calaca skull head
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX, stroke=INK_HEX, glow_eyes=TURQUOISE_HEX))
    # Heavy cursed coin chains draped across poncho
    for cx, cy in ((16, 26 + bob), (21, 29 + bob), (27, 29 + bob), (32, 26 + bob)):
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.2" fill="{YELLOW_HEX}" stroke="{SUGAR_WHITE_HEX}" stroke-width="1.0"/>')
    parts.append(sketch_line(14, 24 + bob, 24, 30 + bob, rng, stroke="#c7d5e0", stroke_w=1.8, wobble=0.4))
    parts.append(sketch_line(24, 30 + bob, 34, 24 + bob, rng, stroke="#c7d5e0", stroke_w=1.8, wobble=0.4))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_nahual(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2103 + f)
    sway = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 42, 12, 3.8, rng, "#2b1f38")]
    # Cloaked mystic robe
    cloak = wobbly_poly_pts([(12, 40), (36, 40), (32, 18 + sway * 0.5), (24, 8 + sway * 0.5), (16, 18 + sway * 0.5)], rng, 3, 0.65)
    parts.append(_night_shape(cloak, rng, fill="#2e2140", contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=2.0))
    # Gold/magenta mystic trim
    trim = wobbly_poly_pts([(19, 39), (29, 39), (27, 22), (21, 22)], rng, 2, 0.35)
    parts.append(sketch_shape(trim, rng, fill=MAGENTA_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.2, double_ink=False))
    # Deep shadow hood interior + bright turquoise glowing eyes
    hood_in = wobbly_ellipse_pts(24, 17 + sway * 0.5, 5.8, 5.2, rng, 12, 0.35)
    parts.append(sketch_shape(hood_in, rng, fill="#191124", stroke=SUGAR_WHITE_HEX, stroke_w=1.3, double_ink=False))
    parts.append(f'<circle cx="21.5" cy="{17 + sway * 0.5:.1f}" r="2.2" fill="{TURQUOISE_HEX}"/>')
    parts.append(f'<circle cx="26.5" cy="{17 + sway * 0.5:.1f}" r="2.2" fill="{TURQUOISE_HEX}"/>')
    parts.append(f'<circle cx="21.5" cy="{17 + sway * 0.5:.1f}" r="1.0" fill="{SUGAR_WHITE_HEX}"/>')
    parts.append(f'<circle cx="26.5" cy="{17 + sway * 0.5:.1f}" r="1.0" fill="{SUGAR_WHITE_HEX}"/>')
    # Spirit beast amulet
    parts.append(sketch_marigold(24, 28, 3.6, rng, YELLOW_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_nahual_beast(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2104 + f)
    pounce = 2.0 if f else -1.5
    parts = [_ground_shadow(24, 41, 15, 4.2, rng, "#2b1f38")]
    # Jagged feral tail
    tail = wobbly_poly_pts([(12, 26), (4, 17 + pounce * 0.4), (9, 21), (6, 26), (13, 29)], rng, 2, 0.5)
    parts.append(_night_shape(tail, rng, fill="#381d4a", contour=MAGENTA_HEX, glow=TURQUOISE_HEX, stroke_w=1.8))
    # Clawed legs
    for lx, dx in ((14, -pounce), (20, pounce), (28, -pounce), (33, pounce)):
        parts.append(sketch_line(lx, 31, lx + dx, 40, rng, stroke=TURQUOISE_HEX, stroke_w=2.8, wobble=0.3))
        parts.append(sketch_line(lx, 31, lx + dx, 40, rng, stroke="#291638", stroke_w=1.5, wobble=0.3))
    # Muscular jagged dark-purple jaguar-wolf body
    body = wobbly_poly_pts([(12, 29), (14, 19), (24, 17), (33, 21), (32, 31), (18, 32)], rng, 3, 0.7)
    parts.append(_night_shape(body, rng, fill="#3b1e54", contour=MAGENTA_HEX, glow=TURQUOISE_HEX, stroke_w=2.1))
    # Jagged dorsal mane spikes
    spikes = wobbly_poly_pts([(16, 19), (19, 13), (22, 18), (25, 12), (28, 18)], rng, 1, 0.25)
    parts.append(sketch_shape(spikes, rng, fill=MAGENTA_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.2, closed=False, double_ink=False))
    # Snarling head & glowing crimson/cyan eyes + fangs
    head = wobbly_poly_pts([(28, 15), (34, 8), (37, 13), (44, 16), (42, 22), (32, 23)], rng, 2, 0.45)
    parts.append(_night_shape(head, rng, fill="#452263", contour=TURQUOISE_HEX, glow=MAGENTA_HEX, stroke_w=2.0))
    parts.append(f'<circle cx="36" cy="15.5" r="2.1" fill="{MAGENTA_HEX}"/>')
    parts.append(f'<circle cx="36" cy="15.5" r="0.9" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_line(39, 20, 40, 23, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.6, wobble=0.1))
    parts.append(sketch_line(42, 19, 42.5, 22, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.6, wobble=0.1))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_bat_brujo(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2105 + f)
    flap = -6.0 if f else 5.0
    parts = [_ground_shadow(24, 42, 11, 3, rng, "#2b1f38")]
    # Scalloped purple/magenta bat wings with pale contour
    lw = wobbly_poly_pts([(21, 22), (5, 12 + flap), (8, 25 + flap * 0.4), (13, 22 + flap * 0.2), (18, 28)], rng, 2, 0.55)
    rw = wobbly_poly_pts([(27, 22), (43, 12 + flap), (40, 25 + flap * 0.4), (35, 22 + flap * 0.2), (30, 28)], rng, 2, 0.55)
    parts.append(_night_shape(lw, rng, fill="#582775", contour=SUGAR_WHITE_HEX, glow=MAGENTA_HEX, stroke_w=1.8))
    parts.append(_night_shape(rw, rng, fill="#582775", contour=SUGAR_WHITE_HEX, glow=MAGENTA_HEX, stroke_w=1.8))
    # Bat brujo body & pointed witch hat
    body = wobbly_ellipse_pts(24, 24, 6.2, 8.2, rng, 14, 0.5)
    parts.append(_night_shape(body, rng, fill="#381d4f", contour=MAGENTA_HEX, glow=TURQUOISE_HEX, stroke_w=1.9))
    # Bat ears & witch hat
    hat_brim = wobbly_ellipse_pts(24, 15, 9, 2.5, rng, 12, 0.35)
    hat_cone = wobbly_poly_pts([(19, 15), (24, 5), (29, 15)], rng, 2, 0.4)
    parts.append(_night_shape(hat_cone, rng, fill="#2e1840", contour=YELLOW_HEX, glow=None, stroke_w=1.5))
    parts.append(_night_shape(hat_brim, rng, fill=MAGENTA_HEX, contour=SUGAR_WHITE_HEX, glow=None, stroke_w=1.4))
    # Glowing eyes & tiny fangs
    parts.append(f'<circle cx="21.5" cy="20" r="1.8" fill="{YELLOW_HEX}"/>')
    parts.append(f'<circle cx="26.5" cy="20" r="1.8" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_line(22, 23, 22.5, 26, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.3, wobble=0.1))
    parts.append(sketch_line(26, 23, 25.5, 26, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.3, wobble=0.1))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_chupacabra(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2106 + f)
    hop = -1.0 if f else 1.0
    parts = [_ground_shadow(24, 41, 14, 4, rng, "#2b1f38")]
    # Hunched hind legs
    parts.append(sketch_line(15, 31 + hop, 13, 40, rng, stroke=TURQUOISE_HEX, stroke_w=2.6, wobble=0.3))
    parts.append(sketch_line(30, 31 + hop, 33, 40, rng, stroke=TURQUOISE_HEX, stroke_w=2.6, wobble=0.3))
    # Spiny hunchbacked torso
    body = wobbly_poly_pts([(11, 31 + hop), (14, 18 + hop), (24, 15 + hop), (33, 22 + hop), (31, 33 + hop)], rng, 3, 0.65)
    parts.append(_night_shape(body, rng, fill="#2f2247", contour=SUGAR_WHITE_HEX, glow=MAGENTA_HEX, stroke_w=2.0))
    # Glowing magenta dorsal spines
    for sx, sy in ((13, 18), (18, 14), (24, 14), (29, 18)):
        sp = wobbly_poly_pts([(sx - 2, sy + 2 + hop), (sx, sy - 5 + hop), (sx + 2, sy + 2 + hop)], rng, 1, 0.2)
        parts.append(sketch_shape(sp, rng, fill=MAGENTA_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.2, double_ink=False))
    # Reptilian-canine head with glowing eyes & blood-magenta fangs
    head = wobbly_poly_pts([(28, 20 + hop), (38, 17 + hop), (43, 23 + hop), (33, 27 + hop)], rng, 2, 0.45)
    parts.append(_night_shape(head, rng, fill="#3c2a5c", contour=TURQUOISE_HEX, glow=MAGENTA_HEX, stroke_w=1.9))
    parts.append(f'<circle cx="35.5" cy="{20.5 + hop:.1f}" r="2.0" fill="{MAGENTA_HEX}"/>')
    parts.append(f'<circle cx="35.5" cy="{20.5 + hop:.1f}" r="0.9" fill="{YELLOW_HEX}"/>')
    parts.append(sketch_line(38, 24 + hop, 39, 28 + hop, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.6, wobble=0.1))
    parts.append(sketch_line(41, 23 + hop, 41.5, 27 + hop, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.6, wobble=0.1))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_llorona_wisp(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2107 + f)
    drift = -1.5 if f else 1.5
    parts = [_ground_shadow(24, 43, 10, 3, rng, "#2b1f38")]
    # Flowing ghostly turquoise bridal veil & tattered spectral gown
    gown = wobbly_poly_pts([(13, 39), (18, 35 + drift * 0.4), (24, 40), (30, 35 - drift * 0.4), (35, 39), (30, 17), (18, 17)], rng, 3, 0.85)
    parts.append(_night_shape(gown, rng, fill="#227b8c", contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=2.0, fill_opacity=0.86))
    # Veil draping from head
    veil = wobbly_poly_pts([(14, 24 + drift * 0.3), (17, 10), (24, 7), (31, 10), (34, 24 - drift * 0.3), (28, 19), (20, 19)], rng, 2, 0.5)
    parts.append(_night_shape(veil, rng, fill=TURQUOISE_HEX, contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=1.7, fill_opacity=0.72))
    # Weeping skull face with luminous tears
    face = wobbly_ellipse_pts(24, 15, 5.2, 5.6, rng, 12, 0.4)
    parts.append(sketch_shape(face, rng, fill=SUGAR_WHITE_HEX, stroke=TURQUOISE_HEX, stroke_w=1.6, double_ink=False))
    parts.append(f'<circle cx="21.8" cy="14.5" r="1.7" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="26.2" cy="14.5" r="1.7" fill="{INK_HEX}"/>')
    parts.append(sketch_line(21.8, 16.5, 21.3, 21, rng, stroke=TURQUOISE_HEX, stroke_w=1.6, wobble=0.2))
    parts.append(sketch_line(26.2, 16.5, 26.7, 21, rng, stroke=TURQUOISE_HEX, stroke_w=1.6, wobble=0.2))
    parts.append(sketch_marigold(24, 8, 3.2, rng, MAGENTA_HEX, stroke=SUGAR_WHITE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_jaguar_warrior(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2108 + f)
    bob = -0.7 if f else 0.7
    parts = [_ground_shadow(24, 42, 14, 4, rng, "#2b1f38")]
    # Armored greaves
    parts.append(sketch_shape(wobbly_rect_pts(17, 32, 5, 9 + bob * 0.4, rng, 0.35), rng, fill="#38294a", stroke=YELLOW_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(26, 32, 5, 9 - bob * 0.4, rng, 0.35), rng, fill="#38294a", stroke=YELLOW_HEX, stroke_w=1.6, double_ink=False))
    # Obsidian-gold breastplate & macuahuitl blade
    armor = wobbly_poly_pts([(14, 33 + bob), (34, 33 + bob), (36, 20 + bob), (12, 20 + bob)], rng, 3, 0.5)
    parts.append(_night_shape(armor, rng, fill="#3c2a4d", contour=YELLOW_HEX, glow=MARIGOLD_HEX, stroke_w=2.0))
    # Gold shield on left
    shield = wobbly_ellipse_pts(12, 27 + bob, 5.5, 6.5, rng, 12, 0.4)
    parts.append(_night_shape(shield, rng, fill=MARIGOLD_HEX, contour=SUGAR_WHITE_HEX, glow=None, stroke_w=1.6))
    parts.append(f'<circle cx="12" cy="{27 + bob:.1f}" r="2.2" fill="{TURQUOISE_HEX}"/>')
    # Macuahuitl obsidian club on right
    club = wobbly_poly_pts([(35, 29 + bob), (41, 13 + bob), (44, 15 + bob), (38, 30 + bob)], rng, 2, 0.3)
    parts.append(_night_shape(club, rng, fill="#22192e", contour=TURQUOISE_HEX, glow=None, stroke_w=1.5))
    # Jaguar helm with open jaws & bright gold trim
    helm = wobbly_poly_pts([(15, 20 + bob), (14, 9 + bob), (19, 6 + bob), (24, 9 + bob), (29, 6 + bob), (34, 9 + bob), (33, 20 + bob)], rng, 2, 0.45)
    parts.append(_night_shape(helm, rng, fill="#d99626", contour=SUGAR_WHITE_HEX, glow=YELLOW_HEX, stroke_w=1.9))
    # Jaguar spots & glowing eyes inside helm
    parts.append(f'<circle cx="19" cy="{11 + bob:.1f}" r="1.3" fill="{INK_HEX}"/>')
    parts.append(f'<circle cx="29" cy="{11 + bob:.1f}" r="1.3" fill="{INK_HEX}"/>')
    parts.append(sketch_eyes(24, 15 + bob, 5.2, 1.7, rng, angry=True, glow=TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_night_drummer(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2109 + f)
    beat = -2.0 if f else 1.8
    parts = [_ground_shadow(24, 42, 13, 3.8, rng, "#2b1f38")]
    # Skeleton torso & legs
    parts.append(sketch_line(19, 32, 18, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.4, wobble=0.3))
    parts.append(sketch_line(29, 32, 30, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.4, wobble=0.3))
    coat = wobbly_poly_pts([(15, 32), (33, 32), (31, 19), (17, 19)], rng, 2, 0.45)
    parts.append(_night_shape(coat, rng, fill="#35254a", contour=SUGAR_WHITE_HEX, glow=MARIGOLD_HEX, stroke_w=1.9))
    # Calavera head with bright feathered headband
    parts.append(sketch_calavera_skull(24, 13, 0.72, rng, SUGAR_WHITE_HEX, MAGENTA_HEX, stroke=INK_HEX, glow_eyes=YELLOW_HEX))
    parts.append(sketch_marigold(19, 7, 3.0, rng, MARIGOLD_HEX, stroke=SUGAR_WHITE_HEX))
    parts.append(sketch_marigold(29, 7, 3.0, rng, MAGENTA_HEX, stroke=SUGAR_WHITE_HEX))
    # Glowing marigold/magenta drum in front
    drum = wobbly_rect_pts(15, 24, 18, 11, rng, 0.45)
    parts.append(_night_shape(drum, rng, fill=MAGENTA_HEX, contour=YELLOW_HEX, glow=MARIGOLD_HEX, stroke_w=1.9))
    parts.append(sketch_line(16, 26, 24, 33, rng, stroke=YELLOW_HEX, stroke_w=1.6, wobble=0.2))
    parts.append(sketch_line(24, 33, 32, 26, rng, stroke=YELLOW_HEX, stroke_w=1.6, wobble=0.2))
    # Drumsticks beating rhythm + pulse rings
    parts.append(sketch_line(12, 20 + beat, 21, 25, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.8, wobble=0.2))
    parts.append(sketch_line(36, 20 - beat, 27, 25, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.8, wobble=0.2))
    if f == 1:
        parts.append(f'<circle cx="24" cy="28" r="14" fill="none" stroke="{MARIGOLD_HEX}" stroke-opacity="0.55" stroke-width="1.4"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_obsidian_golem(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2110 + f)
    stomp = -0.8 if f else 0.8
    parts = [_ground_shadow(24, 43, 17, 4.5, rng, "#261a33")]
    # Massive rocky fists & legs
    parts.append(_night_shape(wobbly_poly_pts([(6, 24 + stomp), (13, 21 + stomp), (13, 35 + stomp), (6, 33 + stomp)], rng, 2, 0.5), rng, fill="#221b2e", contour=TURQUOISE_HEX, glow=PURPLE_HEX, stroke_w=1.9))
    parts.append(_night_shape(wobbly_poly_pts([(35, 21 - stomp), (42, 24 - stomp), (42, 33 - stomp), (35, 35 - stomp)], rng, 2, 0.5), rng, fill="#221b2e", contour=TURQUOISE_HEX, glow=PURPLE_HEX, stroke_w=1.9))
    # Hulking obsidian monolith torso
    body = wobbly_poly_pts([(14, 40), (34, 40), (37, 16), (29, 7), (19, 7), (11, 16)], rng, 3, 0.7)
    parts.append(_night_shape(body, rng, fill="#1f172b", contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=2.2))
    # Glowing purple/cyan magma cracks
    parts.append(sketch_line(24, 8, 21, 19, rng, stroke=TURQUOISE_HEX, stroke_w=2.1, wobble=0.8))
    parts.append(sketch_line(21, 19, 27, 29, rng, stroke=MAGENTA_HEX, stroke_w=2.2, wobble=0.8))
    parts.append(sketch_line(27, 29, 22, 38, rng, stroke=TURQUOISE_HEX, stroke_w=1.9, wobble=0.7))
    parts.append(sketch_line(14, 24, 22, 26, rng, stroke=MAGENTA_HEX, stroke_w=1.7, wobble=0.5))
    parts.append(sketch_line(34, 22, 25, 24, rng, stroke=TURQUOISE_HEX, stroke_w=1.7, wobble=0.5))
    # Glowing core & monolith eyes
    parts.append(f'<circle cx="24" cy="24" r="3.2" fill="{TURQUOISE_HEX}" stroke="{SUGAR_WHITE_HEX}" stroke-width="1.0"/>')
    parts.append(f'<circle cx="20" cy="14" r="2.0" fill="{MAGENTA_HEX}"/>')
    parts.append(f'<circle cx="28" cy="14" r="2.0" fill="{MAGENTA_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


def svg_caballo(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2111 + f)
    gallop = 2.5 if f else -2.5
    parts = [_ground_shadow(24, 42, 16, 4, rng, "#261a33")]
    # Spectral wings & fiery violet-blue mane
    wing = wobbly_poly_pts([(22, 21), (8, 8 + gallop * 0.6), (16, 16), (12, 24), (24, 25)], rng, 2, 0.55)
    parts.append(_night_shape(wing, rng, fill="#4e2e85", contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=1.8, fill_opacity=0.85))
    # Rearing legs
    parts.append(sketch_line(15, 31, 10 - gallop * 0.5, 40, rng, stroke=TURQUOISE_HEX, stroke_w=2.4, wobble=0.3))
    parts.append(sketch_line(20, 31, 18 + gallop * 0.5, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.2, wobble=0.3))
    parts.append(sketch_line(30, 29, 36 + gallop * 0.6, 35, rng, stroke=TURQUOISE_HEX, stroke_w=2.4, wobble=0.3))
    parts.append(sketch_line(32, 27, 39, 30 - gallop * 0.5, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.2, wobble=0.3))
    # Phantom black steed body + neck + equine skull head
    body = wobbly_ellipse_pts(22, 27, 11.5, 6.2, rng, 16, 0.6)
    parts.append(_night_shape(body, rng, fill="#1b1526", contour=SUGAR_WHITE_HEX, glow=PURPLE_HEX, stroke_w=2.0))
    neck = wobbly_poly_pts([(26, 25), (32, 12), (38, 13), (33, 27)], rng, 2, 0.45)
    parts.append(_night_shape(neck, rng, fill="#1b1526", contour=TURQUOISE_HEX, glow=None, stroke_w=1.8))
    head = wobbly_poly_pts([(31, 11), (42, 13), (44, 18), (35, 19), (30, 15)], rng, 2, 0.4)
    parts.append(_night_shape(head, rng, fill=SUGAR_WHITE_HEX, contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=1.7))
    # Fiery mane & tail
    mane = wobbly_poly_pts([(29, 11), (24, 15), (27, 19), (23, 23)], rng, 2, 0.5)
    parts.append(sketch_shape(mane, rng, fill=MAGENTA_HEX, stroke=TURQUOISE_HEX, stroke_w=1.4, closed=False, double_ink=False))
    tail = wobbly_poly_pts([(11, 26), (4, 21 + gallop * 0.4), (6, 29), (12, 30)], rng, 2, 0.5)
    parts.append(sketch_shape(tail, rng, fill="#6f36b8", stroke=TURQUOISE_HEX, stroke_w=1.5, double_ink=False))
    parts.append(f'<circle cx="36.5" cy="14" r="1.8" fill="{TURQUOISE_HEX}"/>')
    return wrap_svg("\n".join(parts), 48, 48)


# ===========================================================================
# BOSS VARIANTS (128x128)
# ===========================================================================

def svg_boss_xolo_gusano_buried(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2501 + f)
    tremor = 2.0 if f else -2.0
    parts = []
    # Churning sand shock rings
    outer = wobbly_ellipse_pts(64, 78, 52, 22, rng, 26, 2.2)
    parts.append(sketch_shape(outer, rng, fill="#c99c5d", fill_opacity=0.55, stroke="#8a5f32", stroke_w=2.2, double_ink=False))
    mound = wobbly_poly_pts([(14, 84), (28, 62), (48, 52 + tremor * 0.4), (64, 46 + tremor * 0.6), (82, 54 - tremor * 0.4), (102, 66), (114, 84), (92, 96), (36, 96)], rng, 4, 1.8)
    parts.append(sketch_shape(mound, rng, fill="#ddb376", stroke=INK_HEX, stroke_w=2.8))
    # Swirling cracks & dorsal bone spines peeking out
    for cx, cy, h in ((42, 56, 16), (64, 46, 22), (86, 58, 15)):
        spine = wobbly_poly_pts([(cx - 7, cy + 4), (cx + tremor * 0.5, cy - h), (cx + 7, cy + 4)], rng, 2, 0.7)
        parts.append(sketch_shape(spine, rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=2.3))
        parts.append(sketch_marigold(cx, cy + 2, 5.2, rng, MARIGOLD_HEX))
    # Sand fissures & pebbles flying
    parts.append(sketch_line(28, 78, 52, 72 + tremor, rng, stroke="#5e3d1e", stroke_w=2.5, wobble=1.5))
    parts.append(sketch_line(60, 74, 96, 80 - tremor, rng, stroke="#5e3d1e", stroke_w=2.5, wobble=1.5))
    for px, py in ((26, 46), (48, 32), (82, 34), (102, 48)):
        peb = wobbly_ellipse_pts(px, py + tremor, 3.5, 2.5, rng, 8, 0.4)
        parts.append(sketch_shape(peb, rng, fill="#b88446", stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 128, 128)


def _draw_xolo_gusano(enraged: bool, seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random((2503 if enraged else 2502) + f)
    coil = 2.5 if f else -2.5
    parts = [_ground_shadow(64, 108, 48, 13, rng)]
    body_col = "#4a243b" if enraged else "#734d39"
    plate_col = "#b82d57" if enraged else "#c97834"
    trim_col = MAGENTA_HEX if enraged else TURQUOISE_HEX
    eye_col = "#ff3b5c" if enraged else YELLOW_HEX

    # Trailing segmented worm coils (back to front)
    segs = [
        (24, 86, 17, 15, "#5c3b2c" if not enraged else "#3a1b2e"),
        (38, 72 + coil * 0.4, 21, 18, body_col),
        (54, 62 - coil * 0.4, 24, 21, plate_col),
        (72, 66 + coil * 0.3, 26, 23, body_col),
    ]
    for cx, cy, rx, ry, col in segs:
        seg = wobbly_ellipse_pts(cx, cy, rx, ry, rng, 20, 1.3)
        parts.append(sketch_shape(seg, rng, fill=col, stroke=INK_HEX, stroke_w=2.7))
        parts.append(sketch_marigold(cx, cy - ry * 0.35, 6.2, rng, MARIGOLD_HEX))
        # Dorsal spines
        sp = wobbly_poly_pts([(cx - 5, cy - ry), (cx, cy - ry - 11), (cx + 5, cy - ry)], rng, 2, 0.5)
        parts.append(sketch_shape(sp, rng, fill=SUGAR_WHITE_HEX if not enraged else MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.0, double_ink=False))

    # Colossal armored head + folk-art painted carapace crest
    head = wobbly_ellipse_pts(90, 62, 26, 27, rng, 24, 1.4)
    parts.append(sketch_shape(head, rng, fill=plate_col, stroke=INK_HEX, stroke_w=3.0))
    if enraged:
        # Glowing crimson/magenta fissures across carapace
        parts.append(sketch_line(72, 48, 86, 62, rng, stroke=MAGENTA_HEX, stroke_w=3.2, wobble=1.2))
        parts.append(sketch_line(86, 62, 74, 78, rng, stroke="#ff4f6e", stroke_w=3.0, wobble=1.2))
        parts.append(sketch_line(46, 52, 60, 68, rng, stroke="#ff4f6e", stroke_w=2.8, wobble=1.1))
    else:
        parts.append(sketch_line(72, 52, 82, 62, rng, stroke=trim_col, stroke_w=2.6, wobble=0.7))
        parts.append(sketch_line(72, 72, 82, 62, rng, stroke=trim_col, stroke_w=2.6, wobble=0.7))

    # Ringed gaping devourer maw
    maw = wobbly_ellipse_pts(98, 64, 17, 21, rng, 22, 1.1)
    parts.append(sketch_shape(maw, rng, fill="#2e1219", stroke=INK_HEX, stroke_w=2.8))
    fang_len = 11.0 if enraged else 7.5
    for ang in range(0, 360, 36):
        rad = math.radians(ang)
        x1 = 98 + 16 * math.cos(rad)
        y1 = 64 + 19.5 * math.sin(rad)
        x2 = 98 + (16 - fang_len) * math.cos(rad)
        y2 = 64 + (19.5 - fang_len) * math.sin(rad)
        parts.append(sketch_line(x1, y1, x2, y2, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.8, wobble=0.3))
        if enraged:
            parts.append(sketch_line(x1, y1, x2, y2, rng, stroke=MAGENTA_HEX, stroke_w=1.1, wobble=0.2))

    # Glowing eyes above jaw
    for ey in (44, 82):
        parts.append(f'<circle cx="84" cy="{ey}" r="4.5" fill="{INK_HEX}"/>')
        parts.append(f'<circle cx="84" cy="{ey}" r="2.7" fill="{eye_col}"/>')
    return wrap_svg("\n".join(parts), 128, 128)


def svg_boss_xolo_gusano(seed: int = 0) -> str:
    return _draw_xolo_gusano(enraged=False, seed=seed)


def svg_boss_xolo_gusano_p2(seed: int = 0) -> str:
    return _draw_xolo_gusano(enraged=True, seed=seed)


def svg_boss_charro_negro(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2504 + f)
    rear = 3.0 if f else -2.5
    parts = [_ground_shadow(64, 114, 42, 11, rng, "#261a33")]

    # --- Black Skeletal Phantom Steed ---
    # Spectral tail
    tail = wobbly_poly_pts([(32, 78), (12, 66 + rear), (18, 84), (34, 86)], rng, 3, 1.2)
    parts.append(_night_shape(tail, rng, fill="#4e2978", contour=TURQUOISE_HEX, glow=PURPLE_HEX, stroke_w=2.3))
    # Steed hooves/legs
    for lx, dx, ly_off in ((40, -rear, 0), (50, rear, -2), (76, -rear, -4), (86, rear * 1.3, -10)):
        parts.append(sketch_line(lx, 88, lx + dx, 112 + ly_off, rng, stroke=SUGAR_WHITE_HEX, stroke_w=5.0, wobble=0.5))
        parts.append(sketch_line(lx, 88, lx + dx, 112 + ly_off, rng, stroke="#1d1626", stroke_w=2.5, wobble=0.4))
    # Steed torso
    steed_body = wobbly_ellipse_pts(60, 80, 28, 14, rng, 22, 1.1)
    parts.append(_night_shape(steed_body, rng, fill="#191321", contour=SUGAR_WHITE_HEX, glow=TURQUOISE_HEX, stroke_w=2.5))
    # Painted rib lines on steed
    for rx in (46, 54, 62, 70):
        parts.append(sketch_line(rx, 72, rx - 2, 88, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.2, wobble=0.35))
    # Steed neck & horse skull head
    neck = wobbly_poly_pts([(74, 78), (86, 48), (98, 52), (86, 82)], rng, 3, 0.9)
    parts.append(_night_shape(neck, rng, fill="#191321", contour=TURQUOISE_HEX, glow=None, stroke_w=2.3))
    horse_head = wobbly_poly_pts([(85, 46), (112, 51), (114, 62), (92, 64), (83, 55)], rng, 2, 0.7)
    parts.append(_night_shape(horse_head, rng, fill=SUGAR_WHITE_HEX, contour=TURQUOISE_HEX, glow=TURQUOISE_HEX, stroke_w=2.2))
    parts.append(f'<circle cx="96" cy="53" r="3.2" fill="{MAGENTA_HEX}"/>')
    parts.append(f'<circle cx="96" cy="53" r="1.4" fill="{YELLOW_HEX}"/>')

    # --- El Charro Negro Rider ---
    # Flowing purple/black charro cape
    cape = wobbly_poly_pts([(50, 48), (24, 78 + rear * 0.5), (44, 86), (62, 66)], rng, 3, 1.1)
    parts.append(_night_shape(cape, rng, fill=PURPLE_HEX, contour=YELLOW_HEX, glow=MAGENTA_HEX, stroke_w=2.2))
    # Gold/purple charro jacket
    jacket = wobbly_poly_pts([(48, 66), (72, 66), (70, 42), (50, 42)], rng, 3, 0.8)
    parts.append(_night_shape(jacket, rng, fill="#1c1626", contour=YELLOW_HEX, glow=None, stroke_w=2.3))
    for cy in (48, 54, 60):
        parts.append(f'<circle cx="60" cy="{cy}" r="2.2" fill="{YELLOW_HEX}"/>')
    # Skull face with glowing eyes
    parts.append(sketch_calavera_skull(60, 32, 1.45, rng, SUGAR_WHITE_HEX, YELLOW_HEX, stroke=INK_HEX, glow_eyes=MAGENTA_HEX))
    # Huge silver-trimmed black charro sombrero
    brim = wobbly_ellipse_pts(60, 22, 27, 6.5, rng, 20, 0.8)
    crown = wobbly_poly_pts([(48, 21), (72, 21), (68, 7), (52, 7)], rng, 2, 0.5)
    parts.append(_night_shape(brim, rng, fill="#17121f", contour="#e6edf5", glow=TURQUOISE_HEX, stroke_w=2.4))
    parts.append(_night_shape(crown, rng, fill="#17121f", contour=YELLOW_HEX, glow=None, stroke_w=2.2))
    parts.append(sketch_line(49, 17, 71, 17, rng, stroke=YELLOW_HEX, stroke_w=2.6, wobble=0.3))
    return wrap_svg("\n".join(parts), 128, 128)


def svg_boss_charro_negro_foot(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2505 + f)
    swirl = 3.0 if f else -3.0
    parts = [_ground_shadow(64, 114, 38, 10, rng, "#261a33")]
    # Spectral cursed guitar / aura ring behind him
    aura = wobbly_ellipse_pts(64, 68, 46, 42, rng, 24, 2.2)
    parts.append(_glow_halo(aura, rng, glow_col=MAGENTA_HEX, stroke_w=4.5, opacity=0.45))
    parts.append(sketch_shape(aura, rng, fill=None, stroke=TURQUOISE_HEX, stroke_w=2.0, double_ink=False))
    # Swirling purple spectral cape
    cape = wobbly_poly_pts([(20, 104 + swirl * 0.4), (36, 46), (92, 46), (108, 104 - swirl * 0.4), (64, 96)], rng, 4, 1.5)
    parts.append(_night_shape(cape, rng, fill=PURPLE_HEX, contour=TURQUOISE_HEX, glow=MAGENTA_HEX, stroke_w=2.5))
    # Boots & charro trousers
    parts.append(_night_shape(wobbly_rect_pts(48, 82, 12, 28, rng, 0.5), rng, fill="#1a1424", contour="#e6edf5", glow=None, stroke_w=2.0))
    parts.append(_night_shape(wobbly_rect_pts(68, 82, 12, 28, rng, 0.5), rng, fill="#1a1424", contour="#e6edf5", glow=None, stroke_w=2.0))
    # Charro jacket
    jacket = wobbly_poly_pts([(44, 84), (84, 84), (80, 44), (48, 44)], rng, 3, 0.8)
    parts.append(_night_shape(jacket, rng, fill="#17121f", contour=YELLOW_HEX, glow=None, stroke_w=2.5))
    for cy in (52, 60, 68, 76):
        parts.append(f'<circle cx="64" cy="{cy}" r="2.6" fill="{YELLOW_HEX}"/>')
    # Dual cursed pistols raised left & right
    for sx, dir_x in ((38, -1), (90, 1)):
        gun = wobbly_poly_pts([(sx, 60), (sx + dir_x * 20, 54), (sx + dir_x * 20, 60), (sx + dir_x * 5, 65), (sx + dir_x * 3, 72), (sx - dir_x * 2, 70)], rng, 2, 0.4)
        parts.append(_night_shape(gun, rng, fill="#d9e4f0", contour=MAGENTA_HEX, glow=TURQUOISE_HEX, stroke_w=1.8))
        muzzle = wobbly_ellipse_pts(sx + dir_x * 23, 56, 4.5, 4.5, rng, 10, 0.8)
        parts.append(sketch_shape(muzzle, rng, fill=TURQUOISE_HEX, stroke=SUGAR_WHITE_HEX, stroke_w=1.2, double_ink=False))
    # Skull head & giant silver-trimmed sombrero
    parts.append(sketch_calavera_skull(64, 33, 1.65, rng, SUGAR_WHITE_HEX, MAGENTA_HEX, stroke=INK_HEX, glow_eyes=TURQUOISE_HEX))
    brim = wobbly_ellipse_pts(64, 21, 31, 7.5, rng, 22, 0.9)
    crown = wobbly_poly_pts([(50, 20), (78, 20), (73, 6), (55, 6)], rng, 2, 0.5)
    parts.append(_night_shape(brim, rng, fill="#17121f", contour="#e6edf5", glow=TURQUOISE_HEX, stroke_w=2.5))
    parts.append(_night_shape(crown, rng, fill="#17121f", contour=YELLOW_HEX, glow=None, stroke_w=2.3))
    parts.append(sketch_line(51, 16, 77, 16, rng, stroke=YELLOW_HEX, stroke_w=2.8, wobble=0.3))
    return wrap_svg("\n".join(parts), 128, 128)


# ===========================================================================
# SOLDIERS & SUMMONS (48x48)
# ===========================================================================

def svg_soldier_cantina_1(seed: int = 0) -> str:
    """Guard T1: Campesino — Mexican peasant rebel in white manta clothes, red kerchief & wooden club."""
    f = seed % 2
    rng = random.Random(2801 + f)
    bob = -0.7 if f else 0.7
    parts = [_ground_shadow(24, 42, 10, 3.3, rng)]
    # White cotton peasant trousers (manta) with crisp ink outline & sandals
    parts.append(sketch_shape(wobbly_rect_pts(18, 31, 4.8, 9.5, rng, 0.25), rng, fill="#EDE4D1", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(25.2, 31, 4.8, 9.5, rng, 0.25), rng, fill="#EDE4D1", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    # Peasant shirt + crimson sash & revolutionary neckerchief (panuelo)
    shirt = wobbly_poly_pts([(16, 32 + bob), (32, 32 + bob), (30, 20 + bob), (18, 20 + bob)], rng, 2, 0.35)
    parts.append(sketch_shape(shirt, rng, fill="#F5EFE2", stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_line(17, 30.5 + bob, 31, 30.5 + bob, rng, stroke="#C93B2B", stroke_w=2.6, wobble=0.2))
    # Red kerchief knotted around neck with trailing tail
    scarf = wobbly_poly_pts([(18, 20 + bob), (30, 20 + bob), (24, 26 + bob)], rng, 1, 0.22)
    parts.append(sketch_shape(scarf, rng, fill="#C93B2B", stroke=INK_HEX, stroke_w=1.3, double_ink=False))
    parts.append(sketch_line(19, 21 + bob, 14, 26 + bob, rng, stroke="#C93B2B", stroke_w=2.3, wobble=0.2))
    # Wooden rebel club with red grip wrap (right hand, no spear)
    club = wobbly_poly_pts([(32, 28 + bob), (39.5, 14 + bob), (43.5, 17 + bob), (34.5, 30.5 + bob)], rng, 2, 0.35)
    parts.append(sketch_shape(club, rng, fill="#8C5832", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    parts.append(sketch_line(33, 27 + bob, 35.5, 29 + bob, rng, stroke="#C93B2B", stroke_w=2.2, wobble=0.12))
    # Clean calaca skull
    parts.append(sketch_calavera_skull(24, 14 + bob, 0.78, rng, SUGAR_WHITE_HEX, "#C93B2B"))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_cantina_2(seed: int = 0) -> str:
    """Guard T2: Zapatista — wide sombrero, striped serape poncho, diagonal bandolier & curved steel machete."""
    f = seed % 2
    rng = random.Random(2812 + f)
    bob = -0.7 if f else 0.7
    parts = [_ground_shadow(24, 42, 11, 3.5, rng)]
    # Brown rebel trousers & boots
    parts.append(sketch_shape(wobbly_rect_pts(18, 32, 4.8, 9, rng, 0.25), rng, fill="#6B442B", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(25.2, 32, 4.8, 9, rng, 0.25), rng, fill="#6B442B", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    # Striped Mexican serape poncho (terracotta, green, gold, crimson bands)
    poncho = wobbly_poly_pts([(15, 33 + bob), (24, 36 + bob), (33, 33 + bob), (30, 20.5 + bob), (18, 20.5 + bob)], rng, 2, 0.38)
    parts.append(sketch_shape(poncho, rng, fill="#B55B34", stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_line(17, 25 + bob, 31, 25 + bob, rng, stroke="#1E8449", stroke_w=2.2, wobble=0.18))
    parts.append(sketch_line(16.5, 28.5 + bob, 31.5, 28.5 + bob, rng, stroke="#F2C14E", stroke_w=2.1, wobble=0.18))
    parts.append(sketch_line(16.5, 31.8 + bob, 31.5, 31.8 + bob, rng, stroke="#C93B2B", stroke_w=2.0, wobble=0.18))
    # Single diagonal leather bandolier studded with golden brass cartridges
    parts.append(sketch_line(18.5, 21 + bob, 30.5, 32.5 + bob, rng, stroke="#4A2E1B", stroke_w=3.2, wobble=0.15))
    for t in (0.18, 0.42, 0.66, 0.88):
        bx = 18.5 + 12.0 * t
        by = 21 + 11.5 * t + bob
        parts.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="1.15" fill="{YELLOW_HEX}"/>')
    # Long gleaming curved steel machete (no spear!)
    blade = wobbly_poly_pts([(32.5, 25.5 + bob), (41.5, 11.5 + bob), (44.5, 14 + bob), (41.5, 19.5 + bob), (35, 27 + bob)], rng, 2, 0.22)
    parts.append(sketch_shape(blade, rng, fill="#D4DDE4", stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    parts.append(sketch_line(34.5, 24.5 + bob, 41.5, 14 + bob, rng, stroke="#FFFFFF", stroke_w=1.0, wobble=0.1))
    hilt = wobbly_poly_pts([(31, 28 + bob), (33.5, 25 + bob), (35.5, 26.5 + bob), (33, 29.8 + bob)], rng, 1, 0.14)
    parts.append(sketch_shape(hilt, rng, fill="#6B3E22", stroke=INK_HEX, stroke_w=1.3, double_ink=False))
    # Skull + iconic wide straw sombrero with crimson hatband
    parts.append(sketch_calavera_skull(24, 15 + bob, 0.72, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    brim = wobbly_ellipse_pts(24, 10 + bob, 12.5, 3.2, rng, 14, 0.35)
    crown = wobbly_poly_pts([(18.5, 10 + bob), (29.5, 10 + bob), (27.5, 4 + bob), (20.5, 4 + bob)], rng, 2, 0.25)
    parts.append(sketch_shape(brim, rng, fill="#E3BC60", stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    parts.append(sketch_shape(crown, rng, fill="#CCA245", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_line(19, 9.2 + bob, 29, 9.2 + bob, rng, stroke="#C93B2B", stroke_w=1.8, wobble=0.14))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_cantina_3(seed: int = 0) -> str:
    """Guard T3: Comandante / Dorado — dark officer coat, crossed X bandoliers, charro sombrero, steel skull shield & cavalry saber."""
    f = seed % 2
    rng = random.Random(2813 + f)
    bob = -0.6 if f else 0.6
    parts = [_ground_shadow(24, 42, 12, 3.6, rng)]
    # Dark officer boots & trousers
    parts.append(sketch_shape(wobbly_rect_pts(18, 31, 4.8, 10, rng, 0.25), rng, fill="#353D47", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(25.2, 31, 4.8, 10, rng, 0.25), rng, fill="#353D47", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    # Dark revolutionary officer jacket with gold trim & waist belt
    coat = wobbly_poly_pts([(16.5, 32.5 + bob), (31.5, 32.5 + bob), (30.5, 20 + bob), (17.5, 20 + bob)], rng, 2, 0.35)
    parts.append(sketch_shape(coat, rng, fill="#454E5A", stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_line(17, 30.5 + bob, 31, 30.5 + bob, rng, stroke="#5C3A22", stroke_w=2.4, wobble=0.15))
    parts.append(sketch_shape(wobbly_rect_pts(22.2, 29.3 + bob, 3.6, 2.4, rng, 0.1), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=0.9, double_ink=False))
    # Crossed X bandoliers loaded with brass cartridges
    parts.append(sketch_line(18.5, 20.5 + bob, 29.5, 30 + bob, rng, stroke="#4A2E1B", stroke_w=2.8, wobble=0.14))
    parts.append(sketch_line(29.5, 20.5 + bob, 18.5, 30 + bob, rng, stroke="#4A2E1B", stroke_w=2.8, wobble=0.14))
    for bx, by in ((20.5, 22.3), (24, 25.2), (27.5, 28.2), (27.5, 22.3), (20.5, 28.2)):
        parts.append(f'<circle cx="{bx}" cy="{by + bob:.1f}" r="1.05" fill="{YELLOW_HEX}"/>')
    # Round steel shield on left with gold rim & painted calavera emblem
    sh = wobbly_ellipse_pts(12, 27 + bob, 7.2, 7.8, rng, 14, 0.32)
    parts.append(sketch_shape(sh, rng, fill="#5D6874", stroke=YELLOW_HEX, stroke_w=2.1, double_ink=False))
    parts.append(sketch_shape(sh, rng, fill=None, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    parts.append(sketch_calavera_skull(12, 27 + bob, 0.42, rng, SUGAR_WHITE_HEX, "#C93B2B"))
    # Curved Mexican cavalry saber (sable revolucionario) on right — ZERO spear!
    saber = wobbly_poly_pts([(32.5, 26 + bob), (37, 17 + bob), (43.5, 9 + bob), (44.8, 11.5 + bob), (39.5, 19.5 + bob), (34.8, 27.5 + bob)], rng, 2, 0.2)
    parts.append(sketch_shape(saber, rng, fill="#DCE5EC", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_line(35, 24 + bob, 42.5, 11.5 + bob, rng, stroke="#FFFFFF", stroke_w=1.0, wobble=0.1))
    # Golden knuckle-guard basket hilt
    parts.append(sketch_shape(wobbly_ellipse_pts(33.2, 27.8 + bob, 2.8, 2.2, rng, 8, 0.16), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    parts.append(sketch_line(31.2, 29.5 + bob, 33.5, 27.2 + bob, rng, stroke="#4A2E1B", stroke_w=2.2, wobble=0.1))
    # Skull + ornate dark charro sombrero with golden trim
    parts.append(sketch_calavera_skull(24, 15 + bob, 0.72, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    brim = wobbly_ellipse_pts(24, 10 + bob, 12.6, 3.2, rng, 14, 0.32)
    crown = wobbly_poly_pts([(18.5, 10 + bob), (29.5, 10 + bob), (27.5, 4 + bob), (20.5, 4 + bob)], rng, 2, 0.22)
    parts.append(sketch_shape(brim, rng, fill="#2F343D", stroke=YELLOW_HEX, stroke_w=1.4, double_ink=False))
    parts.append(sketch_shape(brim, rng, fill=None, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    parts.append(sketch_shape(crown, rng, fill="#3D4450", stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_line(19, 9.2 + bob, 29, 9.2 + bob, rng, stroke=YELLOW_HEX, stroke_w=1.9, wobble=0.14))
    return wrap_svg("\n".join(parts), 48, 48)


svg_soldier_cantina = svg_soldier_cantina_1


def svg_soldier_luchador(seed: int = 0) -> str:
    """R3C6: Jaguar Lodge — Aztec feathered jaguar skeleton warrior with cape, outlined legs & spear."""
    f = seed % 2
    rng = random.Random(2802 + f)
    bob = -0.8 if f else 0.7
    parts = [_ground_shadow(24, 42, 12, 3.8, rng)]
    # Flowing golden-ochre warrior cape cleanly tucked behind shoulders
    cape = wobbly_poly_pts([(17, 21 + bob), (32, 21 + bob), (39, 38 + bob), (27, 36 + bob)], rng, 2, 0.35)
    parts.append(sketch_shape(cape, rng, fill="#D9A84E", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    # Crisp outlined skeletal legs & sandals (readable on light & dark terrain!)
    parts.append(sketch_line(20.5, 32, 19.5, 41, rng, stroke=INK_HEX, stroke_w=4.4, wobble=0.18))
    parts.append(sketch_line(27.5, 32, 28.5, 41, rng, stroke=INK_HEX, stroke_w=4.4, wobble=0.18))
    parts.append(sketch_line(20.5, 32, 19.5, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.0, wobble=0.18))
    parts.append(sketch_line(27.5, 32, 28.5, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=2.0, wobble=0.18))
    kilt = wobbly_poly_pts([(17, 34 + bob), (31, 34 + bob), (30, 21 + bob), (18, 21 + bob)], rng, 2, 0.3)
    parts.append(sketch_shape(kilt, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_rect_pts(18, 25 + bob, 12, 3.5, rng, 0.18), rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.2, double_ink=False))
    # Tall Aztec ceremonial spear held cleanly by left arm
    parts.append(sketch_line(18, 25 + bob, 12, 26 + bob, rng, stroke=INK_HEX, stroke_w=3.2, wobble=0.12))
    parts.append(sketch_line(18, 25 + bob, 12, 26 + bob, rng, stroke=SUGAR_WHITE_HEX, stroke_w=1.4, wobble=0.12))
    parts.append(sketch_line(11.5, 41, 10.5, 12 + bob, rng, stroke="#7A4C2A", stroke_w=2.4, wobble=0.2))
    tip = wobbly_poly_pts([(8, 13 + bob), (10.5, 4 + bob), (13, 13 + bob)], rng, 1, 0.18)
    parts.append(sketch_shape(tip, rng, fill="#8BA4AD", stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    # Turquoise feather headdress + golden jaguar helm framing skull
    for ang, col in ((-0.55, TEAL_HEX), (-0.2, TURQUOISE_HEX), (0.2, TURQUOISE_HEX), (0.55, TEAL_HEX)):
        parts.append(sketch_line(24, 12 + bob, 24 + math.sin(ang) * 13, 12 + bob - math.cos(ang) * 11, rng, stroke=col, stroke_w=3.4, wobble=0.2))
    helm = wobbly_ellipse_pts(24, 15 + bob, 7.6, 6.4, rng, 12, 0.3)
    parts.append(sketch_shape(helm, rng, fill="#DFAD42", stroke=INK_HEX, stroke_w=1.8, double_ink=False))
    parts.append(sketch_calavera_skull(24, 16 + bob, 0.62, rng, SUGAR_WHITE_HEX, TEAL_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_charro(seed: int = 0) -> str:
    """R3C2: Lasso Corral — skeleton vaquero in ochre bandana & vest spinning golden lasso."""
    f = seed % 2
    rng = random.Random(2803 + f)
    spin = 1.6 if f else -1.6
    parts = [_ground_shadow(24, 42, 11, 3.5, rng)]
    parts.append(sketch_shape(wobbly_rect_pts(17.5, 30, 5, 11, rng, 0.3), rng, fill="#6B442A", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(wobbly_rect_pts(25.5, 30, 5, 11, rng, 0.3), rng, fill="#6B442A", stroke=INK_HEX, stroke_w=1.6, double_ink=False))
    vest = wobbly_poly_pts([(16, 30), (32, 30), (30, 20), (18, 20)], rng, 2, 0.4)
    parts.append(sketch_shape(vest, rng, fill="#8F5A34", stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_shape(wobbly_rect_pts(21, 21, 6, 9, rng, 0.2), rng, fill=SUGAR_WHITE_HEX, stroke=INK_HEX, stroke_w=1.1, double_ink=False))
    # Spare coil on left hip + spinning lasso overhead right
    parts.append(f'<ellipse cx="14" cy="29" rx="4.0" ry="4.5" fill="none" stroke="#E0B660" stroke-width="2.1"/>')
    lasso = wobbly_ellipse_pts(37 + spin * 0.35, 13, 7.2, 4.6, rng, 14, 0.45)
    parts.append(sketch_shape(lasso, rng, fill=None, stroke="#E0B660", stroke_w=2.4, double_ink=False))
    parts.append(sketch_line(31, 22, 36, 17, rng, stroke="#E0B660", stroke_w=2.0, wobble=0.25))
    # Skull + ochre vaquero headband
    parts.append(sketch_calavera_skull(24, 15, 0.72, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    parts.append(sketch_line(17, 11, 31, 11, rng, stroke="#C98A3E", stroke_w=3.2, wobble=0.25))
    parts.append(sketch_line(17, 11.5, 11, 15, rng, stroke="#C98A3E", stroke_w=2.2, wobble=0.25))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_xolo(seed: int = 0) -> str:
    """R4C3: Tidewarden Dock — agile skeleton sailor in dark vest wielding wooden harpoon spear."""
    f = seed % 2
    rng = random.Random(2804 + f)
    bob = -0.6 if f else 0.7
    parts = [_ground_shadow(24, 42, 11, 3.4, rng, "#2A6B78")]
    # Skeletal legs in water-splashed stance
    parts.append(sketch_line(20, 31, 17, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=3.0, wobble=0.2))
    parts.append(sketch_line(27, 31, 30, 41, rng, stroke=SUGAR_WHITE_HEX, stroke_w=3.0, wobble=0.2))
    parts.append(sketch_line(20, 31, 17, 41, rng, stroke=INK_HEX, stroke_w=1.3, wobble=0.2))
    parts.append(sketch_line(27, 31, 30, 41, rng, stroke=INK_HEX, stroke_w=1.3, wobble=0.2))
    # Sleeveless sailor vest & shorts
    vest = wobbly_poly_pts([(17, 31 + bob), (30, 31 + bob), (29, 20 + bob), (18, 20 + bob)], rng, 2, 0.35)
    parts.append(sketch_shape(vest, rng, fill="#455661", stroke=INK_HEX, stroke_w=1.8))
    parts.append(sketch_line(18, 29 + bob, 29, 29 + bob, rng, stroke=TURQUOISE_HEX, stroke_w=2.2, wobble=0.2))
    # Diagonal wooden harpoon spear held across body
    parts.append(sketch_line(11, 35 + bob, 39, 17 + bob, rng, stroke="#6B4C38", stroke_w=2.5, wobble=0.25))
    tip = wobbly_poly_pts([(36, 16 + bob), (45, 13 + bob), (40, 21 + bob)], rng, 1, 0.25)
    parts.append(sketch_shape(tip, rng, fill="#8FC8D6", stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    # Clean calaca skull + subtle turquoise kerchief
    parts.append(sketch_calavera_skull(23.5, 14 + bob, 0.78, rng, SUGAR_WHITE_HEX, TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_alebrije(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2805 + f)
    flap = -4.5 if f else 4.0
    parts = [_ground_shadow(24, 42, 13, 3.8, rng)]
    # Fantastical turquoise & marigold wings
    lw = wobbly_poly_pts([(20, 22), (5, 11 + flap), (10, 24 + flap * 0.3), (19, 27)], rng, 2, 0.5)
    rw = wobbly_poly_pts([(28, 22), (43, 11 + flap), (38, 24 + flap * 0.3), (29, 27)], rng, 2, 0.5)
    parts.append(sketch_shape(lw, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_shape(rw, rng, fill=TURQUOISE_HEX, stroke=INK_HEX, stroke_w=1.9))
    # Curled chameleon/dragon tail
    tail = wobbly_poly_pts([(16, 33), (8, 37), (10, 32), (18, 35)], rng, 2, 0.4)
    parts.append(sketch_shape(tail, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.7, double_ink=False))
    # Vivid magenta guardian body + marigold spots
    body = wobbly_ellipse_pts(24, 27, 8.2, 9.2, rng, 14, 0.55)
    parts.append(sketch_shape(body, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=2.1))
    for sx, sy, col in ((20, 25, MARIGOLD_HEX), (28, 25, YELLOW_HEX), (24, 31, TURQUOISE_HEX)):
        parts.append(f'<circle cx="{sx}" cy="{sy}" r="2.2" fill="{col}" stroke="{INK_HEX}" stroke-width="0.9"/>')
    # Horned dragon-jaguar head
    horn_l = wobbly_poly_pts([(19, 13), (14, 6), (22, 11)], rng, 1, 0.2)
    horn_r = wobbly_poly_pts([(29, 13), (34, 6), (26, 11)], rng, 1, 0.2)
    parts.append(sketch_shape(horn_l, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    parts.append(sketch_shape(horn_r, rng, fill=YELLOW_HEX, stroke=INK_HEX, stroke_w=1.5, double_ink=False))
    head = wobbly_ellipse_pts(24, 15.5, 6.8, 5.5, rng, 12, 0.45)
    parts.append(sketch_shape(head, rng, fill=MARIGOLD_HEX, stroke=INK_HEX, stroke_w=1.9))
    parts.append(sketch_eyes(24, 15.5, 5.2, 1.7, rng, glow=TURQUOISE_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_ancestor(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2806 + f)
    float_y = -1.2 if f else 1.0
    parts = [_ground_shadow(24, 42, 10, 3.2, rng, "#2b6e68")]
    # Translucent glowing teal/gold spectral warrior body
    aura = wobbly_ellipse_pts(24, 24 + float_y, 13, 15, rng, 16, 1.0)
    parts.append(sketch_shape(aura, rng, fill=TURQUOISE_HEX, fill_opacity=0.22, stroke=TURQUOISE_HEX, stroke_w=1.2, double_ink=False))
    robe = wobbly_poly_pts([(15, 38 + float_y), (19, 34 + float_y), (24, 38 + float_y), (29, 34 + float_y), (33, 38 + float_y), (30, 20 + float_y), (18, 20 + float_y)], rng, 2, 0.5)
    parts.append(sketch_shape(robe, rng, fill=TEAL_HEX, fill_opacity=0.72, stroke=YELLOW_HEX, stroke_w=1.8, double_ink=False))
    # Glowing golden spear
    parts.append(sketch_line(36, 38 + float_y, 37, 10 + float_y, rng, stroke=YELLOW_HEX, stroke_w=2.2, wobble=0.3))
    tip = wobbly_poly_pts([(35, 11 + float_y), (37, 5 + float_y), (39, 11 + float_y)], rng, 1, 0.2)
    parts.append(sketch_shape(tip, rng, fill=SUGAR_WHITE_HEX, stroke=TURQUOISE_HEX, stroke_w=1.3, double_ink=False))
    # Ancestral skull + gold feathered crest
    parts.append(sketch_calavera_skull(24, 14 + float_y, 0.72, rng, SUGAR_WHITE_HEX, YELLOW_HEX, stroke=TEAL_HEX, glow_eyes=YELLOW_HEX))
    parts.append(sketch_marigold(24, 6 + float_y, 3.6, rng, YELLOW_HEX, stroke=TEAL_HEX))
    return wrap_svg("\n".join(parts), 48, 48)


def svg_soldier_militia(seed: int = 0) -> str:
    f = seed % 2
    rng = random.Random(2807 + f)
    bob = -0.6 if f else 0.6
    parts = [_ground_shadow(24, 42, 10, 3.2, rng)]
    # Legs
    parts.append(sketch_line(20, 32, 19, 41, rng, stroke=INK_HEX, stroke_w=2.4, wobble=0.25))
    parts.append(sketch_line(28, 32, 29, 41, rng, stroke=INK_HEX, stroke_w=2.4, wobble=0.25))
    # Humble peasant tunic
    tunic = wobbly_poly_pts([(17, 32 + bob), (31, 32 + bob), (29, 21 + bob), (19, 21 + bob)], rng, 2, 0.4)
    parts.append(sketch_shape(tunic, rng, fill="#d9c6a3", stroke=INK_HEX, stroke_w=1.9))
    # Red/magenta neck bandana
    bandana = wobbly_poly_pts([(19, 20 + bob), (29, 20 + bob), (24, 26 + bob)], rng, 1, 0.25)
    parts.append(sketch_shape(bandana, rng, fill=MAGENTA_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    # Wooden pitchfork / cudgel on right
    parts.append(sketch_line(35, 39, 37, 15 + bob, rng, stroke="#7a4c28", stroke_w=2.2, wobble=0.3))
    parts.append(sketch_line(34, 15 + bob, 40, 15 + bob, rng, stroke="#9aa8b8", stroke_w=1.8, wobble=0.2))
    parts.append(sketch_line(34, 15 + bob, 34, 10 + bob, rng, stroke="#9aa8b8", stroke_w=1.6, wobble=0.1))
    parts.append(sketch_line(37, 15 + bob, 37, 9 + bob, rng, stroke="#9aa8b8", stroke_w=1.6, wobble=0.1))
    parts.append(sketch_line(40, 15 + bob, 40, 10 + bob, rng, stroke="#9aa8b8", stroke_w=1.6, wobble=0.1))
    # Calaca skull + bandana cap
    parts.append(sketch_calavera_skull(24, 14.5 + bob, 0.68, rng, SUGAR_WHITE_HEX, MARIGOLD_HEX))
    cap = wobbly_poly_pts([(18, 12 + bob), (24, 8 + bob), (30, 12 + bob)], rng, 2, 0.3)
    parts.append(sketch_shape(cap, rng, fill=TEAL_HEX, stroke=INK_HEX, stroke_w=1.4, double_ink=False))
    return wrap_svg("\n".join(parts), 48, 48)


ENEMY_ART_FNS: dict[str, Callable[[int], str]] = {
    # Biome 1 Enemies
    "scarab": svg_scarab,
    "coyote": svg_coyote,
    "armadillo": svg_armadillo,
    "buzzard": svg_buzzard,
    "gila_shaman": svg_gila_shaman,
    "tumbleweed": svg_tumbleweed,
    "rattler": svg_rattler,
    "saguaro_golem": svg_saguaro_golem,
    "cactling": svg_cactling,
    "dust_devil": svg_dust_devil,
    "vulture_matriarch": svg_vulture_matriarch,

    # Biome 2 Enemies
    "lantern_moth": svg_lantern_moth,
    "calaca_debtor": svg_calaca_debtor,
    "nahual": svg_nahual,
    "nahual_beast": svg_nahual_beast,
    "bat_brujo": svg_bat_brujo,
    "chupacabra": svg_chupacabra,
    "llorona_wisp": svg_llorona_wisp,
    "jaguar_warrior": svg_jaguar_warrior,
    "night_drummer": svg_night_drummer,
    "obsidian_golem": svg_obsidian_golem,
    "caballo": svg_caballo,

    # Bosses
    "boss_xolo_gusano_buried": svg_boss_xolo_gusano_buried,
    "boss_xolo_gusano": svg_boss_xolo_gusano,
    "boss_xolo_gusano_p2": svg_boss_xolo_gusano_p2,
    "boss_charro_negro": svg_boss_charro_negro,
    "boss_charro_negro_foot": svg_boss_charro_negro_foot,

    # Soldiers & Summons
    "soldier_cantina": svg_soldier_cantina_1,
    "soldier_cantina_1": svg_soldier_cantina_1,
    "soldier_cantina_2": svg_soldier_cantina_2,
    "soldier_cantina_3": svg_soldier_cantina_3,
    "soldier_luchador": svg_soldier_luchador,
    "soldier_charro": svg_soldier_charro,
    "soldier_xolo": svg_soldier_xolo,
    "soldier_alebrije": svg_soldier_alebrije,
    "soldier_ancestor": svg_soldier_ancestor,
    "soldier_militia": svg_soldier_militia,
}
