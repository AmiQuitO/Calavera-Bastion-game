"""UI helpers: cached fonts, word-wrap / fit-to-box text, pills and a collision-free radial menu layout."""

from __future__ import annotations

import math

import pygame

from settings import BOTTOM_Y, CANVAS_W, FONT_FAMILIES, HUD_TOP_H, INK, RADIAL_BTN_R

_FONT_CACHE: dict[tuple[int, bool], pygame.font.Font] = {}


def get_font(size: int, bold: bool = True) -> pygame.font.Font:
    key = (int(size), bold)
    f = _FONT_CACHE.get(key)
    if f is None:
        f = pygame.font.SysFont(FONT_FAMILIES, int(size), bold=bold)
        _FONT_CACHE[key] = f
    return f


def wrap_text(font: pygame.font.Font, text: str, max_w: int) -> list[str]:
    """Greedy word wrap; words longer than max_w are hard-split so nothing overflows."""
    lines: list[str] = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split(" "):
            if not w:
                continue
            while font.size(w)[0] > max_w and len(w) > 1:
                # hard split an over-long word
                cut = len(w) - 1
                while cut > 1 and font.size(w[:cut] + "-")[0] > max_w:
                    cut -= 1
                if cur:
                    lines.append(cur)
                    cur = ""
                lines.append(w[:cut] + "-")
                w = w[cut:]
            cand = w if not cur else f"{cur} {w}"
            if font.size(cand)[0] <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return [ln for ln in lines if ln != ""] or [""]


def ellipsize(font: pygame.font.Font, text: str, max_w: int) -> str:
    if font.size(text)[0] <= max_w:
        return text
    t = text
    while len(t) > 1 and font.size(t + "...")[0] > max_w:
        t = t[:-1]
    return t.rstrip() + "..."


def fit_font(text: str, max_w: int, start: int, min_size: int = 9, bold: bool = True) -> pygame.font.Font:
    """Largest font (start..min_size) in which the single-line text fits max_w."""
    for s in range(int(start), int(min_size) - 1, -1):
        f = get_font(s, bold)
        if f.size(text)[0] <= max_w:
            return f
    return get_font(min_size, bold)


def render_fit(text: str, color, max_w: int, start: int, min_size: int = 9, bold: bool = True) -> pygame.Surface:
    f = fit_font(text, max_w, start, min_size, bold)
    return f.render(ellipsize(f, text, max_w), True, color)


def draw_text_center(canvas: pygame.Surface, text: str, color, cx: float, cy: float, max_w: int, start: int, min_size: int = 9) -> pygame.Rect:
    surf = render_fit(text, color, max_w, start, min_size)
    r = surf.get_rect(center=(int(cx), int(cy)))
    canvas.blit(surf, r)
    return r


