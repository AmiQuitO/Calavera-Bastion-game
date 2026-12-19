"""Procedural hand-drawn SVG drawing helpers and SpriteBank raster cache for Oasis Defence 2.0."""

from __future__ import annotations

import io
import math
import random
from typing import Callable

import pygame

from settings import INK_HEX


def _pts_to_path(pts: list[tuple[float, float]], closed: bool = True) -> str:
    if not pts:
        return ""
    parts = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        parts.append(f"L {x:.2f} {y:.2f}")
    if closed:
        parts.append("Z")
    return " ".join(parts)


def wobbly_ellipse_pts(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rng: random.Random,
    steps: int = 20,
    wobble: float = 1.25,
) -> list[tuple[float, float]]:
    pts = []
    phase = rng.uniform(0, math.tau)
    phase2 = rng.uniform(0, math.tau)
    for i in range(steps):
        a = (i / steps) * math.tau
        dr = (
            math.sin(a * 3 + phase) * wobble * 0.65
            + math.cos(a * 5 + phase2) * wobble * 0.35
            + rng.uniform(-wobble * 0.35, wobble * 0.35)
        )
        pts.append((cx + (rx + dr) * math.cos(a), cy + (ry + dr) * math.sin(a)))
    return pts


def wobbly_line_pts(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    rng: random.Random,
    segments: int = 5,
    wobble: float = 1.0,
) -> list[tuple[float, float]]:
    pts = [(x1 + rng.uniform(-0.35, 0.35), y1 + rng.uniform(-0.35, 0.35))]
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    for i in range(1, segments):
        t = i / segments
        off = rng.uniform(-wobble, wobble) * math.sin(t * math.pi)
        pts.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
    pts.append((x2 + rng.uniform(-0.35, 0.35), y2 + rng.uniform(-0.35, 0.35)))
    return pts


