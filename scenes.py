"""Scenes (Title, Vertical Parchment World Map, Battle with Radial Menu & Overlays)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import pygame

from art_core import SpriteBank
from data_enemies import BOSSES, ENEMIES
from data_towers import POWERS, TOWER_ORDER, TOWERS
from levels import LEVELS
from progress import new_unlock_notes_for, save_progress
from render import BattleRenderer, draw_star_poly, px_to_tile, tile_to_px
from settings import (
    BIOME_PALETTES,
    BOARD_Y,
    BOTTOM_Y,
    CANVAS_H,
    CANVAS_W,
    CHALLENGE_COLORS,
    CHALLENGE_ORDER,
    DANGER,
    DIFFICULTIES,
    DIFFICULTY_ORDER,
    FONT_FAMILIES,
    GATE_Y,
    GOLD_COL,
    HUD_TOP_H,
    INK,
    INK_SOFT,
    MAGENTA,
    MARIGOLD,
    MAX_CAMPAIGN_STARS,
    MAX_LIVES,
    MAX_TOTAL_STARS,
    PURPLE,
    RADIAL_BTN_R,
    RADIAL_MAX_X,
    RADIAL_MAX_Y,
    RADIAL_MIN_X,
    RADIAL_MIN_Y,
    RADIAL_RADIUS,
    SELL_REFUND_RATIO,
    SUGAR_WHITE,
    TEAL,
    TILE,
    TURQUOISE,
    YELLOW,
    challenge_config,
)
from sim import Battle
from ui_util import blit_text_centered, draw_pill, draw_text_center, draw_wrapped, fit_font, get_font, layout_radial, render_fit, wrap_text


def _wrap_text(font: pygame.font.Font, text: str, max_w: int) -> list[str]:
    words = text.split(" ")
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = w if not cur else f"{cur} {w}"
        if font.size(cand)[0] <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


@dataclass
class RadialOption:
    action: str           # "build", "upgrade", "spec", "skill", "sell", "rally"
    param: object         # ttype / None / spec_key / skill_idx
    cx: float
    cy: float
    icon_key: str
    cost_text: str
    affordable: bool
    locked: bool
    title: str
    desc: str
    preview_range: float | None = None
    skill_rank: int = 0
    is_skill: bool = False


def _draw_gear_icon(canvas: pygame.Surface, cx: float, cy: float, r: float, color=INK) -> None:
    """Draw a crisp vector settings gear icon (no missing-glyph risk)."""
    ix, iy = int(cx), int(cy)
    for i in range(8):
        ang = i * (math.tau / 8.0)
        tx = ix + math.cos(ang) * r
        ty = iy + math.sin(ang) * r
        pygame.draw.circle(canvas, color, (int(round(tx)), int(round(ty))), max(2, int(r * 0.28)))
    pygame.draw.circle(canvas, color, (ix, iy), max(4, int(r * 0.78)))
    pygame.draw.circle(canvas, SUGAR_WHITE, (ix, iy), max(2, int(r * 0.36)))


def _make_silhouette(spr: pygame.Surface, color=(42, 32, 48, 255)) -> pygame.Surface:
    try:
        return pygame.mask.from_surface(spr).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    except Exception:
        s = spr.copy()
        s.fill((36, 28, 42, 200), special_flags=pygame.BLEND_RGBA_MULT)
        return s


HAZARD_CODEX: list[tuple[str, str, tuple[int, int, int], str]] = [
    ("dust_storm", "Dust Storm", (214, 174, 108), "Desert wind sweeps across the board, temporarily slowing tower fire rate and burying pads under dust."),
    ("quicksand", "Quicksand", (186, 144, 84), "Soft sand traps slow walking enemies passing through marked tiles."),
    ("rubble_pad", "Rubble Pad", (138, 128, 116), "Stone debris blocks a build pad. Tap the pad and pay gold to clear it for a tower."),
    ("spirit_portal", "Spirit Portal", TURQUOISE, "Spectral tear that teleports enemies forward from the teal entrance to the purple exit."),
    ("restless_graves", "Restless Graves", PURPLE, "Marked tombstones warn before erupting with extra undead directly onto the road."),
    ("blessed_pad", "Blessed Pad", YELLOW, "Golden temple stone grants bonus range and attack power to any tower built upon it."),
    ("haunting", "Haunting", (128, 212, 224), "Wandering spirits spook towers temporarily. Tap a flagged tower to calm it immediately."),
    ("aztec_calendar", "Aztec Calendar", TEAL, "Cycles Sun (+20% fire rate), Obsidian (-20% foe speed), and Jade (+20% tower dmg). Tap dial or HUD badge for time left."),
    ("map_trap", "Map Trap (Gong / Mortar)", MARIGOLD, "Interactive battlefield weapon. Tap when lit (TAP!) to blast and stun nearby enemies on a cooldown."),
    ("marigold_breeze", "Marigold Breeze", MARIGOLD, "Warm festival petals drift across the town, energizing defenders and disrupting enemies."),
    ("marigold_bridge", "Marigold Bridge", YELLOW, "Glowing petal bridge tiles marking crossing zones over Ciudad de los Muertos canals."),
    ("colosseum_bull", "Plaza Bull Charge", DANGER, "Spectral bull charges around the colosseum ring, trampling and knocking back enemies in its path."),
]


class SettingsOverlay:
    """Reusable Settings modal: separate SFX/Music volume sliders, Auto-Wave toggle, and 2-step Save Reset."""

    def __init__(self, manager) -> None:
        self.mgr = manager
        self.open = False
        self.dragging: Optional[str] = None
        self.confirm_reset = False
        self.reset_done_timer = 0.0

        self.box = pygame.Rect(56, 208, CANVAS_W - 112, 504)
        sx = self.box.x + 34
        sw = self.box.w - 68
        self.sfx_track = pygame.Rect(sx, self.box.y + 114, sw, 14)
        self.music_track = pygame.Rect(sx, self.box.y + 188, sw, 14)
        self.auto_rect = pygame.Rect(self.box.x + 34, self.box.y + 240, sw, 46)
        self.reset_rect = pygame.Rect(self.box.x + 34, self.box.y + 362, sw, 42)
        half = (sw - 12) // 2
        self.confirm_yes_rect = pygame.Rect(self.box.x + 34, self.box.y + 362, half, 42)
        self.confirm_no_rect = pygame.Rect(self.box.x + 34 + half + 12, self.box.y + 362, sw - half - 12, 42)
        self.done_rect = pygame.Rect(CANVAS_W // 2 - 86, self.box.bottom - 66, 172, 46)

    def show(self) -> None:
        self.open = True
        self.dragging = None
        self.confirm_reset = False
        self.reset_done_timer = 0.0

    def close(self) -> None:
        self.open = False
        self.dragging = None
        self.confirm_reset = False

    def _ratio_from_x(self, track: pygame.Rect, x: float) -> float:
        return max(0.0, min(1.0, (x - track.left) / max(1.0, float(track.w))))

    def _apply_slider(self, which: str, x: float) -> None:
        if which == "sfx":
            self.mgr.set_sfx_volume(self._ratio_from_x(self.sfx_track, x))
        elif which == "music":
            self.mgr.set_music_volume(self._ratio_from_x(self.music_track, x))

    def handle_tap(self, x: float, y: float, on_reset=None) -> bool:
        if not self.open:
            return False
        if self.sfx_track.inflate(16, 26).collidepoint(x, y):
            self.dragging = "sfx"
            self._apply_slider("sfx", x)
            self.mgr.sound.play("coin")
            return True
        if self.music_track.inflate(16, 26).collidepoint(x, y):
            self.dragging = "music"
            self._apply_slider("music", x)
            return True
        if self.auto_rect.collidepoint(x, y):
            self.mgr.toggle_auto_wave()
            self.mgr.sound.play("coin")
            return True
        if self.confirm_reset:
            if self.confirm_yes_rect.collidepoint(x, y):
                self.mgr.reset_progress()
                self.confirm_reset = False
                self.reset_done_timer = 2.0
                self.mgr.sound.play("boom")
                if on_reset is not None:
                    on_reset()
                return True
            if self.confirm_no_rect.collidepoint(x, y):
                self.confirm_reset = False
                self.mgr.sound.play("coin")
                return True
        else:
            if self.reset_rect.collidepoint(x, y):
                self.confirm_reset = True
                self.mgr.sound.play("coin")
                return True
        if self.done_rect.collidepoint(x, y) or not self.box.collidepoint(x, y):
            self.close()
            self.mgr.sound.play("coin")
            return True
        return True

    def handle_drag(self, x: float, y: float) -> None:
        if self.open and self.dragging is not None:
            self._apply_slider(self.dragging, x)

    def handle_release(self) -> None:
        if self.dragging == "sfx":
            self.mgr.sound.play("coin")
        self.dragging = None

    def handle_key(self, key: int) -> bool:
        if self.open and key == pygame.K_ESCAPE:
            if self.confirm_reset:
                self.confirm_reset = False
            else:
                self.close()
            return True
        return False

    def update(self, dt: float) -> None:
        if self.reset_done_timer > 0.0:
            self.reset_done_timer = max(0.0, self.reset_done_timer - dt)

    def draw(self, canvas: pygame.Surface) -> None:
        if not self.open:
            return
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((18, 12, 24, 178))
        canvas.blit(dim, (0, 0))

        b = self.box
        pygame.draw.rect(canvas, SUGAR_WHITE, b, border_radius=18)
        pygame.draw.rect(canvas, MARIGOLD, b, 4, border_radius=18)
        pygame.draw.rect(canvas, INK, b, 2, border_radius=18)

        draw_text_center(canvas, "SETTINGS", INK, b.centerx, b.y + 38, b.w - 40, 26, 18)
        pygame.draw.line(canvas, MARIGOLD, (b.x + 28, b.y + 66), (b.right - 28, b.y + 66), 2)

        f_lbl = get_font(14)
        f_sm = get_font(12)
        f_xs = get_font(11)

        # Sliders
        sfx_v = float(self.mgr.progress.get("sfx_vol", 1.0))
        mus_v = float(self.mgr.progress.get("music_vol", 0.8))
        for label, val, track, fill_col in (
            ("SFX VOLUME", sfx_v, self.sfx_track, TEAL),
            ("MUSIC VOLUME", mus_v, self.music_track, MAGENTA),
        ):
            canvas.blit(f_lbl.render(label, True, INK), (track.x, track.y - 26))
            pct_s = f_lbl.render(f"{int(round(val * 100))}%", True, INK_SOFT)
            canvas.blit(pct_s, (track.right - pct_s.get_width(), track.y - 26))

            pygame.draw.rect(canvas, (214, 200, 182), track, border_radius=7)
            fill_w = max(0, int(round(track.w * val)))
            if fill_w > 0:
                pygame.draw.rect(canvas, fill_col, (track.x, track.y, fill_w, track.h), border_radius=7)
            pygame.draw.rect(canvas, INK, track, 2, border_radius=7)
            tx = int(track.x + fill_w)
            pygame.draw.circle(canvas, SUGAR_WHITE, (tx, track.centery), 12)
            pygame.draw.circle(canvas, INK, (tx, track.centery), 12, 2)
            pygame.draw.circle(canvas, fill_col, (tx, track.centery), 5)

        # Auto-Wave toggle
        auto_on = bool(self.mgr.progress.get("auto_wave", False))
        pygame.draw.rect(canvas, TEAL if auto_on else (164, 152, 138), self.auto_rect, border_radius=10)
        pygame.draw.rect(canvas, INK, self.auto_rect, 2, border_radius=10)
        at = f_lbl.render(f"AUTO-WAVE: {'ON' if auto_on else 'OFF'}", True, SUGAR_WHITE if auto_on else INK)
        blit_text_centered(canvas, at, self.auto_rect.centerx, self.auto_rect.centery)
        draw_text_center(canvas, "Calls next wave automatically once board clears.", INK_SOFT, b.centerx, self.auto_rect.bottom + 15, b.w - 48, 11, 9)

        # Controls hint box
        h_box = pygame.Rect(b.x + 34, self.auto_rect.bottom + 30, b.w - 68, 36)
        pygame.draw.rect(canvas, (238, 228, 210), h_box, border_radius=8)
        pygame.draw.rect(canvas, INK_SOFT, h_box, 1, border_radius=8)
        ht = f_xs.render("Keys: Space Pause | 1/2 Powers | F Speed | R Retry | Esc", True, INK_SOFT)
        blit_text_centered(canvas, ht, h_box.centerx, h_box.centery)

        # Reset progress (2-step)
        if self.confirm_reset:
            pygame.draw.rect(canvas, DANGER, self.confirm_yes_rect, border_radius=10)
            pygame.draw.rect(canvas, INK, self.confirm_yes_rect, 2, border_radius=10)
            yt = f_sm.render("CONFIRM RESET?", True, SUGAR_WHITE)
            blit_text_centered(canvas, yt, self.confirm_yes_rect.centerx, self.confirm_yes_rect.centery)

            pygame.draw.rect(canvas, (192, 180, 166), self.confirm_no_rect, border_radius=10)
            pygame.draw.rect(canvas, INK, self.confirm_no_rect, 2, border_radius=10)
            nt = f_sm.render("CANCEL", True, INK)
            blit_text_centered(canvas, nt, self.confirm_no_rect.centerx, self.confirm_no_rect.centery)
        else:
            pygame.draw.rect(canvas, (236, 198, 194), self.reset_rect, border_radius=10)
            pygame.draw.rect(canvas, DANGER, self.reset_rect, 2, border_radius=10)
            rt = f_sm.render("RESET CAMPAIGN PROGRESS", True, DANGER)
            blit_text_centered(canvas, rt, self.reset_rect.centerx, self.reset_rect.centery)

        if self.reset_done_timer > 0.0:
            draw_text_center(canvas, "Progress reset to Level 1.", TEAL, b.centerx, self.reset_rect.bottom + 15, b.w - 48, 12, 10)

        # Done button
        pygame.draw.rect(canvas, MARIGOLD, self.done_rect, border_radius=12)
        pygame.draw.rect(canvas, INK, self.done_rect, 2, border_radius=12)
        dt_s = f_lbl.render("DONE", True, INK)
        blit_text_centered(canvas, dt_s, self.done_rect.centerx, self.done_rect.centery)


class CodexScene:
    """Ofrenda Codex / Bestiary & Tower/Hazard Encyclopedia."""

    TABS = ("ENEMIES", "BOSSES", "TOWERS", "HAZARDS")

    def __init__(self, manager, return_to: str = "map") -> None:
        self.mgr = manager
        self.sprites: SpriteBank = manager.sprites
        self.return_to = return_to
        self.tab = "ENEMIES"
        self.scroll_y = 0.0
        self.max_scroll = 0.0
        self.t = 0.0
        self.detail: Optional[dict] = None
        self._dragging_scroll = False
        self._drag_last_y = 0.0
        self._drag_moved = 0.0
        self._pending_detail: Optional[dict] = None
        self._row_hits: list[tuple[pygame.Rect, dict]] = []

        self.back_rect = pygame.Rect(14, 12, 82, 34)
        self.view_rect = pygame.Rect(12, 112, CANVAS_W - 28, CANVAS_H - 126)
        tw = (CANVAS_W - 24 - 18) // 4
        self.tab_rects = {
            name: pygame.Rect(12 + i * (tw + 6), 66, tw, 36)
            for i, name in enumerate(self.TABS)
        }
        self.detail_box = pygame.Rect(42, 226, CANVAS_W - 84, 468)
        self.detail_close = pygame.Rect(CANVAS_W // 2 - 74, self.detail_box.bottom - 58, 148, 42)

        # Precompute hazard -> level list mapping
        self._hazard_levels: dict[str, list[int]] = {}
        for lv in LEVELS:
            seen_k = set()
            for h in lv.get("hazards", []):
                hk = h["kind"]
                if hk not in seen_k:
                    seen_k.add(hk)
                    self._hazard_levels.setdefault(hk, []).append(int(lv["id"]))

        self._sorted_enemies = sorted(
            ENEMIES.items(),
            key=lambda kv: (int(kv[1]["biome"]), int(kv[1]["unlock"]), kv[1]["name"]),
        )
        self._sorted_bosses = sorted(
            BOSSES.items(),
            key=lambda kv: int(kv[1]["biome"]),
        )

    def _seen_enemies(self) -> set[str]:
        return set(self.mgr.progress.get("seen_enemies", []))

    def _seen_bosses(self) -> set[str]:
        return set(self.mgr.progress.get("seen_bosses", []))

    def _content_height(self) -> int:
        if self.tab == "ENEMIES":
            return len(self._sorted_enemies) * 76 + 12
        if self.tab == "BOSSES":
            return len(self._sorted_bosses) * 116 + 12
        if self.tab == "TOWERS":
            return 4 * (80 + 3 * 68) + 2 * 76 + 44
        return len(HAZARD_CODEX) * 86 + 12

    def _clamp_scroll(self) -> None:
        self.max_scroll = max(0.0, float(self._content_height() - self.view_rect.h))
        self.scroll_y = max(0.0, min(self.max_scroll, self.scroll_y))

    def handle_scroll(self, dy: int) -> None:
        if self.detail is not None:
            return
        self.scroll_y -= dy * 58.0
        self._clamp_scroll()

    def handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            if self.detail is not None:
                self.detail = None
            else:
                self._go_back()

    def _go_back(self) -> None:
        self.mgr.sound.play("coin")
        if self.return_to == "title":
            self.mgr.go_title()
        else:
            self.mgr.go_map()

    def handle_drag(self, x: float, y: float) -> None:
        if self.detail is not None or not self._dragging_scroll:
            return
        dy = y - self._drag_last_y
        self._drag_last_y = y
        self._drag_moved += abs(dy)
        self.scroll_y -= dy
        self._clamp_scroll()

    def handle_release(self) -> None:
        if self._pending_detail is not None and self._drag_moved < 10.0:
            self.detail = self._pending_detail
            self.mgr.sound.play("coin")
        self._pending_detail = None
        self._dragging_scroll = False

    def handle_tap(self, x: float, y: float) -> None:
        if self.detail is not None:
            if self.detail_close.collidepoint(x, y) or not self.detail_box.collidepoint(x, y):
                self.detail = None
                self.mgr.sound.play("coin")
            return

        if self.back_rect.collidepoint(x, y):
            self._go_back()
            return

        for name, rect in self.tab_rects.items():
            if rect.collidepoint(x, y):
                self.tab = name
                self.scroll_y = 0.0
                self._clamp_scroll()
                self.mgr.sound.play("coin")
                return

        if self.view_rect.collidepoint(x, y):
            self._dragging_scroll = True
            self._drag_last_y = y
            self._drag_moved = 0.0
            self._pending_detail = None
            for r, payload in self._row_hits:
                if r.collidepoint(x, y):
                    self._pending_detail = payload
                    return

    def update(self, dt: float) -> None:
        self.t += dt
        self._clamp_scroll()
        self.mgr.sound.update_music(False, biome=0)

    def draw(self, canvas: pygame.Surface) -> None:
        canvas.fill((38, 28, 48))
        pygame.draw.rect(canvas, (30, 20, 38), (0, 0, CANVAS_W, 56))
        pygame.draw.line(canvas, MARIGOLD, (0, 56), (CANVAS_W, 56), 2)

        pygame.draw.rect(canvas, SUGAR_WHITE, self.back_rect, border_radius=8)
        pygame.draw.rect(canvas, INK, self.back_rect, 2, border_radius=8)
        bt = get_font(12).render("< BACK", True, INK)
        blit_text_centered(canvas, bt, self.back_rect.centerx, self.back_rect.centery)

        draw_text_center(canvas, "OFRENDA CODEX", SUGAR_WHITE, CANVAS_W // 2 - 10, 29, 240, 20, 14)

        seen_e = self._seen_enemies()
        seen_b = self._seen_bosses()
        disc_txt = f"{len(seen_e) + len(seen_b)}/{len(ENEMIES) + len(BOSSES)}"
        draw_text_center(canvas, disc_txt, YELLOW, CANVAS_W - 56, 29, 86, 14, 11)

        # Tabs
        for name, rect in self.tab_rects.items():
            active = (name == self.tab)
            pygame.draw.rect(canvas, MARIGOLD if active else (58, 44, 70), rect, border_radius=9)
            pygame.draw.rect(canvas, SUGAR_WHITE if active else INK, rect, 2, border_radius=9)
            draw_text_center(canvas, name, INK if active else SUGAR_WHITE, rect.centerx, rect.centery, rect.w - 8, 12, 10)

        # Scrollable list area
        canvas.set_clip(self.view_rect)
        self._row_hits = []
        frame = int(self.t * 4.0) % 2
        y = self.view_rect.y + 6 - int(self.scroll_y)

        if self.tab == "ENEMIES":
            y = self._draw_enemies(canvas, y, frame, seen_e)
        elif self.tab == "BOSSES":
            y = self._draw_bosses(canvas, y, frame, seen_b)
        elif self.tab == "TOWERS":
            y = self._draw_towers(canvas, y, frame)
        else:
            y = self._draw_hazards(canvas, y)
        canvas.set_clip(None)

        # Scrollbar
        if self.max_scroll > 0.0:
            track = pygame.Rect(CANVAS_W - 11, self.view_rect.y, 6, self.view_rect.h)
            pygame.draw.rect(canvas, (26, 18, 34), track, border_radius=3)
            thumb_h = max(36, int(track.h * (self.view_rect.h / max(1, self._content_height()))))
            ty = track.y + int((self.scroll_y / self.max_scroll) * (track.h - thumb_h))
            pygame.draw.rect(canvas, MARIGOLD, (track.x, ty, track.w, thumb_h), border_radius=3)

        if self.detail is not None:
            self._draw_detail(canvas, frame)

    def _draw_enemies(self, canvas: pygame.Surface, y: int, frame: int, seen_e: set[str]) -> int:
        f_md = get_font(14)
        f_xs = get_font(11)
        for ek, edef in self._sorted_enemies:
            card = pygame.Rect(self.view_rect.x + 2, y, self.view_rect.w - 4, 68)
            if card.bottom >= self.view_rect.top and card.top <= self.view_rect.bottom:
                known = ek in seen_e
                bg = SUGAR_WHITE if known else (68, 56, 78)
                pygame.draw.rect(canvas, bg, card, border_radius=10)
                pygame.draw.rect(canvas, MARIGOLD if (known and edef.get("elite")) else INK, card, 2, border_radius=10)

                spr = self.sprites.get(ek, frame, 48, 48)
                if not known:
                    spr = _make_silhouette(spr)
                canvas.blit(spr, (card.x + 10, card.centery - 24))

                if known:
                    bname = BIOME_PALETTES[int(edef["biome"])]["name"].split()[0]
                    canvas.blit(render_fit(edef["name"], INK, card.w - 156, 14, 11), (card.x + 68, card.y + 6))
                    draw_pill(canvas, f"B{edef['biome']} {bname}", SUGAR_WHITE, card.right - 46, card.y + 7, bg=PURPLE if int(edef["biome"]) >= 2 else TEAL, font_size=9, max_w=76)
                    arm_pct = int(round(float(edef["armor"]) * 100))
                    mr_pct = int(round(float(edef["mr"]) * 100))
                    stats = f"HP {int(edef['hp'])}  |  Spd {edef['speed']:.2f}  |  Arm {arm_pct}%  |  MR {mr_pct}%"
                    canvas.blit(render_fit(stats, INK_SOFT, card.w - 82, 11, 9), (card.x + 68, card.y + 29))
                    tags = []
                    if edef.get("flying"):
                        tags.append("FLY")
                    if edef.get("unblockable"):
                        tags.append("UNBLOCK")
                    if edef.get("elite"):
                        tags.append("ELITE")
                    if tags:
                        canvas.blit(f_xs.render("  ".join(tags), True, MAGENTA), (card.x + 68, card.y + 45))
                    self._row_hits.append((card.clip(self.view_rect), {
                        "type": "enemy", "key": ek, "def": edef, "title": edef["name"], "sprite": ek,
                    }))
                else:
                    canvas.blit(f_md.render("???", True, (214, 200, 224)), (card.x + 68, card.y + 16))
                    canvas.blit(f_xs.render(f"Unlocks on Level {edef['unlock']} (encounter to reveal)", True, (168, 152, 180)), (card.x + 68, card.y + 39))
            y += 76
        return y

    def _draw_bosses(self, canvas: pygame.Surface, y: int, frame: int, seen_b: set[str]) -> int:
        f_md = get_font(15)
        f_xs = get_font(11)
        boss_lv = {"xolo_gusano": 6, "charro_negro": 12, "mictlantecuhtli": 18, "reina_catrina": 24}
        for bk, bdef in self._sorted_bosses:
            card = pygame.Rect(self.view_rect.x + 2, y, self.view_rect.w - 4, 108)
            if card.bottom >= self.view_rect.top and card.top <= self.view_rect.bottom:
                known = bk in seen_b
                pygame.draw.rect(canvas, SUGAR_WHITE if known else (68, 56, 78), card, border_radius=12)
                pygame.draw.rect(canvas, DANGER if known else INK, card, 3 if known else 2, border_radius=12)
                spr = self.sprites.get(f"boss_{bk}", frame, 76, 76)
                if not known:
                    spr = _make_silhouette(spr)
                canvas.blit(spr, (card.x + 10, card.centery - 38))
                if known:
                    canvas.blit(render_fit(bdef["name"], DANGER, card.w - 104, 15, 11), (card.x + 96, card.y + 10))
                    arm_p = int(round(float(bdef["armor"]) * 100))
                    mr_p = int(round(float(bdef["mr"]) * 100))
                    canvas.blit(render_fit(f"HP {int(bdef['hp'])}  |  Arm {arm_p}%  |  MR {mr_p}%  |  Gold {bdef['gold']}g", INK, card.w - 108, 11, 9), (card.x + 96, card.y + 34))
                    draw_wrapped(canvas, bdef["desc"], INK_SOFT, pygame.Rect(card.x + 96, card.y + 54, card.w - 108, 46), 11, min_size=9, line_gap=1)
                    self._row_hits.append((card.clip(self.view_rect), {
                        "type": "boss", "key": bk, "def": bdef, "title": bdef["name"], "sprite": f"boss_{bk}",
                    }))
                else:
                    canvas.blit(f_md.render("??? (BOSS)", True, (214, 200, 224)), (card.x + 96, card.y + 32))
                    canvas.blit(f_xs.render(f"Appears on Level {boss_lv.get(bk, '?')}", True, (176, 158, 190)), (card.x + 96, card.y + 58))
            y += 116
        return y

    def _draw_towers(self, canvas: pygame.Surface, y: int, frame: int) -> int:
        unlocked_lv = int(self.mgr.progress.get("unlocked", 1))
        for ttype in TOWER_ORDER:
            tdef = TOWERS[ttype]
            hdr_card = pygame.Rect(self.view_rect.x + 2, y, self.view_rect.w - 4, 72)
            if hdr_card.bottom >= self.view_rect.top and hdr_card.top <= self.view_rect.bottom:
                pygame.draw.rect(canvas, (58, 46, 74), hdr_card, border_radius=10)
                pygame.draw.rect(canvas, MARIGOLD, hdr_card, 2, border_radius=10)
                canvas.blit(self.sprites.get(f"{ttype}_1", frame, 52, 58), (hdr_card.x + 10, hdr_card.centery - 30))
                canvas.blit(render_fit(tdef["name"], YELLOW, hdr_card.w - 86, 15, 11), (hdr_card.x + 70, hdr_card.y + 10))
                canvas.blit(render_fit(f"{tdef['role']}  |  T1 {tdef['tiers'][1]['cost']}g  ->  T2 {tdef['tiers'][2]['cost']}g  ->  T3 {tdef['tiers'][3]['cost']}g", SUGAR_WHITE, hdr_card.w - 86, 11, 9), (hdr_card.x + 70, hdr_card.y + 36))
                self._row_hits.append((hdr_card.clip(self.view_rect), {
                    "type": "tower", "key": ttype, "def": tdef, "title": tdef["name"], "sprite": f"{ttype}_3",
                }))
            y += 80

            for skey, sdef in tdef["specs"].items():
                scard = pygame.Rect(self.view_rect.x + 18, y, self.view_rect.w - 20, 62)
                if scard.bottom >= self.view_rect.top and scard.top <= self.view_rect.bottom:
                    is_open = unlocked_lv >= int(sdef["unlock_level"])
                    pygame.draw.rect(canvas, SUGAR_WHITE if is_open else (218, 208, 198), scard, border_radius=9)
                    pygame.draw.rect(canvas, TEAL if is_open else INK_SOFT, scard, 2, border_radius=9)
                    canvas.blit(self.sprites.get(f"{ttype}_{skey}", frame, 42, 48), (scard.x + 8, scard.centery - 25))
                    canvas.blit(render_fit(sdef["name"], INK, scard.w - 134, 13, 10), (scard.x + 56, scard.y + 8))
                    badge = f"{sdef['cost']}g" if is_open else f"Lvl {sdef['unlock_level']}"
                    draw_pill(canvas, badge, SUGAR_WHITE, scard.right - 34, scard.y + 8, bg=TEAL if is_open else INK_SOFT, font_size=10, max_w=54)
                    dt_lbl = str(sdef.get("damage_type", "melee")).upper()
                    if sdef.get("hits_air") and sdef.get("hits_ground"):
                        tgt = "Air+Ground"
                    elif sdef.get("hits_air"):
                        tgt = "Air"
                    else:
                        tgt = "Ground"
                    canvas.blit(render_fit(f"Rng {sdef['range']}  |  {dt_lbl}  |  {tgt}", INK_SOFT, scard.w - 70, 10, 9), (scard.x + 56, scard.y + 33))
                    self._row_hits.append((scard.clip(self.view_rect), {
                        "type": "spec", "ttype": ttype, "key": skey, "def": sdef, "title": sdef["name"], "sprite": f"{ttype}_{skey}",
                    }))
                y += 68

        # Powers section
        y += 8
        for pkey, pdef in POWERS.items():
            pcard = pygame.Rect(self.view_rect.x + 2, y, self.view_rect.w - 4, 68)
            if pcard.bottom >= self.view_rect.top and pcard.top <= self.view_rect.bottom:
                pygame.draw.rect(canvas, SUGAR_WHITE, pcard, border_radius=10)
                pygame.draw.rect(canvas, MAGENTA, pcard, 2, border_radius=10)
                canvas.blit(self.sprites.get(f"icon_{pkey}", frame, 44, 44), (pcard.x + 12, pcard.centery - 22))
                canvas.blit(render_fit(f"Power: {pdef['name']} (CD {int(pdef['cd'])}s)", INK, pcard.w - 82, 13, 10), (pcard.x + 68, pcard.y + 10))
                draw_wrapped(canvas, pdef["desc"], INK_SOFT, pygame.Rect(pcard.x + 68, pcard.y + 32, pcard.w - 80, 30), 10, min_size=9, line_gap=1)
            y += 76
        return y

    def _draw_hazards(self, canvas: pygame.Surface, y: int) -> int:
        for hk, title, col, desc in HAZARD_CODEX:
            card = pygame.Rect(self.view_rect.x + 2, y, self.view_rect.w - 4, 78)
            if card.bottom >= self.view_rect.top and card.top <= self.view_rect.bottom:
                pygame.draw.rect(canvas, SUGAR_WHITE, card, border_radius=10)
                pygame.draw.rect(canvas, col, card, 3, border_radius=10)
                pygame.draw.circle(canvas, col, (card.x + 28, card.centery), 14)
                pygame.draw.circle(canvas, INK, (card.x + 28, card.centery), 14, 2)
                lvs = self._hazard_levels.get(hk, [])
                lv_txt = "Levels: " + ", ".join(str(v) for v in lvs) if lvs else "Campaign Hazard"
                lv_surf = render_fit(lv_txt, PURPLE, 176, 10, 9)
                title_max = card.w - 72 - lv_surf.get_width()
                canvas.blit(render_fit(title, INK, max(120, title_max), 14, 10), (card.x + 54, card.y + 8))
                canvas.blit(lv_surf, (card.right - lv_surf.get_width() - 10, card.y + 10))
                draw_wrapped(canvas, desc, INK_SOFT, pygame.Rect(card.x + 54, card.y + 32, card.w - 66, 40), 11, min_size=9, line_gap=1)
            y += 86
        return y

    def _draw_detail(self, canvas: pygame.Surface, frame: int) -> None:
        d = self.detail
        assert d is not None
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((16, 10, 22, 185))
        canvas.blit(dim, (0, 0))

        box = self.detail_box
        pygame.draw.rect(canvas, SUGAR_WHITE, box, border_radius=18)
        pygame.draw.rect(canvas, MARIGOLD, box, 4, border_radius=18)
        pygame.draw.rect(canvas, INK, box, 2, border_radius=18)

        spr = self.sprites.get(d["sprite"], frame, 76, 84)
        canvas.blit(spr, (box.centerx - spr.get_width() // 2, box.y + 18))
        draw_text_center(canvas, d["title"], INK, box.centerx, box.y + 118, box.w - 36, 18, 12)

        y = box.y + 144
        raw = d["def"]
        dtype = d["type"]
        if dtype == "enemy":
            bname = BIOME_PALETTES[int(raw["biome"])]["name"]
            stats_lines = [
                f"Biome: {bname} (Level {raw['unlock']}+)",
                f"HP: {int(raw['hp'])}  |  Speed: {raw['speed']:.2f}  |  Gold: {raw['gold']}g",
                f"Armor: {int(round(raw['armor'] * 100))}%  |  Magic Resist: {int(round(raw['mr'] * 100))}%  |  Lives: {raw['lives']}",
                f"Flying: {'Yes' if raw.get('flying') else 'No'}  |  Unblockable: {'Yes' if raw.get('unblockable') else 'No'}",
            ]
            for ln in stats_lines:
                y = draw_wrapped(canvas, ln, INK_SOFT, pygame.Rect(box.x + 26, y, box.w - 52, 24), 12, min_size=10) + 4
            y += 6
            draw_wrapped(canvas, raw["desc"], INK, pygame.Rect(box.x + 26, y, box.w - 52, 120), 13, min_size=10, line_gap=2)
        elif dtype == "boss":
            bname = BIOME_PALETTES[int(raw["biome"])]["name"]
            stats_lines = [
                f"Biome: {bname}",
                f"HP: {int(raw['hp'])}  |  Gold: {raw['gold']}g",
                f"Armor: {int(round(raw['armor'] * 100))}%  |  Magic Resist: {int(round(raw['mr'] * 100))}%",
            ]
            for ln in stats_lines:
                y = draw_wrapped(canvas, ln, INK_SOFT, pygame.Rect(box.x + 26, y, box.w - 52, 24), 12, min_size=10) + 4
            y += 8
            draw_wrapped(canvas, raw["desc"], INK, pygame.Rect(box.x + 26, y, box.w - 52, 130), 13, min_size=10, line_gap=2)
        elif dtype == "tower":
            for t in (1, 2, 3):
                tc = raw["tiers"][t]
                y = draw_wrapped(canvas, f"T{t} ({tc['cost']}g, rng {tc['range']}): {tc['desc']}", INK, pygame.Rect(box.x + 26, y, box.w - 52, 64), 12, min_size=9, line_gap=1) + 10
        elif dtype == "spec":
            dt_lbl = str(raw.get("damage_type", "melee")).upper()
            y = draw_wrapped(canvas, f"Cost: {raw['cost']}g  |  Range: {raw['range']}  |  Type: {dt_lbl}  |  Unlock: Lvl {raw['unlock_level']}", INK_SOFT, pygame.Rect(box.x + 26, y, box.w - 52, 28), 11, min_size=9) + 6
            y = draw_wrapped(canvas, raw["desc"], INK, pygame.Rect(box.x + 26, y, box.w - 52, 68), 12, min_size=10, line_gap=2) + 8
            for sk in raw.get("skills", []):
                y = draw_wrapped(canvas, f"- {sk['name']} ({sk['cost']}g/rank): {sk['desc']}", TEAL, pygame.Rect(box.x + 26, y, box.w - 52, 54), 11, min_size=9, line_gap=1) + 6

        pygame.draw.rect(canvas, TEAL, self.detail_close, border_radius=12)
        pygame.draw.rect(canvas, INK, self.detail_close, 2, border_radius=12)
        ct = get_font(14).render("CLOSE", True, SUGAR_WHITE)
        blit_text_centered(canvas, ct, self.detail_close.centerx, self.detail_close.centery)


class TitleScene:
    def __init__(self, manager) -> None:
        self.mgr = manager
        self.sprites: SpriteBank = manager.sprites
        self.font_title = pygame.font.SysFont(FONT_FAMILIES, 36, bold=True)
        self.font_sub = pygame.font.SysFont(FONT_FAMILIES, 18, bold=True)
        self.font_btn = pygame.font.SysFont(FONT_FAMILIES, 24, bold=True)
        self.font_sm = pygame.font.SysFont(FONT_FAMILIES, 14, bold=True)
        self.t = 0.0
        self.play_rect = pygame.Rect(CANVAS_W // 2 - 110, 646, 220, 60)
        self.quick_rect = pygame.Rect(CANVAS_W // 2 - 96, 718, 192, 42)
        self.codex_rect = pygame.Rect(18, 18, 92, 42)
        self.settings_rect = pygame.Rect(CANVAS_W - 112, 18, 44, 42)
        self.sound_rect = pygame.Rect(CANVAS_W - 60, 18, 42, 42)
        self.settings = SettingsOverlay(manager)

    def handle_tap(self, x: float, y: float) -> None:
        if self.settings.handle_tap(x, y):
            return
        if self.codex_rect.collidepoint(x, y):
            self.mgr.sound.play("coin")
            self.mgr.go_codex(return_to="title")
            return
        if self.settings_rect.collidepoint(x, y):
            self.mgr.sound.play("coin")
            self.settings.show()
            return
        if self.sound_rect.collidepoint(x, y):
            self.mgr.toggle_sound()
            return
        if self.play_rect.collidepoint(x, y):
            self.mgr.sound.play("guitar")
            self.mgr.go_map()
            return
        unlocked = max(1, min(24, int(self.mgr.progress.get("unlocked", 1))))
        total_stars = self.mgr.total_stars()
        if (unlocked > 1 or total_stars > 0) and self.quick_rect.collidepoint(x, y):
            self.mgr.sound.play("guitar")
            self.mgr.start_level(unlocked)

    def handle_drag(self, x: float, y: float) -> None:
        self.settings.handle_drag(x, y)

    def handle_release(self) -> None:
        self.settings.handle_release()

    def handle_key(self, key: int) -> None:
        self.settings.handle_key(key)

    def update(self, dt: float) -> None:
        self.t += dt
        self.settings.update(dt)
        self.mgr.sound.update_music(False, biome=0)

    def draw(self, canvas: pygame.Surface) -> None:
        # Festive gradient twilight-marigold sky
        for y in range(CANVAS_H):
            f = y / CANVAS_H
            c = (
                int(64 + (235 - 64) * (1.0 - abs(f - 0.52) * 1.4)),
                int(36 + (140 - 36) * (1.0 - abs(f - 0.52) * 1.4)),
                int(78 + (50 - 78) * (1.0 - abs(f - 0.52) * 1.4)),
            )
            c = tuple(max(18, min(255, v)) for v in c)
            pygame.draw.line(canvas, c, (0, y), (CANVAS_W, y))

        # Ambient twinkling stars & floating marigold petals
        for i in range(18):
            sx = (i * 67 + 23) % (CANVAS_W - 24) + 12
            sy = (i * 43 + 18) % 440 + 18
            if int(self.t * 2.5 + i) % 3 != 0:
                pygame.draw.circle(canvas, YELLOW if i % 3 == 0 else SUGAR_WHITE, (sx, sy), 1 if i % 2 else 2)

        # Desert ridge & ofrenda silhouette at bottom
        pygame.draw.rect(canvas, (217, 178, 124), (0, 774, CANVAS_W, 186))
        pygame.draw.line(canvas, INK, (0, 774), (CANVAS_W, 774), 3)

        frame = int(self.t * 4.0) % 2
        banner = self.sprites.get("papel_banner", frame, 140, 52)
        for bx in range(-6, CANVAS_W, 134):
            canvas.blit(banner, (bx, 58))

        # Showcase gate & towers (positioned cleanly above progress pill)
        gate = self.sprites.get("ofrenda_gate", frame, 176, 136)
        canvas.blit(gate, (CANVAS_W // 2 - 88, 444))
        for idx, (k, sx, sy) in enumerate([
            ("archer_mariachi", 88, 514),
            ("mage_catrina", 184, 480),
            ("barracks_luchador", 356, 480),
            ("artillery_pinata", 452, 514),
        ]):
            spr = self.sprites.get(k, (frame + idx) % 2, 72, 90)
            canvas.blit(spr, (sx - 36, sy - 76))

        # Title medallion card
        card = pygame.Rect(42, 148, CANVAS_W - 84, 210)
        pygame.draw.rect(canvas, SUGAR_WHITE, card, border_radius=20)
        pygame.draw.rect(canvas, MARIGOLD, card, 4, border_radius=20)
        pygame.draw.rect(canvas, INK, card, 2, border_radius=20)

        skull = self.sprites.get("icon_skull", frame, 64, 64)
        canvas.blit(skull, (CANVAS_W // 2 - 32, 162))

        t1 = self.font_title.render("CALAVERA BASTION", True, INK)
        t2 = self.font_sub.render("Dia de los Muertos Edition", True, MAGENTA)
        canvas.blit(t1, (CANVAS_W // 2 - t1.get_width() // 2, 232))
        canvas.blit(t2, (CANVAS_W // 2 - t2.get_width() // 2, 280))
        draw_text_center(canvas, "24 Maps  -  4 Biomes  -  12 Specs  -  4 Bosses", INK_SOFT, CANVAS_W // 2, 324, card.w - 28, 14, 11)

        unlocked = max(1, min(24, int(self.mgr.progress.get("unlocked", 1))))
        total_stars = self.mgr.total_stars()
        pill_r = pygame.Rect(CANVAS_W // 2 - 175, 598, 350, 28)
        pygame.draw.rect(canvas, (34, 24, 38), pill_r, border_radius=12)
        pygame.draw.rect(canvas, MARIGOLD, pill_r, 2, border_radius=12)
        draw_text_center(canvas, f"Campaign Progress: Level {unlocked}/24  •  {total_stars}/{MAX_TOTAL_STARS} Stars", YELLOW, pill_r.centerx, pill_r.centery, pill_r.w - 20, 13, 10)

        # Play button
        pulse = 1.0 + 0.03 * math.sin(self.t * 4.5)
        pr = self.play_rect.inflate(int((pulse - 1.0) * 140), int((pulse - 1.0) * 40))
        pygame.draw.rect(canvas, MARIGOLD, pr, border_radius=16)
        pygame.draw.rect(canvas, INK, pr, 3, border_radius=16)
        draw_text_center(canvas, "CAMPAIGN MAP" if (unlocked > 1 or total_stars > 0) else "PLAY", INK, pr.centerx, pr.centery, pr.w - 24, 22, 14)

        if unlocked > 1 or total_stars > 0:
            pygame.draw.rect(canvas, TEAL, self.quick_rect, border_radius=12)
            pygame.draw.rect(canvas, INK, self.quick_rect, 2, border_radius=12)
            draw_text_center(canvas, f"CONTINUE (LEVEL {unlocked})", SUGAR_WHITE, self.quick_rect.centerx, self.quick_rect.centery, self.quick_rect.w - 16, 15, 11)

        # Top bar: Codex, Settings, Sound toggle
        pygame.draw.rect(canvas, SUGAR_WHITE, self.codex_rect, border_radius=10)
        pygame.draw.rect(canvas, INK, self.codex_rect, 2, border_radius=10)
        cx_s = get_font(13).render("CODEX", True, INK)
        blit_text_centered(canvas, cx_s, self.codex_rect.centerx, self.codex_rect.centery)

        pygame.draw.rect(canvas, SUGAR_WHITE, self.settings_rect, border_radius=10)
        pygame.draw.rect(canvas, INK, self.settings_rect, 2, border_radius=10)
        _draw_gear_icon(canvas, self.settings_rect.centerx, self.settings_rect.centery, 11, INK)

        pygame.draw.rect(canvas, SUGAR_WHITE, self.sound_rect, border_radius=10)
        pygame.draw.rect(canvas, INK, self.sound_rect, 2, border_radius=10)
        skey = "icon_sound_on" if self.mgr.progress["sound"] else "icon_sound_off"
        canvas.blit(self.sprites.get(skey, 0, 28, 28), (self.sound_rect.x + 7, self.sound_rect.y + 7))

        self.settings.draw(canvas)


class MapScene:
    """Scrollable vertical parchment world map across all 4 biomes (24 levels, 72 stars)."""

    MAP_H = 1880
    MAX_SCROLL = MAP_H - CANVAS_H
    BIOME_BANDS = [
        (1, "BIOME I: MARIGOLD DESERT", "I Desert", 56, 510, (238, 214, 170), (212, 172, 120), INK_SOFT),
        (2, "BIOME II: PANTEON NIGHT", "II Panteon", 510, 965, (76, 60, 94), (138, 120, 150), YELLOW),
        (3, "BIOME III: AZTEC TEMPLES", "III Aztec", 965, 1420, (58, 82, 68), (154, 140, 114), YELLOW),
        (4, "BIOME IV: CIUDAD DE LOS MUERTOS", "IV Ciudad", 1420, 1880, (46, 34, 82), (110, 77, 136), MARIGOLD),
    ]

    FLAG_COORDS = [
        # Biome 1 (L1-L6)
        (110, 128), (245, 165), (395, 152), (430, 260), (270, 312), (128, 378),
        # Biome 2 (L7-L12)
        (145, 565), (305, 608), (425, 672), (345, 765), (175, 808), (295, 895),
        # Biome 3 (L13-L18)
        (125, 1025), (275, 1068), (415, 1125), (365, 1225), (195, 1268), (305, 1355),
        # Biome 4 (L19-L24)
        (135, 1480), (285, 1525), (420, 1580), (355, 1675), (185, 1720), (295, 1805),
    ]

    def __init__(self, manager) -> None:
        self.mgr = manager
        self.sprites: SpriteBank = manager.sprites
        self.font_h = pygame.font.SysFont(FONT_FAMILIES, 20, bold=True)
        self.font_md = pygame.font.SysFont(FONT_FAMILIES, 16, bold=True)
        self.font_sm = pygame.font.SysFont(FONT_FAMILIES, 13, bold=True)
        self.t = 0.0
        self.selected_lv: Optional[int] = None
        last_diff = str(self.mgr.progress.get("last_diff", "medium"))
        self.selected_diff: str = last_diff if last_diff in DIFFICULTIES else "medium"
        self.selected_challenge: Optional[str] = None
        unlocked = max(1, min(24, int(self.mgr.progress["unlocked"])))
        uy = self.FLAG_COORDS[unlocked - 1][1]
        self.scroll_y = max(0.0, min(float(self.MAX_SCROLL), float(uy - CANVAS_H // 2)))
        self.back_rect = pygame.Rect(12, 12, 66, 34)
        self.codex_rect = pygame.Rect(248, 12, 66, 34)
        self.settings_rect = pygame.Rect(436, 12, 36, 34)
        self.sound_rect = pygame.Rect(480, 10, 38, 38)
        self.settings = SettingsOverlay(manager)
        self.card_rect = pygame.Rect(44, 224, CANVAS_W - 88, 468)
        self.play_btn_rect = pygame.Rect(CANVAS_W // 2 - 96, self.card_rect.bottom - 60, 192, 46)
        btn_w, gap = 128, 12
        x0 = CANVAS_W // 2 - (btn_w * 3 + gap * 2) // 2
        self.diff_btns = {
            dk: pygame.Rect(x0 + i * (btn_w + gap), self.card_rect.y + 216, btn_w, 46)
            for i, dk in enumerate(DIFFICULTY_ORDER)
        }
        cb_w, cb_gap = 198, 12
        cx0 = CANVAS_W // 2 - (cb_w * 2 + cb_gap) // 2
        self.challenge_btns = {
            ck: pygame.Rect(cx0 + i * (cb_w + cb_gap), self.card_rect.y + 286, cb_w, 48)
            for i, ck in enumerate(CHALLENGE_ORDER)
        }
        self.biome_tabs = [
            pygame.Rect(14 + i * 130, CANVAS_H - 46, 122, 32)
            for i in range(4)
        ]
        self._map_bg = self._build_map_surface()

    def _build_map_surface(self) -> pygame.Surface:
        """Render rich Kingdom Rush-style illustrated 540x1880 world map once."""
        import random
        surf = pygame.Surface((CANVAS_W, self.MAP_H))
        rng = random.Random(2026)

        # 1. Base 4 biome fills + organic wavy transitions
        surf.fill((238, 214, 170))
        for b_idx, _, _, y0, y1, bg_col, _, _ in self.BIOME_BANDS:
            if b_idx == 1:
                pygame.draw.rect(surf, bg_col, (0, 0, CANVAS_W, y1 + 20))
            else:
                pts = [(0, self.MAP_H), (0, y0)]
                for x in range(0, CANVAS_W + 20, 20):
                    wy = y0 + math.sin(x * 0.025 + b_idx * 1.7) * 14 + math.cos(x * 0.06) * 6
                    pts.append((x, int(wy)))
                pts.append((CANVAS_W, self.MAP_H))
                pygame.draw.polygon(surf, bg_col, pts)
                pygame.draw.lines(surf, INK, False, pts[1:-1], 3)

        # 2. Biome terrain features & landmarks
        # Biome 1 (Marigold Desert): rolling dunes, mesas & oasis pond
        for dx, dy, rw, rh in ((95, 225, 110, 26), (340, 360, 125, 28), (430, 120, 95, 22)):
            pygame.draw.ellipse(surf, (224, 194, 142), (dx - rw // 2, dy - rh // 2, rw, rh))
            pygame.draw.arc(surf, (192, 158, 106), (dx - rw // 2, dy - rh // 2, rw, rh), 0.1, 3.0, 2)
        # Desert Oasis pond (center-left)
        pygame.draw.ellipse(surf, (196, 162, 108), (42, 238, 96, 52))
        pygame.draw.ellipse(surf, (64, 168, 178), (48, 244, 84, 40))
        pygame.draw.ellipse(surf, (112, 210, 216), (62, 252, 42, 16))
        # Canyon mesa
        mesa = [(440, 425), (455, 392), (510, 392), (525, 425)]
        pygame.draw.polygon(surf, (196, 128, 76), mesa)
        pygame.draw.polygon(surf, INK, mesa, 2)

        # Biome 2 (Panteon Night): misty hills & iron fence posts
        for hx, hy, hr in ((110, 680, 90), (420, 560, 85), (440, 835, 95)):
            pygame.draw.ellipse(surf, (64, 50, 82), (hx - hr, hy - 28, hr * 2, 56))
        for fx in range(28, 140, 18):
            pygame.draw.line(surf, (38, 30, 48), (fx, 725), (fx, 742), 2)
        pygame.draw.line(surf, (38, 30, 48), (24, 732), (138, 732), 2)

        # Biome 3 (Aztec Temples): stepped Aztec pyramid, jungle canopy & jade river
        # Jade river crossing Biome 3
        riv_pts = [(0, 1175), (140, 1160), (280, 1185), (420, 1165), (540, 1178)]
        pygame.draw.lines(surf, (34, 118, 108), False, riv_pts, 22)
        pygame.draw.lines(surf, (58, 164, 148), False, riv_pts, 14)
        # Stepped Aztec pyramid landmark (top-right of Biome 3)
        px, py = 468, 1015
        for step, (sw, sh, col) in enumerate(((88, 16, (108, 122, 104)), (66, 14, (124, 138, 118)), (44, 14, (140, 152, 130)), (26, 12, MARIGOLD))):
            r = pygame.Rect(px - sw // 2, py - step * 13, sw, sh)
            pygame.draw.rect(surf, col, r)
            pygame.draw.rect(surf, INK, r, 2)
        # Jungle foliage clusters
        for cx, cy in ((56, 1110), (74, 1122), (48, 1130), (476, 1295), (496, 1310), (460, 1312)):
            pygame.draw.circle(surf, (36, 92, 62), (cx, cy), 18)
            pygame.draw.circle(surf, (54, 122, 82), (cx - 3, cy - 3), 12)
            pygame.draw.circle(surf, INK, (cx, cy), 18, 2)

        # Biome 4 (Ciudad de los Muertos): marigold river, bridge, colorful colonial houses & Ofrenda Gate
        mriv = [(0, 1622), (160, 1636), (340, 1612), (540, 1628)]
        pygame.draw.lines(surf, (28, 86, 132), False, mriv, 24)
        pygame.draw.lines(surf, TURQUOISE, False, mriv, 14)
        # Colonial plaza houses
        for hx, hy, hcol, rcol in ((62, 1565, (142, 76, 158), MARIGOLD), (465, 1485, (56, 152, 162), MAGENTA), (455, 1745, (186, 68, 128), YELLOW)):
            pygame.draw.rect(surf, hcol, (hx - 22, hy - 18, 44, 30), border_radius=4)
            pygame.draw.rect(surf, INK, (hx - 22, hy - 18, 44, 30), 2, border_radius=4)
            pygame.draw.polygon(surf, rcol, [(hx - 26, hy - 18), (hx, hy - 34), (hx + 26, hy - 18)])
            pygame.draw.polygon(surf, INK, [(hx - 26, hy - 18), (hx, hy - 34), (hx + 26, hy - 18)], 2)
            pygame.draw.rect(surf, YELLOW, (hx - 6, hy - 8, 12, 14), border_radius=2)
        # Final Ofrenda Gate landmark below L24
        gate = self.sprites.get("ofrenda_gate", 0, 120, 94)
        surf.blit(gate, (295 - 60, 1785))

        # 3. Curved dashed Kingdom Rush road connecting all 24 flags
        road_pts: list[tuple[float, float]] = []
        for i in range(len(self.FLAG_COORDS) - 1):
            x1, y1 = self.FLAG_COORDS[i]
            x2, y2 = self.FLAG_COORDS[i + 1]
            mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
            dx, dy = x2 - x1, y2 - y1
            bend = 22.0 if i % 2 == 0 else -22.0
            ln = max(1.0, math.hypot(dx, dy))
            cx, cy = mx - (dy / ln) * bend, my + (dx / ln) * bend
            for s in range(10):
                t = s / 10.0
                px = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2
                py = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2
                road_pts.append((px, py))
        road_pts.append(self.FLAG_COORDS[-1])

        for i in range(len(road_pts) - 1):
            pygame.draw.line(surf, INK, road_pts[i], road_pts[i + 1], 14)
        for i in range(len(road_pts) - 1):
            b_i = min(3, int((road_pts[i][1] - 56) // 455))
            rcol = self.BIOME_BANDS[max(0, b_i)][6]
            pygame.draw.line(surf, rcol, road_pts[i], road_pts[i + 1], 9)
        # Dashed red/gold trail stones
        for i in range(0, len(road_pts), 2):
            px, py = int(road_pts[i][0]), int(road_pts[i][1])
            dcol = DANGER if py < 1420 else YELLOW
            pygame.draw.circle(surf, dcol, (px, py), 3)

        # 4. Clustered Biome Props (placed cleanly away from all 24 flags)
        biome_props = {
            1: ["prop_cactus", "prop_marigold", "prop_cow_skull"],
            2: ["prop_tombstone", "prop_candle", "prop_cross", "prop_marigold"],
            3: ["prop_aztec_totem", "prop_obsidian_brazier", "prop_marigold"],
            4: ["prop_fiesta_lantern", "prop_colonial_arch", "prop_marigold", "prop_candle"],
        }
        for b_idx, _, _, y0, y1, _, _, _ in self.BIOME_BANDS:
            pool = biome_props[b_idx]
            placed = 0
            tries = 0
            while placed < 22 and tries < 180:
                tries += 1
                px = rng.randint(28, CANVAS_W - 28)
                py = rng.randint(y0 + 36, y1 - 24)
                if any(math.hypot(px - fx, py - fy) < 46 for (fx, fy) in self.FLAG_COORDS):
                    continue
                if any(math.hypot(px - rx, py - ry) < 24 for (rx, ry) in road_pts[::3]):
                    continue
                pname = rng.choice(pool)
                spr = self.sprites.get(pname, 0, 32, 32)
                surf.blit(spr, (px - 16, py - 16))
                placed += 1

        # 5. Classic Compass Rose in bottom-left of Biome 1
        cx, cy = 54, 438
        pygame.draw.circle(surf, (226, 198, 152), (cx, cy), 20)
        pygame.draw.circle(surf, INK, (cx, cy), 20, 2)
        for ang, col in ((0, INK), (90, MARIGOLD), (180, INK), (270, DANGER)):
            rad = math.radians(ang)
            tip = (cx + math.cos(rad) * 16, cy + math.sin(rad) * 16)
            pygame.draw.line(surf, col, (cx, cy), tip, 3)

        return surf

    def handle_scroll(self, dy: int) -> None:
        if self.selected_lv is not None or self.settings.open:
            return
        self.scroll_y = max(0.0, min(float(self.MAX_SCROLL), self.scroll_y - dy * 64.0))

    def _on_progress_reset(self) -> None:
        self.selected_lv = None
        self.selected_challenge = None
        self.selected_diff = str(self.mgr.progress.get("last_diff", "medium"))
        self.scroll_y = 0.0

    def handle_drag(self, x: float, y: float) -> None:
        self.settings.handle_drag(x, y)

    def handle_release(self) -> None:
        self.settings.handle_release()

    def handle_key(self, key: int) -> None:
        if self.settings.handle_key(key):
            return
        if key == pygame.K_ESCAPE and self.selected_lv is not None:
            self.selected_lv = None

    def handle_tap(self, x: float, y: float) -> None:
        if self.settings.handle_tap(x, y, on_reset=self._on_progress_reset):
            return
        if self.selected_lv is not None:
            chal_unlocked = self.mgr.challenges_unlocked_for(self.selected_lv)
            for dk, drect in self.diff_btns.items():
                if drect.collidepoint(x, y):
                    self.selected_diff = dk
                    self.selected_challenge = None
                    self.mgr.progress["last_diff"] = dk
                    save_progress(self.mgr.progress)
                    self.mgr.sound.play("coin")
                    return
            for ck, crect in self.challenge_btns.items():
                if crect.collidepoint(x, y):
                    if chal_unlocked:
                        self.selected_challenge = ck
                        self.mgr.sound.play("coin")
                    return
            if self.play_btn_rect.collidepoint(x, y):
                lv = self.selected_lv
                diff = self.selected_diff
                chal = self.selected_challenge if chal_unlocked else None
                self.selected_lv = None
                self.selected_challenge = None
                self.mgr.sound.play("guitar")
                self.mgr.start_level(lv, difficulty=diff, challenge=chal)
                return
            if not self.card_rect.collidepoint(x, y):
                self.selected_lv = None
                self.selected_challenge = None
                return
            return

        if self.back_rect.collidepoint(x, y):
            self.mgr.go_title()
            return
        if self.codex_rect.collidepoint(x, y):
            self.mgr.sound.play("coin")
            self.mgr.go_codex(return_to="map")
            return
        if self.settings_rect.collidepoint(x, y):
            self.mgr.sound.play("coin")
            self.settings.show()
            return
        if self.sound_rect.collidepoint(x, y):
            self.mgr.toggle_sound()
            return

        # Biome quick-jump tabs
        for i, tab in enumerate(self.biome_tabs):
            if tab.collidepoint(x, y):
                target_y = max(0, self.BIOME_BANDS[i][3] - 60)
                self.scroll_y = max(0.0, min(float(self.MAX_SCROLL), float(target_y)))
                self.mgr.sound.play("coin")
                return

        unlocked = int(self.mgr.progress["unlocked"])
        wy = y + self.scroll_y
        for idx, (fx, fy) in enumerate(self.FLAG_COORDS, start=1):
            if math.hypot(x - fx, wy - fy) <= 28:
                if idx <= unlocked:
                    self.selected_lv = idx
                    self.selected_challenge = None
                    ld = str(self.mgr.progress.get("last_diff", "medium"))
                    self.selected_diff = ld if ld in DIFFICULTIES else "medium"
                    self.mgr.sound.play("coin")
                return

    def update(self, dt: float) -> None:
        self.t += dt
        self.settings.update(dt)
        self.mgr.sound.update_music(False, biome=0)

    def draw(self, canvas: pygame.Surface) -> None:
        sy_off = int(round(self.scroll_y))

        # Blit cached illustrated world map
        canvas.blit(self._map_bg, (0, 0), area=pygame.Rect(0, sy_off, CANVAS_W, CANVAS_H))

        # Region banner pills
        for b_idx, label, _, y0, _, _, _, lcol in self.BIOME_BANDS:
            ly = y0 - sy_off + 12
            if -30 < ly < CANVAS_H:
                lbl = self.font_sm.render(label, True, lcol)
                lx = 18 if b_idx % 2 == 1 else CANVAS_W - lbl.get_width() - 32
                pill = pygame.Rect(lx - 8, ly - 3, lbl.get_width() + 16, lbl.get_height() + 6)
                pygame.draw.rect(canvas, (30, 22, 36) if b_idx >= 2 else (248, 236, 206), pill, border_radius=8)
                pygame.draw.rect(canvas, INK, pill, 2, border_radius=8)
                canvas.blit(lbl, (lx, ly))

        # Subtle animated twinkling fireflies / lantern sparks
        for i in range(20):
            wx = (i * 83 + 31) % (CANVAS_W - 40) + 20
            wy = (i * 97 + 110) % (self.MAP_H - 120) + 60
            sy = wy - sy_off
            if 50 < sy < CANVAS_H - 50 and int(self.t * 3 + i) % 3 != 0:
                pygame.draw.circle(canvas, YELLOW if wy > 1400 else (TURQUOISE if wy > 960 else SUGAR_WHITE), (wx, int(sy)), 2)

        unlocked = int(self.mgr.progress["unlocked"])
        stars_map = self.mgr.progress["stars"]
        total_stars = self.mgr.total_stars()
        frame = int(self.t * 4.0) % 2

        # Draw 24 Flags + Stars
        for idx, (fx, fy_world) in enumerate(self.FLAG_COORDS, start=1):
            fy = fy_world - sy_off
            if fy < -40 or fy > CANVAS_H + 40:
                continue
            lv = LEVELS[idx - 1]
            earned = int(stars_map.get(str(idx), 0))
            is_unlocked = idx <= unlocked
            best_diff = self.mgr.best_difficulty_for(idx) if is_unlocked else None
            is_boss = "boss" in lv

            if not is_unlocked:
                fkey = "icon_flag_locked"
                circle_bg = (135, 126, 120)
                outer_ring = None
            elif best_diff == "hard":
                fkey = "icon_flag_hard"
                circle_bg = DIFFICULTIES["hard"]["badge_bg"]
                outer_ring = (GOLD_COL, MAGENTA)
            elif best_diff == "medium":
                fkey = "icon_flag_medium"
                circle_bg = DIFFICULTIES["medium"]["badge_bg"]
                outer_ring = (MARIGOLD, INK)
            elif best_diff == "easy":
                fkey = "icon_flag_done"
                circle_bg = DIFFICULTIES["easy"]["badge_bg"]
                outer_ring = (TEAL, INK)
            else:
                fkey = "icon_flag_boss" if is_boss else ("icon_flag_desert" if lv["biome"] == 1 else "icon_flag_night")
                circle_bg = SUGAR_WHITE
                outer_ring = None

            if idx == unlocked:
                ring_r = int(26 + 3 * math.sin(self.t * 5.0))
                pygame.draw.circle(canvas, MARIGOLD, (fx, fy), ring_r, 3)

            if outer_ring is not None:
                pygame.draw.circle(canvas, outer_ring[0], (fx, fy), 23, 3)
                pygame.draw.circle(canvas, circle_bg, (fx, fy), 20)
                pygame.draw.circle(canvas, outer_ring[1], (fx, fy), 20, 2)
            else:
                pygame.draw.circle(canvas, circle_bg, (fx, fy), 20)
                pygame.draw.circle(canvas, INK, (fx, fy), 20, 2)
            canvas.blit(self.sprites.get(fkey, frame, 30, 30), (fx - 15, fy - 22))

            num_s = self.font_sm.render(str(idx), True, INK if lv["biome"] == 1 or is_unlocked else SUGAR_WHITE)
            blit_text_centered(canvas, num_s, fx, fy + 11)

            cleared_ch = self.mgr.cleared_challenges_for(idx)
            for si in range(5):
                sx = fx - 20 + si * 10
                sy = fy + 29
                if si < 3:
                    col = GOLD_COL if si < earned else (112, 98, 86)
                elif si == 3:
                    col = TURQUOISE if "heroic" in cleared_ch else (74, 96, 100)
                else:
                    col = MAGENTA if "iron" in cleared_ch else (102, 72, 92)
                draw_star_poly(canvas, col, sx, sy, 5.0, 2.3, border=INK)

        # Parchment border frame
        pygame.draw.rect(canvas, MARIGOLD, (6, 6, CANVAS_W - 12, CANVAS_H - 12), 4, border_radius=14)
        pygame.draw.rect(canvas, INK, (6, 6, CANVAS_W - 12, CANVAS_H - 12), 2, border_radius=14)

        # Top bar (Back, Title, Codex, Stars count, Settings, Sound)
        pygame.draw.rect(canvas, (34, 24, 38), (8, 8, CANVAS_W - 16, 46), border_radius=10)
        pygame.draw.rect(canvas, SUGAR_WHITE, self.back_rect, border_radius=8)
        pygame.draw.rect(canvas, INK, self.back_rect, 2, border_radius=8)
        bt = get_font(11).render("< TITLE", True, INK)
        blit_text_centered(canvas, bt, self.back_rect.centerx, self.back_rect.centery)

        title = render_fit("OASIS CAMPAIGN", SUGAR_WHITE, 158, 17, 12)
        canvas.blit(title, (84, 17))

        pygame.draw.rect(canvas, PURPLE, self.codex_rect, border_radius=8)
        pygame.draw.rect(canvas, INK, self.codex_rect, 2, border_radius=8)
        ct = get_font(11).render("CODEX", True, SUGAR_WHITE)
        blit_text_centered(canvas, ct, self.codex_rect.centerx, self.codex_rect.centery)

        draw_star_poly(canvas, GOLD_COL, 336, 29, 9, 4.2, border=INK)
        st_lbl = self.font_sm.render(f"{total_stars}/{MAX_TOTAL_STARS}", True, SUGAR_WHITE)
        blit_text_centered(canvas, st_lbl, 386, 29)

        pygame.draw.rect(canvas, SUGAR_WHITE, self.settings_rect, border_radius=8)
        pygame.draw.rect(canvas, INK, self.settings_rect, 2, border_radius=8)
        _draw_gear_icon(canvas, self.settings_rect.centerx, self.settings_rect.centery, 9.5, INK)

        pygame.draw.rect(canvas, SUGAR_WHITE, self.sound_rect, border_radius=8)
        pygame.draw.rect(canvas, INK, self.sound_rect, 2, border_radius=8)
        skey = "icon_sound_on" if self.mgr.progress["sound"] else "icon_sound_off"
        canvas.blit(self.sprites.get(skey, 0, 24, 24), (self.sound_rect.x + 7, self.sound_rect.y + 7))

        # Bottom Biome Quick-Jump Bar
        mid_y = sy_off + CANVAS_H // 2
        active_b = 0
        for bi, (_, _, _, y0, y1, _, _, _) in enumerate(self.BIOME_BANDS):
            if y0 <= mid_y < y1:
                active_b = bi
                break
        for bi, tab in enumerate(self.biome_tabs):
            bg = MARIGOLD if bi == active_b else (46, 36, 56)
            fg = INK if bi == active_b else SUGAR_WHITE
            pygame.draw.rect(canvas, bg, tab, border_radius=8)
            pygame.draw.rect(canvas, INK, tab, 2, border_radius=8)
            draw_text_center(canvas, self.BIOME_BANDS[bi][2], fg, tab.centerx, tab.centery, tab.w - 8, 13, 10)

        # Right-edge scrollbar indicator
        track_h = CANVAS_H - 128
        thumb_h = max(44, int(track_h * (CANVAS_H / self.MAP_H)))
        thumb_y = 64 + int((self.scroll_y / max(1, self.MAX_SCROLL)) * (track_h - thumb_h))
        pygame.draw.rect(canvas, (30, 22, 36), (CANVAS_W - 14, 64, 6, track_h), border_radius=3)
        pygame.draw.rect(canvas, MARIGOLD, (CANVAS_W - 14, thumb_y, 6, thumb_h), border_radius=3)

        # Level Preview Card Modal
        if self.selected_lv is not None:
            dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
            dim.fill((20, 14, 26, 155))
            canvas.blit(dim, (0, 0))

            lv = LEVELS[self.selected_lv - 1]
            earned = int(stars_map.get(str(self.selected_lv), 0))
            cleared_ch = self.mgr.cleared_challenges_for(self.selected_lv)
            chal_unlocked = self.mgr.challenges_unlocked_for(self.selected_lv)
            best_diff = self.mgr.best_difficulty_for(self.selected_lv)
            active_ch = self.selected_challenge if chal_unlocked else None
            ch_cfg = challenge_config(self.selected_lv, active_ch) if active_ch else None
            dcfg = DIFFICULTIES[self.selected_diff]
            border_col = ch_cfg["color"] if ch_cfg else dcfg["color"]
            pygame.draw.rect(canvas, SUGAR_WHITE, self.card_rect, border_radius=18)
            pygame.draw.rect(canvas, border_col, self.card_rect, 4, border_radius=18)
            pygame.draw.rect(canvas, INK, self.card_rect, 2, border_radius=18)

            draw_text_center(canvas, f"Level {lv['id']}: {lv['name']}", INK, CANVAS_W // 2, self.card_rect.y + 32, self.card_rect.w - 28, 20, 14)

            bname = BIOME_PALETTES[lv["biome"]]["name"]
            draw_text_center(canvas, f"{bname}  -  {len(lv['waves'])} Waves", MAGENTA if "boss" in lv else INK_SOFT, CANVAS_W // 2, self.card_rect.y + 62, self.card_rect.w - 28, 14, 11)

            if "boss" in lv:
                draw_text_center(canvas, f"BOSS: {BOSSES[lv['boss']]['name']}", DANGER, CANVAS_W // 2, self.card_rect.y + 88, self.card_rect.w - 28, 13, 10)

            for si in range(5):
                sx = CANVAS_W // 2 - 64 + si * 32
                sy = self.card_rect.y + 128
                if si < 3:
                    scol = GOLD_COL if si < earned else (188, 174, 152)
                elif si == 3:
                    scol = TURQUOISE if "heroic" in cleared_ch else (170, 186, 188)
                else:
                    scol = MAGENTA if "iron" in cleared_ch else (196, 170, 184)
                draw_star_poly(canvas, scol, sx, sy, 13.5, 6.2, border=INK)

            total_lv = earned + len(cleared_ch)
            if best_diff is not None:
                best_txt = f"Best: {DIFFICULTIES[best_diff]['label']}  |  {total_lv}/5 Stars ({earned}/3 + {len(cleared_ch)}/2)"
            else:
                best_txt = "Campaign (Stars 1-3)  |  Challenges (Stars 4-5)"
            draw_text_center(canvas, best_txt, INK_SOFT, CANVAS_W // 2, self.card_rect.y + 168, self.card_rect.w - 28, 12, 9)

            if ch_cfg:
                start_g = int(round(int(lv["start_gold"]) * float(ch_cfg["gold_mult"])))
                meta_txt = f"Start Gold: {start_g}g  |  1 Life  |  {1 if ch_cfg['waves_mode'] == 'single' else 3} Wave(s)"
            else:
                start_g = int(round(int(lv["start_gold"]) * float(dcfg["gold_mult"])))
                meta_txt = f"Start Gold: {start_g}g  |  Paths: {len(lv['paths'])}"
            draw_text_center(canvas, meta_txt, INK, CANVAS_W // 2, self.card_rect.y + 192, self.card_rect.w - 28, 12, 10)

            # Campaign difficulty buttons (Stars 1..3)
            for dk in DIFFICULTY_ORDER:
                dc = DIFFICULTIES[dk]
                dr = self.diff_btns[dk]
                active = (active_ch is None and dk == self.selected_diff)
                fill = dc["color"] if active else (228, 218, 202)
                fg = SUGAR_WHITE if (active and dk != "medium") else INK
                pygame.draw.rect(canvas, fill, dr, border_radius=10)
                pygame.draw.rect(canvas, GOLD_COL if active else INK, dr, 3 if active else 2, border_radius=10)
                if active:
                    pygame.draw.rect(canvas, INK, dr, 1, border_radius=10)
                lbl_s = self.font_sm.render(dc["label"], True, fg)
                blit_text_centered(canvas, lbl_s, dr.centerx, dr.y + 14)
                ms = int(dc["max_stars"])
                sgap = 12
                sx0 = dr.centerx - (sgap * (ms - 1)) // 2
                for si in range(ms):
                    draw_star_poly(canvas, GOLD_COL, sx0 + si * sgap, dr.y + 32, 5.2, 2.4, border=INK)

            # Challenge buttons (Stars 4 & 5 — unlocked by beating Hard!)
            draw_text_center(
                canvas,
                "Challenges (beat HARD to unlock):" if not chal_unlocked else "Challenges (Stars 4 & 5):",
                INK_SOFT if not chal_unlocked else PURPLE,
                CANVAS_W // 2,
                self.card_rect.y + 273,
                self.card_rect.w - 28,
                11,
                9,
            )
            for ck in CHALLENGE_ORDER:
                cc = challenge_config(self.selected_lv, ck)
                cr = self.challenge_btns[ck]
                cleared = ck in cleared_ch
                active = (active_ch == ck)
                if not chal_unlocked:
                    fill = (210, 202, 194)
                    fg = INK_SOFT
                elif active:
                    fill = cc["color"]
                    fg = INK if ck == "heroic" else SUGAR_WHITE
                else:
                    fill = (232, 224, 214)
                    fg = INK
                pygame.draw.rect(canvas, fill, cr, border_radius=10)
                pygame.draw.rect(canvas, GOLD_COL if active else (cc["color"] if cleared else INK), cr, 3 if (active or cleared) else 2, border_radius=10)
                if not chal_unlocked:
                    canvas.blit(self.sprites.get("icon_lock", 0, 20, 20), (cr.x + 12, cr.centery - 10))
                    cs = self.font_sm.render(cc["label"], True, fg)
                    blit_text_centered(canvas, cs, cr.centerx + 10, cr.centery)
                else:
                    star_col = cc["color"] if (cleared and not active) else GOLD_COL
                    draw_star_poly(canvas, star_col, cr.x + 20, cr.centery, 7.5, 3.4, border=INK)
                    cs = self.font_sm.render(cc["label"], True, fg)
                    blit_text_centered(canvas, cs, cr.centerx + 8, cr.y + 16)
                    ns = get_font(10).render(cc["name"], True, fg)
                    blit_text_centered(canvas, ns, cr.centerx + 8, cr.y + 34)

            if ch_cfg:
                draw_text_center(canvas, f"{ch_cfg['label']}: {ch_cfg['name']}", ch_cfg["color"] if ch_cfg["key"] == "iron" else TEAL, CANVAS_W // 2, self.card_rect.y + 356, self.card_rect.w - 30, 13, 10)
                draw_text_center(canvas, ch_cfg["summary"], INK_SOFT, CANVAS_W // 2, self.card_rect.y + 378, self.card_rect.w - 30, 12, 9)
            else:
                draw_text_center(canvas, dcfg["desc"], INK_SOFT, CANVAS_W // 2, self.card_rect.y + 366, self.card_rect.w - 30, 12, 10)

            pygame.draw.rect(canvas, ch_cfg["color"] if (ch_cfg and active_ch == "iron") else TEAL, self.play_btn_rect, border_radius=12)
            pygame.draw.rect(canvas, INK, self.play_btn_rect, 3, border_radius=12)
            pt_txt = f"START {ch_cfg['label']}" if ch_cfg else "BATTLE!"
            pt = self.font_h.render(pt_txt, True, SUGAR_WHITE)
            blit_text_centered(canvas, pt, self.play_btn_rect.centerx, self.play_btn_rect.centery)

        self.settings.draw(canvas)


class BattleScene:
    def __init__(self, manager, level_index: int, difficulty: str = "medium", challenge: str | None = None) -> None:
        self.mgr = manager
        self.sprites: SpriteBank = manager.sprites
        self.level_index = level_index
        self.challenge = challenge if challenge in CHALLENGE_ORDER else None
        self.difficulty = "hard" if self.challenge else (difficulty if difficulty in DIFFICULTIES else "medium")
        self.next_diff = self.difficulty
        self.level_def = LEVELS[level_index - 1]
        self.battle = Battle(self.level_def, level_index, seed=level_index * 101 + 7, difficulty=self.difficulty, challenge=self.challenge)
        self.renderer = BattleRenderer(self.sprites)
        self.renderer.reset_for_level(self.battle)

        self.font_hud = pygame.font.SysFont(FONT_FAMILIES, 16, bold=True)
        self.font_md = pygame.font.SysFont(FONT_FAMILIES, 14, bold=True)
        self.font_sm = pygame.font.SysFont(FONT_FAMILIES, 12, bold=True)
        self.font_xs = pygame.font.SysFont(FONT_FAMILIES, 11, bold=True)
        self.font_big = pygame.font.SysFont(FONT_FAMILIES, 26, bold=True)

        self.speed_mult = 1
        self.paused = False
        self.intro_open = True
        self.victory_timer = 0.0
        self._prev_lives = self.battle.max_lives
        self._tense_timer = 0.0
        self._last_seen_e = 0
        self._last_seen_b = 0
        self.settings = SettingsOverlay(manager)

        # Radial menu & Two-Tap Kingdom Rush confirmation state
        self.radial_spot: Optional[int] = None
        self.radial_center: tuple[float, float] = (0.0, 0.0)
        self.radial_options: list[RadialOption] = []
        self.primed_idx: Optional[int] = None

        # Active targeting modes & bottom panel state
        self.rally_spot: Optional[int] = None
        self.armed_power: Optional[str] = None
        self.wave_preview_open: bool = False
        self.wave_preview_path: Optional[int] = None
        self.panel_title: str = self.level_def["name"]
        self.panel_desc: str = "Tap a stone build pad to place a tower, or tap the skull to start Wave 1."

        # Fixed HUD rects
        self.calendar_hud_rect = pygame.Rect(262, 8, 82, 36)
        self.btn_auto = pygame.Rect(352, 8, 58, 36)
        self.btn_speed = pygame.Rect(418, 8, 48, 36)
        self.btn_pause = pygame.Rect(474, 8, 56, 36)
        self.btn_militia = pygame.Rect(14, BOTTOM_Y + 14, 64, 92)
        self.btn_meteor = pygame.Rect(88, BOTTOM_Y + 14, 64, 92)
        self.panel_rect = pygame.Rect(162, BOTTOM_Y + 10, CANVAS_W - 174, 100)

        # Pause & Result overlay buttons
        self.pause_box = pygame.Rect(86, 208, 368, 496)
        pb_x, pb_w = self.pause_box.x + 34, self.pause_box.w - 68
        self.pause_btns = {
            "resume": pygame.Rect(pb_x, self.pause_box.y + 74, pb_w, 44),
            "restart": pygame.Rect(pb_x, self.pause_box.y + 128, pb_w, 44),
            "auto": pygame.Rect(pb_x, self.pause_box.y + 266, pb_w, 42),
            "settings": pygame.Rect(pb_x, self.pause_box.y + 318, pb_w, 42),
            "map": pygame.Rect(pb_x, self.pause_box.y + 370, pb_w, 44),
        }
        pd_w, pd_gap = 92, 12
        pd_x0 = self.pause_box.centerx - (pd_w * 3 + pd_gap * 2) // 2
        self.pause_diff_btns = {
            dk: pygame.Rect(pd_x0 + i * (pd_w + pd_gap), self.pause_box.y + 208, pd_w, 40)
            for i, dk in enumerate(DIFFICULTY_ORDER)
        }
        self.win_box = pygame.Rect(58, 250, CANVAS_W - 116, 396)
        wbtn_w, wgap = 118, 12
        wx0 = CANVAS_W // 2 - (wbtn_w * 3 + wgap * 2) // 2
        self.win_diff_btns = {
            dk: pygame.Rect(wx0 + i * (wbtn_w + wgap), self.win_box.y + 240, wbtn_w, 38)
            for i, dk in enumerate(DIFFICULTY_ORDER)
        }
        self.win_next_btn = pygame.Rect(self.win_box.x + 22, self.win_box.bottom - 68, 214, 48)
        self.win_map_btn = pygame.Rect(self.win_box.right - 166, self.win_box.bottom - 68, 144, 48)
        self.win_btn = self.win_next_btn
        self.lose_retry = pygame.Rect(80, 535, 175, 48)
        self.lose_map = pygame.Rect(285, 535, 175, 48)

        # New enemies unlocked at this level for intro card
        self.intro_enemies = [
            (k, d) for k, d in ENEMIES.items() if int(d["unlock"]) == level_index
        ]
        self.intro_boss = BOSSES.get(self.level_def["boss"]) if "boss" in self.level_def else None
        self.intro_unlocks = new_unlock_notes_for(level_index)

    def _close_radial(self) -> None:
        self.radial_spot = None
        self.radial_options = []
        self.primed_idx = None

    def _active_aztec_calendar(self) -> Optional[dict]:
        for h in self.battle.hazards:
            if h["kind"] == "aztec_calendar":
                return h
        return None

    def _show_calendar_info(self, cal: dict) -> None:
        ph = str(cal["phase"])
        rem = max(1, int(math.ceil(float(cal.get("timer", 0.0)))))
        info = {
            "sun": ("Aztec Calendar: Sun Phase", f"All towers fire 20% faster ({rem}s left)."),
            "obsidian": ("Aztec Calendar: Obsidian Phase", f"All enemies move 20% slower ({rem}s left)."),
            "jade": ("Aztec Calendar: Jade Phase", f"All towers deal +20% damage ({rem}s left)."),
        }
        self.panel_title, self.panel_desc = info.get(ph, ("Aztec Calendar", "Cycles Sun, Obsidian, and Jade bonuses."))

    def _open_radial_for(self, spot_idx: int) -> None:
        sc, sr = self.battle.spots[spot_idx]
        px, py = tile_to_px(sc + 0.5, sr + 0.5)
        cx, cy = px, py
        self.radial_spot = spot_idx
        self.radial_center = (cx, cy)
        self.primed_idx = None
        self.wave_preview_open = False
        self.wave_preview_path = None
        self.armed_power = None
        self.rally_spot = None

        opts: list[RadialOption] = []
        t = self.battle.towers.get(spot_idx)

        if t is None:
            # 4 empty spot buttons on N / E / S / W
            dirs = [(0, -RADIAL_RADIUS), (RADIAL_RADIUS, 0), (0, RADIAL_RADIUS), (-RADIAL_RADIUS, 0)]
            for ttype, (dx, dy) in zip(TOWER_ORDER, dirs):
                tdef = TOWERS[ttype]
                t1 = tdef["tiers"][1]
                cost = int(t1["cost"])
                banned = ttype in self.battle.banned_towers
                opts.append(RadialOption(
                    action="build",
                    param=ttype,
                    cx=cx + dx,
                    cy=cy + dy,
                    icon_key=f"icon_tw_{ttype}",
                    cost_text="BAN" if banned else f"{cost}g",
                    affordable=(not banned and self.battle.gold >= cost),
                    locked=banned,
                    title=f"{tdef['name']} [Banned]" if banned else f"{tdef['name']} ({cost}g)",
                    desc="Banned in this challenge." if banned else f"{tdef['role']}. {t1['desc']}",
                    preview_range=float(t1["range"]),
                ))
            self.panel_title = "Build Calavera Tower"
            self.panel_desc = "Tap an icon once to inspect range & stats, tap again to build."
        else:
            tdef = TOWERS[t.ttype]
            # Top buttons depend on tier/spec
            if t.spec is None and t.tier < 3:
                nxt = t.tier + 1
                ncfg = tdef["tiers"][nxt]
                cost = int(ncfg["cost"])
                ok, reason = self.battle.can_upgrade(spot_idx)
                locked = (nxt > self.battle.unlocks["max_tier"])
                opts.append(RadialOption(
                    action="upgrade",
                    param=None,
                    cx=cx,
                    cy=cy - RADIAL_RADIUS,
                    icon_key=f"icon_up_{t.ttype}",
                    cost_text="LOCK" if locked else f"{cost}g",
                    affordable=ok,
                    locked=locked,
                    title=f"Upgrade {tdef['name']} T{nxt} ({cost}g)",
                    desc=reason if locked else ncfg["desc"],
                    preview_range=float(ncfg["range"]),
                ))
            elif t.spec is None and t.tier == 3:
                # 3 Specializations on top-left, top, top-right
                spec_pos = [(0, 0)] * 3
                for idx, (skey, sdef) in enumerate(tdef["specs"].items()):
                    dx, dy = spec_pos[idx]
                    cost = int(sdef["cost"])
                    locked = skey not in self.battle.unlocks["specs"]
                    ok, reason = self.battle.can_specialize(spot_idx, skey)
                    opts.append(RadialOption(
                        action="spec",
                        param=skey,
                        cx=cx + dx,
                        cy=cy + dy,
                        icon_key=f"icon_spec_{skey}",
                        cost_text="LOCK" if locked else f"{cost}g",
                        affordable=ok,
                        locked=locked,
                        title=f"{sdef['name']} ({cost}g)" if not locked else f"{sdef['name']} [Locked]",
                        desc=reason if locked else sdef["desc"],
                        preview_range=float(sdef["range"]),
                    ))
            else:
                # Specialized tower: 2 skill buttons top-left & top-right
                sdef = tdef["specs"][t.spec]
                for si, (dx, dy) in enumerate([(0, 0), (0, 0)]):
                    sk = sdef["skills"][si]
                    rank = t.skill_ranks[si]
                    max_allowed = self.battle.unlocks["max_skill_ranks"][si]
                    cost = int(sk["cost"])
                    ok, reason = self.battle.can_buy_skill(spot_idx, si)
                    locked = (rank < 3 and (rank + 1) > max_allowed)
                    ctext = "MAX" if rank >= 3 else ("LOCK" if locked else f"{cost}g")
                    opts.append(RadialOption(
                        action="skill",
                        param=si,
                        cx=cx + dx,
                        cy=cy + dy,
                        icon_key="icon_upgrade",
                        cost_text=ctext,
                        affordable=ok,
                        locked=locked,
                        title=f"{sk['name']} (Rank {rank}/3)",
                        desc=reason if (locked and rank < 3) else sk["desc"],
                        preview_range=t.range(),
                        skill_rank=rank,
                        is_skill=True,
                    ))

            # Sell button (bottom)
            refund = int(round(t.total_spent * SELL_REFUND_RATIO))
            no_sell = self.battle.no_sell
            opts.append(RadialOption(
                action="sell",
                param=None,
                cx=cx,
                cy=cy + RADIAL_RADIUS,
                icon_key="icon_sell",
                cost_text="LOCK" if no_sell else f"+{refund}g",
                affordable=not no_sell,
                locked=no_sell,
                title="Selling Disabled" if no_sell else f"Sell Tower (+{refund}g)",
                desc="Cannot sell towers in this challenge." if no_sell else "Dismantle this tower and recover 60% of total gold spent.",
                preview_range=t.range(),
            ))

            # Rally button (left, ONLY barracks)
            if t.ttype == "barracks":
                opts.append(RadialOption(
                    action="rally",
                    param=None,
                    cx=cx - RADIAL_RADIUS,
                    cy=cy,
                    icon_key="icon_rally",
                    cost_text="Rally",
                    affordable=True,
                    locked=False,
                    title="Move Rally Point",
                    desc="Tap to relocate your blockers along the nearby path.",
                    preview_range=t.range(),
                ))

            cname = tdef["specs"][t.spec]["name"] if t.spec else f"{tdef['name']} T{t.tier}"
            self.panel_title = cname
            self.panel_desc = t.cfg()["desc"]

        self._layout_radial_options(opts, cx, cy, is_build=(t is None))
        self.radial_options = opts

    def _layout_radial_options(self, opts: list, cx: float, cy: float, is_build: bool) -> None:
        """Place radial buttons on a collision-free, on-screen ring (see ui_util.layout_radial)."""
        if not opts:
            return
        f = get_font(11)
        pill_ws = [f.size(o.cost_text)[0] + 8 for o in opts]
        top = sum(1 for o in opts if o.action not in ("sell", "rally"))
        if is_build:
            pts = layout_radial((cx, cy), len(opts), pill_ws, first_angle=-90.0)
        else:
            pts = layout_radial((cx, cy), len(opts), pill_ws, top_count=max(1, top))
        for o, (px, py) in zip(opts, pts):
            o.cx, o.cy = px, py

    def _sync_seen(self) -> None:
        if len(self.battle.seen_enemies) > self._last_seen_e or len(self.battle.seen_bosses) > self._last_seen_b:
            self._last_seen_e = len(self.battle.seen_enemies)
            self._last_seen_b = len(self.battle.seen_bosses)
            self.mgr.record_seen(self.battle.seen_enemies, self.battle.seen_bosses)

    def _toggle_power(self, pkey: str) -> None:
        self._close_radial()
        self.rally_spot = None
        self.wave_preview_open = False
        self.wave_preview_path = None
        if self.battle.no_powers:
            self.panel_title = f"{POWERS[pkey]['name']} [Disabled]"
            self.panel_desc = "Powers are disabled in this challenge."
            return
        if pkey == "meteor" and not self.battle.unlocks["meteor"]:
            self.panel_title = "Marigold Meteor [Locked]"
            self.panel_desc = "Unlocks at Level 2."
            return
        if self.armed_power == pkey:
            self.armed_power = None
        else:
            self.armed_power = pkey
            pdef = POWERS[pkey]
            self.panel_title = f"{pdef['name']} (Ready)" if self.battle.power_cds[pkey] <= 0 else f"{pdef['name']} ({self.battle.power_cds[pkey]:.0f}s)"
            self.panel_desc = f"{pdef['desc']} Tap {'a point near the path.' if pkey == 'militia' else 'anywhere on the board to strike.'}"

    def _cycle_speed(self) -> None:
        self.speed_mult = 1 if self.speed_mult >= 3 else (self.speed_mult + 1)

    def handle_drag(self, x: float, y: float) -> None:
        self.settings.handle_drag(x, y)

    def handle_release(self) -> None:
        self.settings.handle_release()

    def handle_key(self, key: int) -> None:
        if self.settings.handle_key(key):
            return
        if key == pygame.K_ESCAPE:
            if self.intro_open:
                self.intro_open = False
            elif self.battle.state in ("won", "lost"):
                self._sync_seen()
                self.mgr.go_map()
            elif self.radial_spot is not None:
                self._close_radial()
            elif self.armed_power is not None or self.rally_spot is not None or self.wave_preview_open:
                self.armed_power = None
                self.rally_spot = None
                self.wave_preview_open = False
                self.wave_preview_path = None
            else:
                self.paused = not self.paused
            return
        if key == pygame.K_SPACE:
            if not self.intro_open and self.battle.state not in ("won", "lost"):
                self.paused = not self.paused
            return
        if key == pygame.K_r:
            if not self.intro_open and self.battle.state != "won":
                self._sync_seen()
                self.mgr.start_level(self.level_index, difficulty=self.difficulty, challenge=self.challenge)
            return
        if self.intro_open or self.paused or self.battle.state in ("won", "lost"):
            return
        if key == pygame.K_1:
            self._toggle_power("militia")
        elif key == pygame.K_2:
            self._toggle_power("meteor")
        elif key == pygame.K_f:
            self._cycle_speed()

    def handle_tap(self, x: float, y: float) -> None:
        # 1. Overlays consume taps first
        if self.settings.handle_tap(x, y):
            return
        if self.intro_open:
            self.intro_open = False
            self.mgr.sound.play("coin")
            return

        if self.battle.state == "won":
            for dk, drect in self.win_diff_btns.items():
                if drect.collidepoint(x, y):
                    self.next_diff = dk
                    self.mgr.progress["last_diff"] = dk
                    save_progress(self.mgr.progress)
                    self.mgr.sound.play("coin")
                    return
            if self.win_next_btn.collidepoint(x, y):
                self._sync_seen()
                target_lv = self.level_index + 1 if self.level_index < 24 else self.level_index
                self.mgr.sound.play("guitar")
                self.mgr.start_level(target_lv, difficulty=self.next_diff)
            elif self.win_map_btn.collidepoint(x, y):
                self._sync_seen()
                self.mgr.go_map()
            return

        if self.battle.state == "lost":
            if self.lose_retry.collidepoint(x, y):
                self._sync_seen()
                self.mgr.start_level(self.level_index, difficulty=self.difficulty, challenge=self.challenge)
            elif self.lose_map.collidepoint(x, y):
                self._sync_seen()
                self.mgr.go_map()
            return

        if self.paused:
            if self.pause_btns["resume"].collidepoint(x, y):
                self.paused = False
            elif self.pause_btns["restart"].collidepoint(x, y):
                self._sync_seen()
                self.mgr.start_level(self.level_index, difficulty=self.difficulty, challenge=self.challenge)
            elif self.pause_btns["auto"].collidepoint(x, y):
                self.mgr.toggle_auto_wave()
                self.mgr.sound.play("coin")
            elif self.pause_btns["settings"].collidepoint(x, y):
                self.mgr.sound.play("coin")
                self.settings.show()
            elif self.pause_btns["map"].collidepoint(x, y):
                self._sync_seen()
                self.mgr.go_map()
            else:
                for dk, drect in self.pause_diff_btns.items():
                    if drect.collidepoint(x, y):
                        self._sync_seen()
                        self.mgr.sound.play("guitar")
                        self.mgr.start_level(self.level_index, difficulty=dk)
                        return
            return

        # 2. Top HUD buttons
        if self.btn_auto.collidepoint(x, y):
            auto_on = self.mgr.toggle_auto_wave()
            self.mgr.sound.play("coin")
            self.panel_title = f"Auto-Wave: {'ON' if auto_on else 'OFF'}"
            self.panel_desc = "Calls the next wave automatically when the board clears." if auto_on else "Tap the pulsing skull icon to call waves."
            return
        if self.btn_speed.collidepoint(x, y):
            self._cycle_speed()
            return
        if self.btn_pause.collidepoint(x, y):
            self.paused = True
            return
        cal = self._active_aztec_calendar()
        if cal is not None and self.calendar_hud_rect.collidepoint(x, y):
            self._close_radial()
            self.wave_preview_open = False
            self.wave_preview_path = None
            self._show_calendar_info(cal)
            self.mgr.sound.play("coin")
            return

        # 3. Bottom Bar Power Buttons
        if self.btn_militia.collidepoint(x, y):
            self._toggle_power("militia")
            return

        if self.btn_meteor.collidepoint(x, y):
            self._toggle_power("meteor")
            return

        # 4. Rally targeting mode
        if self.rally_spot is not None:
            if BOARD_Y <= y <= GATE_Y:
                tx, ty = px_to_tile(x, y)
                if self.battle.set_rally(self.rally_spot, (tx, ty)):
                    self.mgr.sound.play("trumpet")
                    self.panel_title = "Rally Updated"
                    self.panel_desc = "Fighters marching to new choke position."
                    self.rally_spot = None
                else:
                    self.panel_title = "Invalid Rally"
                    self.panel_desc = "Tap on the path within the teal rally circle."
            else:
                self.rally_spot = None
            return

        # 5. Power targeting mode on board
        if self.armed_power is not None:
            if BOARD_Y <= y <= GATE_Y:
                tx, ty = px_to_tile(x, y)
                ok, reason = self.battle.can_cast_power(self.armed_power, (tx, ty))
                if ok:
                    self.battle.cast_power(self.armed_power, (tx, ty))
                    self.mgr.sound.play("firework" if self.armed_power == "meteor" else "guitar")
                    self.armed_power = None
                else:
                    self.panel_title = POWERS[self.armed_power]["name"]
                    self.panel_desc = reason
            else:
                self.armed_power = None
            return

        # 6. Radial Menu Buttons (Two-Tap KR Mobile Confirm)
        if self.radial_spot is not None:
            hit = [(math.hypot(x - o.cx, y - o.cy), i) for i, o in enumerate(self.radial_options)]
            hit = [h for h in hit if h[0] <= RADIAL_BTN_R + 5]
            hit_idx = min(hit)[1] if hit else -1
            for idx, opt in enumerate(self.radial_options):
                if idx == hit_idx:
                    if self.primed_idx == idx:
                        # Second tap confirms!
                        self._execute_radial_option(opt)
                    else:
                        # First tap selects & shows description
                        self.primed_idx = idx
                        self.panel_title = opt.title
                        self.panel_desc = opt.desc
                        self.mgr.sound.play("coin")
                    return
            # Tap outside closes radial menu
            self._close_radial()
            return

        # 7. Wave Call Skull Button(s) (1st tap = preview & highlight lane, 2nd tap on same lane = call wave)
        if self.battle.can_call_wave():
            entries = self.renderer.wave_call_button_entries(self.battle)
            for pidx, wx, wy in entries:
                if math.hypot(x - wx, y - wy) <= 27:
                    if self.wave_preview_open and (self.wave_preview_path == pidx or len(entries) == 1):
                        self.wave_preview_open = False
                        self.wave_preview_path = None
                        bonus = self.battle.call_next_wave()
                        if bonus > 0:
                            self.panel_title = f"Wave {self.battle.wave_idx} Called Early!"
                            self.panel_desc = f"+{bonus}g bonus gold and faster power recharge."
                        else:
                            self.panel_title = f"Wave {self.battle.wave_idx}"
                            self.panel_desc = "Defend the ofrenda!"
                    else:
                        self.wave_preview_open = True
                        self.wave_preview_path = pidx
                        self.mgr.sound.play("coin")
                    return

        # 7b. Tap on interactive map_trap (Aztec Sun Gong / Fiesta Mortar) or Aztec Calendar dial
        if BOARD_Y <= y <= GATE_Y:
            traps = [h for h in self.battle.hazards if h["kind"] == "map_trap"]
            for tidx, h in enumerate(traps):
                tx, ty = tile_to_px(h["pos"][0], h["pos"][1])
                if math.hypot(x - tx, y - ty) <= 24:
                    if self.battle.activate_map_trap(tidx):
                        self.mgr.sound.play("bell" if h["style"] == "gong" else "firework")
                        self.panel_title = "Aztec Sun Gong!" if h["style"] == "gong" else "Fiesta Mortar!"
                        self.panel_desc = "Enemies blasted & stunned!"
                    else:
                        self.panel_title = "Recharging..."
                        self.panel_desc = f"Ready in {int(math.ceil(h['cd_left']))}s."
                    return
            if cal is not None:
                cx, cy = tile_to_px(cal["pos"][0], cal["pos"][1])
                if math.hypot(x - cx, y - cy) <= 26:
                    self.wave_preview_open = False
                    self.wave_preview_path = None
                    self._show_calendar_info(cal)
                    self.mgr.sound.play("coin")
                    return

        # 8. Tap on Spot Pad (dig buried tower, clear rubble, OR open radial menu)
        if BOARD_Y <= y <= GATE_Y:
            for idx, (sc, sr) in enumerate(self.battle.spots):
                sx, sy = tile_to_px(sc + 0.5, sr + 0.5)
                if math.hypot(x - sx, y - sy) <= 26:
                    if idx in self.battle._rubble_spots:
                        cost = self.battle._rubble_cost(idx)
                        if self.battle.clear_rubble(idx):
                            self.mgr.sound.play("build")
                            self.panel_title = "Rubble Cleared!"
                            self.panel_desc = "Build pad is now open for towers."
                        else:
                            self.panel_title = "Blocked by Rubble"
                            self.panel_desc = f"Need {cost}g to clear this build pad."
                        return
                    t = self.battle.towers.get(idx)
                    if t is not None and t.buried_layers > 0:
                        self.battle.dig_tower(idx)
                        self.mgr.sound.play("build")
                        self.panel_title = "Digging Sand Mound!"
                        self.panel_desc = f"{t.buried_layers} taps left to free this tower." if t.buried_layers > 0 else "Tower uncovered!"
                        return
                    if t is not None and (t.spooked_timer > 0.0 or t.spook_warn > 0.0):
                        self.battle.calm_tower(idx)
                        self.mgr.sound.play("coin")
                        self.panel_title = "Tower Calmed!"
                        self.panel_desc = "Spectral haunting cleared."
                        return
                    if t is not None and t.silenced_timer > 0.0:
                        self.battle.cleanse_tower(idx)
                        self.mgr.sound.play("coin")
                        self.panel_title = "Book of Names Cleansed!"
                        self.panel_desc = "Specialization skills restored."
                        return
                    self.wave_preview_open = False
                    self.wave_preview_path = None
                    self._open_radial_for(idx)
                    self.mgr.sound.play("coin")
                    return

        self.wave_preview_open = False
        self.wave_preview_path = None

    def _execute_radial_option(self, opt: RadialOption) -> None:
        assert self.radial_spot is not None
        spot = self.radial_spot
        if opt.action == "build":
            if self.battle.build(spot, str(opt.param)):
                self._close_radial()
                self.panel_title = TOWERS[str(opt.param)]["name"]
                self.panel_desc = "Tower constructed!"
            else:
                self.panel_title = opt.title
                self.panel_desc = "Not enough gold."
        elif opt.action == "upgrade":
            if self.battle.upgrade(spot):
                self._close_radial()
                self.panel_title = "Tower Upgraded!"
                self.panel_desc = opt.desc
            else:
                self.panel_title = opt.title
                self.panel_desc = opt.desc
        elif opt.action == "spec":
            if self.battle.specialize(spot, str(opt.param)):
                self._close_radial()
                self.panel_title = opt.title
                self.panel_desc = "Specialization complete!"
            else:
                self.panel_title = opt.title
                self.panel_desc = opt.desc
        elif opt.action == "skill":
            if self.battle.buy_skill(spot, int(opt.param)):
                self._open_radial_for(spot)  # refresh rank dots immediately
                self.panel_title = "Skill Upgraded!"
                self.panel_desc = opt.desc
            else:
                self.panel_title = opt.title
                self.panel_desc = opt.desc
        elif opt.action == "sell":
            if self.battle.no_sell:
                self.panel_title = "Selling Disabled"
                self.panel_desc = "Cannot sell towers in this challenge."
            else:
                refund = self.battle.sell(spot)
                self._close_radial()
                self.panel_title = "Tower Sold"
                self.panel_desc = f"Recovered +{refund}g."
        elif opt.action == "rally":
            self._close_radial()
            self.rally_spot = spot
            self.panel_title = "Move Rally Point"
            self.panel_desc = "Tap on the path inside the teal ring."

    def update(self, dt: float) -> None:
        self.settings.update(dt)
        if self.intro_open or self.paused:
            self.renderer.update_fx(dt * 0.5)
            return

        if self.battle.state in ("won", "lost"):
            self._sync_seen()
            if self.battle.state == "won":
                self.victory_timer += dt
                if self.victory_timer == dt:  # first frame of win
                    self.mgr.record_win(self.level_index, self.battle.stars(), self.battle.difficulty, challenge=self.challenge)
            self.renderer.update_fx(dt)
            return

        # Sub-step simulation at 2x / 3x so projectiles & collisions stay tight
        steps = max(1, int(self.speed_mult))
        step_dt = dt
        for _ in range(steps):
            self.battle.update(step_dt)
            if self.battle.state in ("won", "lost"):
                break
        if (
            self.mgr.progress.get("auto_wave", False)
            and self.battle.state == "running"
            and self.battle.can_call_wave()
            and self.battle.wave_spawning_done
            and len(self.battle.enemies) == 0
            and self.battle.wave_countdown > 0.0
        ):
            bonus = self.battle.call_next_wave()
            self.wave_preview_open = False
            self.wave_preview_path = None
            self.panel_title = f"Wave {self.battle.wave_idx} (Auto)"
            self.panel_desc = f"+{bonus}g early bonus gold!" if bonus > 0 else "Defend the ofrenda!"

        self._sync_seen()
        if self.battle.lives < self._prev_lives:
            self._tense_timer = 8.0
        self._prev_lives = self.battle.lives
        if self._tense_timer > 0.0:
            self._tense_timer = max(0.0, self._tense_timer - dt)
        self.renderer.ingest_sim_events(self.battle, self.mgr.sound)
        self.renderer.update_fx(dt * self.speed_mult)
        self.mgr.sound.update_music(
            self.battle.boss is not None,
            biome=int(self.level_def["biome"]),
            tense=(self._tense_timer > 0.0),
        )

        if self.battle.state == "won":
            self.victory_timer = 0.01
            self._sync_seen()
            self.mgr.record_win(self.level_index, self.battle.stars(), self.battle.difficulty, challenge=self.challenge)

    def draw(self, canvas: pygame.Surface) -> None:
        range_spot = self.radial_spot
        range_rad = None
        if self.radial_spot is not None:
            if self.primed_idx is not None and self.primed_idx < len(self.radial_options):
                range_rad = self.radial_options[self.primed_idx].preview_range
            elif self.radial_spot in self.battle.towers:
                range_rad = self.battle.towers[self.radial_spot].range()

        hl_path = self.wave_preview_path if (self.wave_preview_open and self.battle.can_call_wave()) else None
        self.renderer.draw_battle(
            canvas,
            self.battle,
            rally_preview_spot=self.rally_spot,
            range_preview_spot=range_spot,
            range_preview_radius=range_rad,
            highlight_path_idx=hl_path,
        )

        frame = int(self.renderer.anim_time * 5.0) % 2
        self.renderer.draw_wave_skull_button(canvas, self.battle, frame)

        # Draw Radial Menu if open
        if self.radial_spot is not None:
            self._draw_radial_menu(canvas, frame)

        # Top HUD & Bottom Bar
        self._draw_top_hud(canvas, frame)
        self._draw_bottom_bar(canvas, frame)

        # Overlays
        if self.intro_open:
            self._draw_intro_card(canvas, frame)
        elif self.paused:
            self._draw_pause_overlay(canvas)
        elif self.battle.state == "won":
            self._draw_victory_overlay(canvas)
        elif self.battle.state == "lost":
            self._draw_defeat_overlay(canvas)

        self.settings.draw(canvas)

    def _draw_top_hud(self, canvas: pygame.Surface, frame: int) -> None:
        pal = BIOME_PALETTES[int(self.level_def["biome"])]
        pygame.draw.rect(canvas, pal["hud_bg"], (0, 0, CANVAS_W, HUD_TOP_H))
        pygame.draw.line(canvas, MARIGOLD, (0, HUD_TOP_H - 1), (CANVAS_W, HUD_TOP_H - 1), 2)

        # Lives
        canvas.blit(self.sprites.get("icon_heart", frame, 24, 24), (8, 14))
        canvas.blit(self.font_hud.render(str(self.battle.lives), True, SUGAR_WHITE), (34, 13))

        # Gold
        canvas.blit(self.sprites.get("icon_coin", frame, 24, 24), (72, 14))
        canvas.blit(self.font_hud.render(f"{self.battle.gold}", True, GOLD_COL), (98, 13))

        # Wave X / Y
        wtxt = f"Wave {self.battle.wave_idx}/{self.battle.waves_total}"
        canvas.blit(render_fit(wtxt, TURQUOISE, 102, 15, 11), (156, 15))

        # Aztec Calendar Phase HUD Badge (tap for bonus details)
        cal = self._active_aztec_calendar()
        if cal is not None:
            ph = str(cal["phase"])
            pcol = YELLOW if ph == "sun" else (PURPLE if ph == "obsidian" else TEAL)
            lbl = "SUN" if ph == "sun" else ("OBSID" if ph == "obsidian" else "JADE")
            pygame.draw.rect(canvas, (52, 62, 56), self.calendar_hud_rect, border_radius=8)
            pygame.draw.rect(canvas, pcol, self.calendar_hud_rect, 2, border_radius=8)
            pygame.draw.circle(canvas, pcol, (self.calendar_hud_rect.x + 12, self.calendar_hud_rect.centery), 5)
            ct = self.font_xs.render(lbl, True, SUGAR_WHITE)
            blit_text_centered(canvas, ct, (self.calendar_hud_rect.x + 21 + self.calendar_hud_rect.right - 4) * 0.5, self.calendar_hud_rect.centery)

        # Auto-wave toggle
        auto_on = bool(self.mgr.progress.get("auto_wave", False))
        acol = TEAL if auto_on else (76, 66, 62)
        pygame.draw.rect(canvas, acol, self.btn_auto, border_radius=8)
        pygame.draw.rect(canvas, YELLOW if auto_on else SUGAR_WHITE, self.btn_auto, 2, border_radius=8)
        aut = self.font_xs.render("AUTO", True, SUGAR_WHITE)
        blit_text_centered(canvas, aut, self.btn_auto.centerx, self.btn_auto.centery)

        # Speed 1x / 2x / 3x
        scol = MAGENTA if self.speed_mult == 3 else (MARIGOLD if self.speed_mult == 2 else (96, 82, 74))
        sfg = INK if self.speed_mult == 2 else SUGAR_WHITE
        pygame.draw.rect(canvas, scol, self.btn_speed, border_radius=8)
        pygame.draw.rect(canvas, SUGAR_WHITE, self.btn_speed, 2, border_radius=8)
        st = self.font_md.render(f"{self.speed_mult}x", True, sfg)
        blit_text_centered(canvas, st, self.btn_speed.centerx, self.btn_speed.centery)

        # Pause
        pygame.draw.rect(canvas, (96, 82, 74), self.btn_pause, border_radius=8)
        pygame.draw.rect(canvas, SUGAR_WHITE, self.btn_pause, 2, border_radius=8)
        canvas.blit(self.sprites.get("icon_pause", 0, 24, 24), (self.btn_pause.centerx - 12, self.btn_pause.centery - 12))

    def _draw_radial_menu(self, canvas: pygame.Surface, frame: int) -> None:
        cx, cy = self.radial_center
        ring_r = int(round(math.hypot(self.radial_options[0].cx - cx, self.radial_options[0].cy - cy))) if self.radial_options else RADIAL_RADIUS
        pygame.draw.circle(canvas, (*MARIGOLD, 190), (int(cx), int(cy)), max(RADIAL_RADIUS, ring_r), 2)

        for idx, opt in enumerate(self.radial_options):
            ox, oy = int(opt.cx), int(opt.cy)
            is_primed = (self.primed_idx == idx)
            if opt.locked or not opt.affordable:
                bg = (130, 122, 118)
            elif opt.action == "sell":
                bg = (224, 188, 92)
            elif is_primed:
                bg = YELLOW
            else:
                bg = SUGAR_WHITE

            border = MARIGOLD if is_primed else INK
            pygame.draw.circle(canvas, bg, (ox, oy), RADIAL_BTN_R)
            pygame.draw.circle(canvas, border, (ox, oy), RADIAL_BTN_R, 3 if is_primed else 2)

            if opt.locked:
                canvas.blit(self.sprites.get("icon_lock", 0, 24, 24), (ox - 12, oy - 12))
            else:
                canvas.blit(self.sprites.get(opt.icon_key, frame, 26, 26), (ox - 13, oy - 13))

            # Skill rank dots (●●○)
            if opt.is_skill:
                for r_i in range(3):
                    dc = YELLOW if r_i < opt.skill_rank else (90, 82, 76)
                    pygame.draw.circle(canvas, dc, (ox - 7 + r_i * 7, oy - RADIAL_BTN_R - 4), 3)
                    pygame.draw.circle(canvas, INK, (ox - 7 + r_i * 7, oy - RADIAL_BTN_R - 4), 3, 1)

            # Price / Lock pill beneath circular button
            pcol = SUGAR_WHITE if (opt.affordable and not opt.locked) else (255, 115, 105)
            lbl = self.font_xs.render(opt.cost_text, True, pcol)
            bbox = lbl.get_bounding_rect()
            pw = max(24, (bbox.w if bbox.w > 0 else lbl.get_width()) + 10)
            pill = pygame.Rect(ox - pw // 2, oy + RADIAL_BTN_R - 2, pw, 15)
            pygame.draw.rect(canvas, INK, pill, border_radius=5)
            blit_text_centered(canvas, lbl, pill.centerx, pill.centery)

    def _draw_bottom_bar(self, canvas: pygame.Surface, frame: int) -> None:
        pal = BIOME_PALETTES[int(self.level_def["biome"])]
        pygame.draw.rect(canvas, pal["hud_bg"], (0, BOTTOM_Y, CANVAS_W, CANVAS_H - BOTTOM_Y))
        pygame.draw.line(canvas, MARIGOLD, (0, BOTTOM_Y), (CANVAS_W, BOTTOM_Y), 3)

        # 2 Power Buttons
        for pkey, rect in (("militia", self.btn_militia), ("meteor", self.btn_meteor)):
            unlocked = self.battle.unlocks[pkey] and not self.battle.no_powers
            cd = self.battle.power_cds[pkey]
            armed = (self.armed_power == pkey)
            bg = YELLOW if armed else (TEAL if pkey == "militia" else MARIGOLD)
            if not unlocked or cd > 0.0:
                bg = (96, 86, 82)
            pygame.draw.rect(canvas, bg, rect, border_radius=12)
            pygame.draw.rect(canvas, SUGAR_WHITE if armed else INK, rect, 3, border_radius=12)

            if not unlocked:
                canvas.blit(self.sprites.get("icon_lock", 0, 32, 32), (rect.centerx - 16, rect.y + 18))
                lt = self.font_xs.render("BAN" if self.battle.no_powers else "Lvl 2", True, SUGAR_WHITE)
                blit_text_centered(canvas, lt, rect.centerx, rect.bottom - 14)
            else:
                canvas.blit(self.sprites.get(f"icon_{pkey}", frame, 38, 38), (rect.centerx - 19, rect.y + 12))
                if cd > 0.0:
                    ct = self.font_md.render(f"{int(math.ceil(cd))}s", True, SUGAR_WHITE)
                    cd_rect = pygame.Rect(rect.x + 8, rect.bottom - 26, rect.w - 16, 18)
                    pygame.draw.rect(canvas, INK, cd_rect, border_radius=6)
                    blit_text_centered(canvas, ct, cd_rect.centerx, cd_rect.centery)
                else:
                    lbl = "Militia" if pkey == "militia" else "Meteor"
                    lt = self.font_xs.render(lbl, True, INK)
                    canvas.blit(lt, (rect.centerx - lt.get_width() // 2, rect.bottom - 22))

        # Unified Bottom Info / Wave Preview / Boss HP Panel
        pygame.draw.rect(canvas, pal["panel_bg"], self.panel_rect, border_radius=12)
        pygame.draw.rect(canvas, INK, self.panel_rect, 2, border_radius=12)
        tcol = pal["panel_text"]

        if self.wave_preview_open and self.battle.can_call_wave():
            counts = self.battle.preview_next_wave(self.wave_preview_path)
            bonus_g, cd_shave = self.battle.early_call_preview()
            if len(self.battle.paths) > 1 and self.wave_preview_path is not None:
                title_txt = f"Wave {self.battle.wave_idx + 1} (Lane {self.wave_preview_path + 1}) - Tap again!"
            else:
                title_txt = f"Next Wave ({self.battle.wave_idx + 1}) - Tap Skull again!"
            hdr_max_w = self.panel_rect.w - (132 if bonus_g > 0 else 24)
            hdr = render_fit(title_txt, MARIGOLD if self.level_def["biome"] >= 2 else MAGENTA, hdr_max_w, 15, 10)
            canvas.blit(hdr, (self.panel_rect.x + 12, self.panel_rect.y + 8))
            if bonus_g > 0:
                btxt = f"+{bonus_g}g | -{cd_shave:.0f}s CD"
                draw_pill(canvas, btxt, YELLOW, self.panel_rect.right - 64, self.panel_rect.y + 8, bg=INK, font_size=10, max_w=112)
            x_cur = self.panel_rect.x + 12
            y_cur = self.panel_rect.y + 38
            for ek, cnt in list(counts.items())[:5]:
                skey = f"boss_{ek}" if ek in BOSSES else ek
                canvas.blit(self.sprites.get(skey, frame, 28, 28), (x_cur, y_cur))
                ct = self.font_sm.render(f"x{cnt}", True, tcol)
                canvas.blit(ct, (x_cur + 30, y_cur + 5))
                x_cur += 68
            if bonus_g == 0 and self.battle.state == "pre":
                canvas.blit(self.font_xs.render("First wave starts immediately", True, tcol), (self.panel_rect.x + 12, self.panel_rect.bottom - 20))
            return

        # Show Boss HP & live mechanic hint when boss is active and no radial button/power is overriding
        if self.battle.boss is not None and self.radial_spot is None and self.armed_power is None:
            b = self.battle.boss
            bname = BOSSES[b.kind]["name"]
            hdr = render_fit(bname, MAGENTA if self.level_def["biome"] == 1 else YELLOW, self.panel_rect.w - 24, 16, 11)
            canvas.blit(hdr, (self.panel_rect.x + 12, self.panel_rect.y + 8))

            # HP bar
            bar = pygame.Rect(self.panel_rect.x + 12, self.panel_rect.y + 34, self.panel_rect.w - 24, 18)
            pygame.draw.rect(canvas, INK, bar, border_radius=6)
            ratio = max(0.0, min(1.0, b.hp / max(1.0, b.max_hp)))
            if ratio > 0:
                pygame.draw.rect(canvas, DANGER, (bar.x + 2, bar.y + 2, max(4, int((bar.w - 4) * ratio)), bar.h - 4), border_radius=5)
            hpt = self.font_xs.render(f"{int(max(0, b.hp))} / {int(b.max_hp)}", True, SUGAR_WHITE)
            canvas.blit(hpt, (bar.centerx - hpt.get_width() // 2, bar.y + 1))

            # Dynamic 1-line boss hint
            if b.kind == "xolo_gusano":
                if any(tw.buried_layers > 0 for tw in self.battle.towers.values()):
                    hint = "Tap buried towers 3x to dig them out!"
                elif b.buried:
                    hint = "Burrowed! Prepare for Tremor when it surfaces."
                else:
                    hint = "Surfaced! Focus fire before it burrows again."
            elif b.kind == "charro_negro":
                if self.battle.contract_spot is not None:
                    need = max(0, int(self.battle.contract_threshold - self.battle.contract_dmg))
                    hint = f"SOUL CONTRACT ({self.battle.contract_timer:.1f}s): Deal {need} more dmg!"
                elif b.phase == 2 and b.caballo_id and any(en.uid == b.caballo_id for en in self.battle.enemies):
                    hint = "Pact Shield (-70% dmg)! Shoot down the flying steed!"
                else:
                    hint = "Serenata Maldita hexes nearby towers at 25/50/75%."
            elif b.kind == "mictlantecuhtli":
                if any(tw.silenced_timer > 0.0 for tw in self.battle.towers.values()):
                    hint = "Book of Names! Tap silenced towers to cleanse skills!"
                elif b.phase == 2:
                    hint = "Mask shattered! Focus fire while exposed!"
                else:
                    hint = "Nine Rivers pulls blockers; Book of Names silences skills."
            else:
                if b.phase == 2:
                    hint = "Grand Finale! Confetti Barrage stuns blockers!"
                else:
                    hint = "Marigold Waltz heals foes; Fiesta Encore charms towers."
            canvas.blit(render_fit(hint, tcol, self.panel_rect.w - 24, 13, 10, bold=True), (self.panel_rect.x + 12, self.panel_rect.y + 62))
            return

        # Default: show primed radial option / tower info / general tip
        canvas.blit(render_fit(self.panel_title, MARIGOLD if self.level_def["biome"] >= 2 else MAGENTA, self.panel_rect.w - 24, 16, 11), (self.panel_rect.x + 12, self.panel_rect.y + 8))
        desc_rect = pygame.Rect(self.panel_rect.x + 12, self.panel_rect.y + 34, self.panel_rect.w - 24, self.panel_rect.h - 40)
        draw_wrapped(canvas, self.panel_desc, tcol, desc_rect, 13, min_size=10, line_gap=2)

    def _draw_intro_card(self, canvas: pygame.Surface, frame: int) -> None:
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((22, 16, 26, 175))
        canvas.blit(dim, (0, 0))

        card = pygame.Rect(42, 170, CANVAS_W - 84, 590)
        pygame.draw.rect(canvas, SUGAR_WHITE, card, border_radius=18)
        pygame.draw.rect(canvas, MARIGOLD, card, 4, border_radius=18)
        pygame.draw.rect(canvas, INK, card, 2, border_radius=18)

        draw_text_center(canvas, f"Level {self.level_index}: {self.level_def['name']}", INK, CANVAS_W // 2, card.y + 34, card.w - 32, 22, 14)
        ch_cfg = self.battle.challenge_cfg
        if ch_cfg is not None:
            draw_text_center(canvas, f"{ch_cfg['label']}: {ch_cfg['name']}  -  Star {4 if ch_cfg['key'] == 'heroic' else 5}", ch_cfg["color"] if ch_cfg["key"] == "iron" else TEAL, CANVAS_W // 2, card.y + 66, card.w - 32, 14, 10)
        else:
            dcfg = DIFFICULTIES[self.difficulty]
            draw_text_center(canvas, f"{BIOME_PALETTES[self.level_def['biome']]['name']}  -  {len(self.level_def['waves'])} Waves  -  {dcfg['label']} ({dcfg['max_stars']} Stars)", dcfg["color"] if self.difficulty != "medium" else MARIGOLD, CANVAS_W // 2, card.y + 66, card.w - 32, 14, 10)

        y = card.y + 92
        if ch_cfg is not None:
            banner = pygame.Rect(card.x + 22, y, card.w - 44, 48)
            pygame.draw.rect(canvas, (238, 228, 244) if ch_cfg["key"] == "iron" else (218, 244, 242), banner, border_radius=10)
            pygame.draw.rect(canvas, ch_cfg["color"], banner, 2, border_radius=10)
            draw_text_center(canvas, "CHALLENGE RULES:", ch_cfg["color"] if ch_cfg["key"] == "iron" else TEAL, banner.centerx, banner.y + 15, banner.w - 16, 12, 10)
            draw_text_center(canvas, ch_cfg["summary"], INK, banner.centerx, banner.y + 34, banner.w - 16, 11, 9)
            y += 60
        if self.intro_unlocks:
            uh = self.font_md.render("NEW UNLOCKS:", True, TEAL)
            canvas.blit(uh, (card.x + 24, y))
            y += 24
            for note in self.intro_unlocks:
                y = draw_wrapped(canvas, f"- {note}", INK, pygame.Rect(card.x + 28, y, card.w - 52, 42), 13, min_size=10, line_gap=2) + 2
            y += 8

        if self.intro_enemies or self.intro_boss:
            eh = self.font_md.render("NEW THREATS:", True, DANGER)
            canvas.blit(eh, (card.x + 24, y))
            y += 26
            for ek, edef in self.intro_enemies[:4]:
                canvas.blit(self.sprites.get(ek, frame, 34, 34), (card.x + 24, y - 4))
                canvas.blit(render_fit(edef["name"], INK, card.w - 86, 13, 10), (card.x + 66, y - 2))
                y = draw_wrapped(canvas, edef["desc"], INK_SOFT, pygame.Rect(card.x + 66, y + 15, card.w - 86, 32), 11, min_size=9, line_gap=1) + 8
            if self.intro_boss:
                bk = self.level_def["boss"]
                canvas.blit(self.sprites.get(f"boss_{bk}", frame, 44, 44), (card.x + 20, y - 4))
                canvas.blit(render_fit(self.intro_boss["name"], DANGER, card.w - 90, 13, 10), (card.x + 70, y))
                draw_wrapped(canvas, self.intro_boss["desc"], INK_SOFT, pygame.Rect(card.x + 70, y + 17, card.w - 90, 36), 11, min_size=9, line_gap=1)

        tip = self.font_md.render("TAP ANYWHERE TO BEGIN", True, TEAL)
        canvas.blit(tip, (CANVAS_W // 2 - tip.get_width() // 2, card.bottom - 40))

    def _draw_pause_overlay(self, canvas: pygame.Surface) -> None:
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((20, 14, 24, 175))
        canvas.blit(dim, (0, 0))
        box = self.pause_box
        pygame.draw.rect(canvas, SUGAR_WHITE, box, border_radius=18)
        pygame.draw.rect(canvas, MARIGOLD, box, 4, border_radius=18)
        pygame.draw.rect(canvas, INK, box, 2, border_radius=18)
        h = self.font_big.render("PAUSED", True, INK)
        blit_text_centered(canvas, h, box.centerx, box.y + 38)

        auto_on = bool(self.mgr.progress.get("auto_wave", False))
        labels = {
            "resume": ("RESUME", TEAL, SUGAR_WHITE),
            "restart": ("RESTART", MARIGOLD, INK),
            "auto": (f"AUTO-WAVE: {'ON' if auto_on else 'OFF'}", TEAL if auto_on else (164, 152, 138), SUGAR_WHITE if auto_on else INK),
            "settings": ("SETTINGS (AUDIO / RESET)", (118, 98, 128), SUGAR_WHITE),
            "map": ("WORLD MAP", PURPLE, SUGAR_WHITE),
        }
        for k, rect in self.pause_btns.items():
            txt, col, fg = labels[k]
            pygame.draw.rect(canvas, col, rect, border_radius=10)
            pygame.draw.rect(canvas, INK, rect, 2, border_radius=10)
            ts = self.font_md.render(txt, True, fg)
            blit_text_centered(canvas, ts, rect.centerx, rect.centery)

        # Quick difficulty switcher row
        draw_text_center(canvas, "Switch Difficulty & Restart:", INK_SOFT, box.centerx, box.y + 191, box.w - 40, 12, 10)
        for dk in DIFFICULTY_ORDER:
            dc = DIFFICULTIES[dk]
            dr = self.pause_diff_btns[dk]
            active = (dk == self.difficulty)
            fill = dc["color"] if active else (228, 218, 202)
            fg = SUGAR_WHITE if (active and dk != "medium") else INK
            pygame.draw.rect(canvas, fill, dr, border_radius=9)
            pygame.draw.rect(canvas, GOLD_COL if active else INK, dr, 3 if active else 2, border_radius=9)
            if active:
                pygame.draw.rect(canvas, INK, dr, 1, border_radius=9)
            ds = self.font_xs.render(dc["label"], True, fg)
            blit_text_centered(canvas, ds, dr.centerx, dr.centery)

        draw_text_center(canvas, "Space: Pause | 1/2: Powers | F: Speed | R: Retry | Esc", INK_SOFT, box.centerx, box.bottom - 38, box.w - 28, 10, 9)

    def _draw_victory_overlay(self, canvas: pygame.Surface) -> None:
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((24, 18, 12, 180))
        canvas.blit(dim, (0, 0))
        box = self.win_box
        ch_cfg = self.battle.challenge_cfg
        border_col = ch_cfg["color"] if ch_cfg else GOLD_COL
        pygame.draw.rect(canvas, SUGAR_WHITE, box, border_radius=20)
        pygame.draw.rect(canvas, border_col, box, 4, border_radius=20)
        pygame.draw.rect(canvas, INK, box, 2, border_radius=20)

        if ch_cfg is not None:
            h = self.font_big.render(f"{ch_cfg['label']} CLEARED!", True, ch_cfg["color"] if ch_cfg["key"] == "iron" else TEAL)
            blit_text_centered(canvas, h, CANVAS_W // 2, box.y + 42)
            draw_star_poly(canvas, ch_cfg["color"], CANVAS_W // 2, box.y + 112, 28, 13, border=INK)
            lt = self.font_hud.render(f"{ch_cfg['name']}  |  Star {4 if ch_cfg['key'] == 'heroic' else 5} Earned!", True, INK)
            blit_text_centered(canvas, lt, CANVAS_W // 2, box.y + 174)
        else:
            h = self.font_big.render("VICTORY!", True, MARIGOLD)
            blit_text_centered(canvas, h, CANVAS_W // 2, box.y + 42)

            dcfg = DIFFICULTIES[self.battle.difficulty]
            max_stars = int(dcfg["max_stars"])
            stars = self.battle.stars()
            spacing = 64
            sx0 = CANVAS_W // 2 - (spacing * (max_stars - 1)) // 2
            for si in range(max_stars):
                appear = self.victory_timer > si * 0.20
                sx = sx0 + si * spacing
                sy = box.y + 114
                col = GOLD_COL if (si < stars and appear) else (188, 174, 154)
                draw_star_poly(canvas, col, sx, sy, 24, 11, border=INK)

            if self.battle.difficulty == "hard":
                lt_txt = f"HARD  |  Lives: {self.battle.lives}/20  |  {stars}/3 Stars  (Challenges Unlocked!)"
            else:
                lt_txt = f"{dcfg['label']}  |  Lives: {self.battle.lives}/20  |  {stars}/{max_stars} Stars"
            draw_text_center(canvas, lt_txt, INK, CANVAS_W // 2, box.y + 174, box.w - 30, 14, 10)

        next_lbl = "Next Level Difficulty:" if self.level_index < 24 else "Replay Difficulty:"
        draw_text_center(canvas, next_lbl, INK_SOFT, CANVAS_W // 2, box.y + 216, box.w - 32, 12, 10)

        for dk in DIFFICULTY_ORDER:
            dc = DIFFICULTIES[dk]
            dr = self.win_diff_btns[dk]
            active = (dk == self.next_diff)
            fill = dc["color"] if active else (228, 218, 202)
            fg = SUGAR_WHITE if (active and dk != "medium") else INK
            pygame.draw.rect(canvas, fill, dr, border_radius=9)
            pygame.draw.rect(canvas, GOLD_COL if active else INK, dr, 3 if active else 2, border_radius=9)
            if active:
                pygame.draw.rect(canvas, INK, dr, 1, border_radius=9)
            ds = self.font_sm.render(dc["label"], True, fg)
            blit_text_centered(canvas, ds, dr.centerx, dr.y + 12)
            ms = int(dc["max_stars"])
            sgap = 11
            sx0 = dr.centerx - (sgap * (ms - 1)) // 2
            for si in range(ms):
                draw_star_poly(canvas, GOLD_COL, sx0 + si * sgap, dr.y + 27, 4.6, 2.1, border=INK)

        primary_lbl = "NEXT LEVEL" if self.level_index < 24 else "REPLAY"
        pygame.draw.rect(canvas, TEAL, self.win_next_btn, border_radius=12)
        pygame.draw.rect(canvas, INK, self.win_next_btn, 3, border_radius=12)
        nt = self.font_hud.render(primary_lbl, True, SUGAR_WHITE)
        blit_text_centered(canvas, nt, self.win_next_btn.centerx, self.win_next_btn.centery)

        pygame.draw.rect(canvas, PURPLE, self.win_map_btn, border_radius=12)
        pygame.draw.rect(canvas, INK, self.win_map_btn, 3, border_radius=12)
        mt = self.font_hud.render("MAP", True, SUGAR_WHITE)
        blit_text_centered(canvas, mt, self.win_map_btn.centerx, self.win_map_btn.centery)

    def _draw_defeat_overlay(self, canvas: pygame.Surface) -> None:
        dim = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        dim.fill((28, 12, 14, 185))
        canvas.blit(dim, (0, 0))
        box = pygame.Rect(60, 320, CANVAS_W - 120, 290)
        pygame.draw.rect(canvas, SUGAR_WHITE, box, border_radius=20)
        pygame.draw.rect(canvas, DANGER, box, 4, border_radius=20)
        pygame.draw.rect(canvas, INK, box, 2, border_radius=20)

        h = self.font_big.render("OFRENDA BREACHED", True, DANGER)
        canvas.blit(h, (CANVAS_W // 2 - h.get_width() // 2, box.y + 28))
        wt = self.font_hud.render(f"Fell on Wave {self.battle.wave_idx} / {self.battle.waves_total}", True, INK)
        canvas.blit(wt, (CANVAS_W // 2 - wt.get_width() // 2, box.y + 92))

        for rect, txt, col in ((self.lose_retry, "RETRY", MARIGOLD), (self.lose_map, "MAP", PURPLE)):
            pygame.draw.rect(canvas, col, rect, border_radius=12)
            pygame.draw.rect(canvas, INK, rect, 2, border_radius=12)
            ts = self.font_hud.render(txt, True, INK if col == MARIGOLD else SUGAR_WHITE)
            canvas.blit(ts, (rect.centerx - ts.get_width() // 2, rect.centery - ts.get_height() // 2))