def draw_wrapped(
    canvas: pygame.Surface,
    text: str,
    color,
    rect: pygame.Rect,
    start: int,
    min_size: int = 10,
    align: str = "left",
    line_gap: int = 2,
    shadow=None,
) -> int:
    """Wrap text into rect, shrinking the font until it fits the height. Returns bottom y."""
    chosen = get_font(min_size)
    lines = wrap_text(chosen, text, rect.w)
    for s in range(int(start), int(min_size) - 1, -1):
        f = get_font(s)
        ls = wrap_text(f, text, rect.w)
        if len(ls) * (f.get_linesize() + line_gap) <= rect.h:
            chosen, lines = f, ls
            break
    else:
        # still too tall at min size: truncate with ellipsis on last visible line
        f = chosen
        per = max(1, rect.h // (f.get_linesize() + line_gap))
        if len(lines) > per:
            lines = lines[:per]
            lines[-1] = ellipsize(f, lines[-1] + " ...", rect.w)
    y = rect.y
    for ln in lines:
        s = chosen.render(ln, True, color)
        x = rect.x if align == "left" else (rect.centerx - s.get_width() // 2 if align == "center" else rect.right - s.get_width())
        if shadow is not None:
            canvas.blit(chosen.render(ln, True, shadow), (x + 1, y + 1))
        canvas.blit(s, (x, y))
        y += chosen.get_linesize() + line_gap
    return y


def blit_text_centered(canvas: pygame.Surface, surf: pygame.Surface, cx: float, cy: float) -> None:
    """Blit a rendered text surface so its inked glyph bounding box is centered at (cx, cy)."""
    bbox = surf.get_bounding_rect()
    if bbox.w > 0 and bbox.h > 0:
        canvas.blit(surf, (int(round(cx - bbox.centerx)), int(round(cy - bbox.centery))))
    else:
        canvas.blit(surf, (int(round(cx - surf.get_width() * 0.5)), int(round(cy - surf.get_height() * 0.5))))


def draw_pill(canvas: pygame.Surface, text: str, color, cx: int, y: int, bg=INK, font_size: int = 11, max_w: int = 60) -> pygame.Rect:
    f = get_font(font_size)
    lbl = f.render(ellipsize(f, text, max_w), True, color)
    bbox = lbl.get_bounding_rect()
    pw = (bbox.w if bbox.w > 0 else lbl.get_width()) + 10
    pill = pygame.Rect(0, y, pw, max(14, (bbox.h if bbox.h > 0 else lbl.get_height()) + 6))
    pill.centerx = cx
    pygame.draw.rect(canvas, bg, pill, border_radius=5)
    blit_text_centered(canvas, lbl, pill.centerx, pill.centery)
    return pill


# ---------------------------------------------------------------------------
# Radial menu layout
# ---------------------------------------------------------------------------

PILL_H = 16
SCREEN_MARGIN = 3
MIN_CENTER_GAP = 2 * RADIAL_BTN_R + 6  # button-to-button centre distance


def _item_rect(x: float, y: float, pill_w: int) -> pygame.Rect:
    """Union of button circle + skill dots above + price pill below."""
    w = max(2 * RADIAL_BTN_R, pill_w)
    return pygame.Rect(int(x - w / 2), int(y - RADIAL_BTN_R - 8), w, 2 * RADIAL_BTN_R + 8 + PILL_H - 2)


def _in_bounds(x: float, y: float, pill_w: int, bounds: pygame.Rect) -> bool:
    return bounds.contains(_item_rect(x, y, pill_w))


def _overlaps(pts: list[tuple[float, float]], pill_ws: list[int]) -> bool:
    n = len(pts)
    for i in range(n):
        for j in range(i + 1, n):
            if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < MIN_CENTER_GAP:
                return True
            # a price pill must not sit on another button circle
            for a, b in ((i, j), (j, i)):
                pw = pill_ws[a]
                pill = pygame.Rect(int(pts[a][0] - pw / 2), int(pts[a][1] + RADIAL_BTN_R - 2), pw, PILL_H - 2)
                bx, by = pts[b]
                nx = max(pill.left, min(bx, pill.right))
                ny = max(pill.top, min(by, pill.bottom))
                if math.hypot(bx - nx, by - ny) < RADIAL_BTN_R + 1:
                    return True
                pb = pygame.Rect(int(pts[b][0] - pill_ws[b] / 2), int(pts[b][1] + RADIAL_BTN_R - 2), pill_ws[b], PILL_H - 2)
                if pill.colliderect(pb):
                    return True
    return False


def layout_radial(
    center: tuple[float, float],
    n: int,
    pill_ws: list[int],
    top_count: int | None = None,
    first_angle: float | None = None,
    bounds: pygame.Rect | None = None,
    min_radius: float = 48.0,
) -> list[tuple[float, float]]:
    """Return n button centres around `center`.

    Items are ordered clockwise. By default the first `top_count` items are centred on
    the top (north); the rest follow clockwise (sell, rally... end up at the bottom).
    The layout never overlaps (buttons, price pills) and stays inside `bounds`: when the
    pad is near a screen edge the buttons fan out along the free arc instead of shifting.
    """
    if bounds is None:
        bounds = pygame.Rect(SCREEN_MARGIN, HUD_TOP_H + SCREEN_MARGIN, CANVAS_W - 2 * SCREEN_MARGIN, BOTTOM_Y - HUD_TOP_H - 2 * SCREEN_MARGIN)
    cx, cy = center
    if n <= 0:
        return []
    if n == 1:
        for ang in (-90, 90, 0, 180):
            x, y = cx + min_radius * math.cos(math.radians(ang)), cy + min_radius * math.sin(math.radians(ang))
            if _in_bounds(x, y, pill_ws[0], bounds):
                return [(x, y)]
        return [(cx, cy - min_radius)]

    step_full = 360.0 / n
    if first_angle is None:
        tc = n if top_count is None else max(1, min(top_count, n))
        first_angle = -90.0 - (tc - 1) * 0.5 * step_full
    min_step = lambda r: math.degrees(2 * math.asin(min(1.0, MIN_CENTER_GAP / (2 * r)))) + 1.0  # noqa: E731

    best: list[tuple[float, float]] | None = None
    r = min_radius
    while r <= 96:
        if step_full >= min_step(r) or n <= 2:
            if n == 2:
                step_full_eff = 180.0
                fa = -90.0 if first_angle is None else first_angle
            else:
                step_full_eff, fa = step_full, first_angle
            pts = [(cx + r * math.cos(math.radians(fa + i * step_full_eff)), cy + r * math.sin(math.radians(fa + i * step_full_eff))) for i in range(n)]
            if all(_in_bounds(p[0], p[1], pill_ws[i], bounds) for i, p in enumerate(pts)) and not _overlaps(pts, pill_ws):
                return pts
        # Fan along the longest free arc
        valid = [_in_bounds(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), 36, bounds) for a in range(0, 360, 3)]
        if any(valid):
            # find longest circular run
            best_run: tuple[int, int] = (0, 0)
            start = None
            doubled = valid + valid
            run_start, run_len = 0, 0
            for i, v in enumerate(doubled):
                if v:
                    if run_len == 0:
                        run_start = i
                    run_len += 1
                    if run_len > best_run[1] and run_len <= len(valid):
                        best_run = (run_start, run_len)
                else:
                    run_len = 0
            del start
            span = (best_run[1] - 1) * 3.0
            need = (n - 1) * min_step(r)
            if span >= need:
                a0 = best_run[0] * 3.0
                # prefer arcs ordered clockwise from start; keep a small pad off the arc ends
                pad = min(6.0, max(0.0, (span - need) / 2))
                use = span - 2 * pad
                st = min(use / (n - 1), 100.0)
                mid = a0 + span / 2
                fa2 = mid - st * (n - 1) / 2
                pts = [(cx + r * math.cos(math.radians(fa2 + i * st)), cy + r * math.sin(math.radians(fa2 + i * st))) for i in range(n)]
                if all(_in_bounds(p[0], p[1], pill_ws[i], bounds) for i, p in enumerate(pts)) and not _overlaps(pts, pill_ws):
                    return pts
                best = best or pts
        r += 5.0
    # Fallback: shift the whole ring fully inside the screen
    r = max(min_radius, MIN_CENTER_GAP / (2 * math.sin(math.pi / n)) + 2)
    pts = [(cx + r * math.cos(math.radians(first_angle + i * step_full)), cy + r * math.sin(math.radians(first_angle + i * step_full))) for i in range(n)]
    minx = min(p[0] for p in pts) - 24
    maxx = max(p[0] for p in pts) + 24
    miny = min(p[1] for p in pts) - 26
    maxy = max(p[1] for p in pts) + 32
    dx = max(0.0, bounds.left - minx) - max(0.0, maxx - bounds.right)
    dy = max(0.0, bounds.top - miny) - max(0.0, maxy - bounds.bottom)
    return [(p[0] + dx, p[1] + dy) for p in pts]