def wobbly_poly_pts(
    corners: list[tuple[float, float]],
    rng: random.Random,
    segs_per_edge: int = 4,
    wobble: float = 1.0,
    closed: bool = True,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    n = len(corners)
    limit = n if closed else n - 1
    for i in range(limit):
        p1 = corners[i]
        p2 = corners[(i + 1) % n]
        edge = wobbly_line_pts(p1[0], p1[1], p2[0], p2[1], rng, segs_per_edge, wobble)
        pts.extend(edge[:-1])
    if not closed and corners:
        pts.append(corners[-1])
    return pts


def wobbly_rect_pts(
    x: float,
    y: float,
    w: float,
    h: float,
    rng: random.Random,
    wobble: float = 1.0,
) -> list[tuple[float, float]]:
    return wobbly_poly_pts([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rng, 4, wobble, True)


def sketch_shape(
    pts: list[tuple[float, float]],
    rng: random.Random,
    fill: str | None = None,
    stroke: str = INK_HEX,
    stroke_w: float = 2.2,
    closed: bool = True,
    fill_offset: tuple[float, float] = (1.0, 1.0),
    fill_opacity: float = 1.0,
    double_ink: bool = True,
) -> str:
    """Hand-drawn polygon/contour with offset marker fill and felt-pen ink outline."""
    out = []
    if fill:
        ox, oy = fill_offset
        fpts = [(x + ox, y + oy) for x, y in pts]
        op = f' fill-opacity="{fill_opacity:.2f}"' if fill_opacity < 0.999 else ""
        out.append(f'<path d="{_pts_to_path(fpts, closed)}" fill="{fill}"{op} stroke="none"/>')
    if stroke and stroke_w > 0:
        d1 = _pts_to_path(pts, closed)
        out.append(
            f'<path d="{d1}" fill="none" stroke="{stroke}" stroke-width="{stroke_w:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        if double_ink:
            pts2 = [(x + rng.uniform(-0.75, 0.75), y + rng.uniform(-0.75, 0.75)) for x, y in pts]
            d2 = _pts_to_path(pts2, closed)
            out.append(
                f'<path d="{d2}" fill="none" stroke="{stroke}" stroke-opacity="0.34" '
                f'stroke-width="{max(0.85, stroke_w * 0.45):.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            )
    return "\n".join(out)


def sketch_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    rng: random.Random,
    stroke: str = INK_HEX,
    stroke_w: float = 1.9,
    wobble: float = 0.85,
) -> str:
    pts = wobbly_line_pts(x1, y1, x2, y2, rng, segments=4, wobble=wobble)
    return (
        f'<path d="{_pts_to_path(pts, False)}" fill="none" stroke="{stroke}" '
        f'stroke-width="{stroke_w:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def sketch_eyes(cx: float, cy: float, sep: float, r: float, rng: random.Random, angry: bool = False, glow: str = "#fff9ed") -> str:
    lx = cx - sep * 0.5 + rng.uniform(-0.25, 0.25)
    rx = cx + sep * 0.5 + rng.uniform(-0.25, 0.25)
    ey = cy + rng.uniform(-0.25, 0.25)
    parts = [
        f'<circle cx="{lx:.2f}" cy="{ey:.2f}" r="{r:.2f}" fill="{INK_HEX}"/>',
        f'<circle cx="{rx:.2f}" cy="{ey:.2f}" r="{r:.2f}" fill="{INK_HEX}"/>',
        f'<circle cx="{lx - r*0.24:.2f}" cy="{ey - r*0.24:.2f}" r="{max(0.6, r*0.34):.2f}" fill="{glow}"/>',
        f'<circle cx="{rx - r*0.24:.2f}" cy="{ey - r*0.24:.2f}" r="{max(0.6, r*0.34):.2f}" fill="{glow}"/>',
    ]
    if angry:
        parts.append(sketch_line(lx - r * 1.3, ey - r * 1.6, lx + r * 1.1, ey - r * 0.8, rng, stroke_w=1.7, wobble=0.25))
        parts.append(sketch_line(rx + r * 1.3, ey - r * 1.6, rx - r * 1.1, ey - r * 0.8, rng, stroke_w=1.7, wobble=0.25))
    return "\n".join(parts)


def sketch_calavera_skull(
    cx: float,
    cy: float,
    scale: float,
    rng: random.Random,
    fill: str = "#fbf3e4",
    accent: str = "#d6337a",
    stroke: str = INK_HEX,
    glow_eyes: str | None = None,
) -> str:
    """Reusable tiny hand-drawn sugar skull motif."""
    r = 7.0 * scale
    parts = []
    cranium = wobbly_ellipse_pts(cx, cy, r, r * 0.92, rng, 14, 0.45 * scale)
    jaw = wobbly_rect_pts(cx - r * 0.55, cy + r * 0.35, r * 1.1, r * 0.68, rng, 0.35 * scale)
    parts.append(sketch_shape(jaw, rng, fill=fill, stroke=stroke, stroke_w=1.6, double_ink=False))
    parts.append(sketch_shape(cranium, rng, fill=fill, stroke=stroke, stroke_w=1.7, double_ink=False))
    eye_col = glow_eyes if glow_eyes else accent
    parts.append(f'<circle cx="{cx - r*0.42:.2f}" cy="{cy:.2f}" r="{r*0.26:.2f}" fill="{INK_HEX}" stroke="{eye_col}" stroke-width="{max(0.8, 1.1*scale):.2f}"/>')
    parts.append(f'<circle cx="{cx + r*0.42:.2f}" cy="{cy:.2f}" r="{r*0.26:.2f}" fill="{INK_HEX}" stroke="{eye_col}" stroke-width="{max(0.8, 1.1*scale):.2f}"/>')
    # Forehead marigold petal dot
    parts.append(f'<circle cx="{cx:.2f}" cy="{cy - r*0.45:.2f}" r="{r*0.18:.2f}" fill="{accent}"/>')
    # Teeth ticks
    for off in (-0.3, 0.0, 0.3):
        tx = cx + off * r
        parts.append(sketch_line(tx, cy + r * 0.58, tx, cy + r * 0.95, rng, stroke=stroke, stroke_w=1.1, wobble=0.15))
    return "\n".join(parts)


def sketch_marigold(cx: float, cy: float, r: float, rng: random.Random, fill: str = "#f39c1f", stroke: str = INK_HEX) -> str:
    """Hand-sketched cempasuchil marigold blossom."""
    pts = []
    steps = 12
    for i in range(steps):
        a = (i / steps) * math.tau
        rad = r * (1.05 if i % 2 == 0 else 0.72) + rng.uniform(-0.35, 0.35)
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    s = sketch_shape(pts, rng, fill=fill, stroke=stroke, stroke_w=1.3, double_ink=False)
    s += f'\n<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{max(1.2, r*0.28):.2f}" fill="#f7d03c"/>'
    return s


def wrap_svg(body: str, w: int = 64, h: int = 64) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f"{body}\n"
        f"</svg>"
    )


class SpriteBank:
    """Caches rasterized 2-frame line-boil SVG surfaces keyed by (name, frame, w, h)."""

    def __init__(self, art_fns: dict[str, Callable[[int], str]]) -> None:
        self.art_fns = art_fns
        self._cache: dict[tuple[str, int, int, int], pygame.Surface] = {}

    @staticmethod
    def rasterize(svg_xml: str, size: tuple[int, int]) -> pygame.Surface:
        bio = io.BytesIO(svg_xml.encode("utf-8"))
        if hasattr(pygame.image, "load_sized_svg"):
            return pygame.image.load_sized_svg(bio, size).convert_alpha()
        surf = pygame.image.load(bio, "sprite.svg").convert_alpha()
        if surf.get_size() != size:
            surf = pygame.transform.smoothscale(surf, size)
        return surf

    def get(self, name: str, frame: int = 0, w: int = 48, h: int | None = None) -> pygame.Surface:
        hh = w if h is None else h
        f = frame % 2
        key = (name, f, w, hh)
        if key not in self._cache:
            fn = self.art_fns[name]
            self._cache[key] = self.rasterize(fn(f), (w, hh))
        return self._cache[key]
