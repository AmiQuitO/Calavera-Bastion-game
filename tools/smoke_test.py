"""Headless UI, SpriteBank, and boss visual smoke test generating PNG screenshots for inspection."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame

from art_city import CITY_ART_FNS
from art_enemies import ENEMY_ART_FNS
from art_towers import TOWER_ART_FNS
from art_world import WORLD_ART_FNS
from main import SceneManager, compute_portrait_window_size
from render import tile_to_px
from scenes import BattleScene, MapScene, TitleScene
from settings import CANVAS_H, CANVAS_W

OUT_DIR = Path(os.environ.get("OD2_SHOTS", str(ROOT / "tools" / "smoke_out")))
OUT_DIR.mkdir(parents=True, exist_ok=True)


def tap_canvas(mgr: SceneManager, lx: float, ly: float) -> None:
    mgr.scene.handle_tap(lx, ly)


def main() -> int:
    pygame.init()
    win_w, win_h = compute_portrait_window_size()
    screen = pygame.display.set_mode((win_w, win_h))
    mgr = SceneManager(screen, (win_w, win_h))
    mgr.progress["unlocked"] = 24
    mgr.progress["stars"] = {"1": 3, "2": 2, "3": 3, "4": 2, "5": 3, "6": 3}

    # 1. Rasterize EVERY key in SpriteBank at frames 0 and 1
    all_keys = list(TOWER_ART_FNS.keys()) + list(ENEMY_ART_FNS.keys()) + list(CITY_ART_FNS.keys()) + list(WORLD_ART_FNS.keys())
    for k in all_keys:
        if k.startswith("boss_"):
            w, h = 128, 128
        elif any(k.startswith(p) for p in ("archer_", "barracks_", "mage_", "artillery_")):
            w, h = 58, 72
        elif k in ("ofrenda_gate", "ofrenda_gate_front"):
            w, h = 140, 110
        elif k == "papel_banner":
            w, h = 128, 48
        else:
            w, h = 48, 48
        s0 = mgr.sprites.get(k, 0, w, h)
        s1 = mgr.sprites.get(k, 1, w, h)
        assert s0.get_width() > 0 and s1.get_height() > 0, f"Bad sprite size for {k}"
    print(f"SpriteBank OK: {len(all_keys)} keys rasterized at frames 0 & 1")

    # 2. Title Screen
    assert isinstance(mgr.scene, TitleScene)
    mgr.update(0.25)
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_title.png"))

    # Tap PLAY -> MapScene
    tap_canvas(mgr, mgr.scene.play_rect.centerx, mgr.scene.play_rect.centery)
    assert isinstance(mgr.scene, MapScene)
    mgr.update(0.2)
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_map.png"))

    # Jump to Biome 1 tab then Tap Flag 1 -> Preview -> BATTLE!
    tab0 = mgr.scene.biome_tabs[0]
    tap_canvas(mgr, tab0.centerx, tab0.centery)
    fx, fy = MapScene.FLAG_COORDS[0]
    tap_canvas(mgr, fx, fy - mgr.scene.scroll_y)
    assert mgr.scene.selected_lv == 1
    tap_canvas(mgr, mgr.scene.play_btn_rect.centerx, mgr.scene.play_btn_rect.centery)
    assert isinstance(mgr.scene, BattleScene)

    # Dismiss intro card
    tap_canvas(mgr, 270, 500)
    assert not mgr.scene.intro_open

    # Build Barracks on spot 1 (two-tap), move Rally, build Archer on spot 0, open Radial Menu & upgrade, sell spot 0, rebuild!
    s1x, s1y = tile_to_px(mgr.scene.battle.spots[1][0] + 0.5, mgr.scene.battle.spots[1][1] + 0.5)
    tap_canvas(mgr, s1x, s1y)  # opens radial
    assert mgr.scene.radial_spot == 1
    bar_opt = [o for o in mgr.scene.radial_options if o.param == "barracks"][0]
    tap_canvas(mgr, bar_opt.cx, bar_opt.cy)  # prime
    tap_canvas(mgr, bar_opt.cx, bar_opt.cy)  # build barracks
    assert 1 in mgr.scene.battle.towers

    # Open radial on spot 1 -> tap Rally -> tap path near spot 1
    tap_canvas(mgr, s1x, s1y)
    ral_opt = [o for o in mgr.scene.radial_options if o.action == "rally"][0]
    tap_canvas(mgr, ral_opt.cx, ral_opt.cy)
    tap_canvas(mgr, ral_opt.cx, ral_opt.cy)
    assert mgr.scene.rally_spot == 1
    _, px, py, _, _ = mgr.scene.battle.nearest_path_point(5.5, 4.5)
    rpx, rpy = tile_to_px(px, py)
    tap_canvas(mgr, rpx, rpy)
    assert mgr.scene.rally_spot is None

    # Open radial on spot 0 -> build Archer -> reopen radial & prime Upgrade -> Save L1 Radial PNG!
    s0x, s0y = tile_to_px(mgr.scene.battle.spots[0][0] + 0.5, mgr.scene.battle.spots[0][1] + 0.5)
    mgr.scene.battle.gold = max(mgr.scene.battle.gold, 600)
    tap_canvas(mgr, s0x, s0y)
    arc_opt = [o for o in mgr.scene.radial_options if o.param == "archer"][0]
    tap_canvas(mgr, arc_opt.cx, arc_opt.cy)
    tap_canvas(mgr, arc_opt.cx, arc_opt.cy)
    tap_canvas(mgr, s0x, s0y)
    upg_opt = [o for o in mgr.scene.radial_options if o.action == "upgrade"][0]
    tap_canvas(mgr, upg_opt.cx, upg_opt.cy)  # prime upgrade
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_l1_radial.png"))
    assert upg_opt.locked
    tap_canvas(mgr, upg_opt.cx, upg_opt.cy)  # locked on L1 (Tier 1 only)
    assert mgr.scene.battle.towers[0].tier == 1

    # Test Sell on spot 0
    if not mgr.scene.radial_options:
        tap_canvas(mgr, s0x, s0y)
    sell_opt = [o for o in mgr.scene.radial_options if o.action == "sell"][0]
    tap_canvas(mgr, sell_opt.cx, sell_opt.cy)
    tap_canvas(mgr, sell_opt.cx, sell_opt.cy)
    assert 0 not in mgr.scene.battle.towers

    # Rebuild Archer & call wave via Skull double-tap, run ~600 frames
    mgr.scene.battle.gold = max(mgr.scene.battle.gold, 600)
    tap_canvas(mgr, s0x, s0y)
    arc_opt = [o for o in mgr.scene.radial_options if o.param == "archer"][0]
    tap_canvas(mgr, arc_opt.cx, arc_opt.cy)
    tap_canvas(mgr, arc_opt.cx, arc_opt.cy)

    wx, wy = mgr.scene.renderer.wave_call_button_pos(mgr.scene.battle)
    tap_canvas(mgr, wx, wy)
    assert mgr.scene.wave_preview_open
    tap_canvas(mgr, wx, wy)
    assert mgr.scene.battle.wave_idx == 1

    for _ in range(600):
        mgr.update(1.0 / 30.0)
    mgr.scene.draw(mgr.canvas)
    print(f"L1 600-frame run OK: wave={mgr.scene.battle.wave_idx}, gold={mgr.scene.battle.gold}, lives={mgr.scene.battle.lives}")

    # 3. Specialized Tower + Skills screenshot (on Level 20 so all skill ranks unlocked)
    mgr.start_level(20)
    tap_canvas(mgr, 270, 500)
    b = mgr.scene.battle
    b.gold = 3000
    b.build(4, "mage")
    b.upgrade(4)
    b.upgrade(4)
    b.specialize(4, "catrina")
    b.buy_skill(4, 0)
    b.buy_skill(4, 0)
    b.buy_skill(4, 1)
    s4x, s4y = tile_to_px(b.spots[4][0] + 0.5, b.spots[4][1] + 0.5)
    tap_canvas(mgr, s4x, s4y)
    sk_opt = [o for o in mgr.scene.radial_options if o.action == "skill"][0]
    tap_canvas(mgr, sk_opt.cx, sk_opt.cy)
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_l8_spec.png"))

    # 4. Biome 2 Night Showcase (L7 with glowing candles, lantern moths, calaca_debtor, La Catrina)
    mgr.start_level(7)
    tap_canvas(mgr, 270, 500)
    b7 = mgr.scene.battle
    b7.gold = 2500
    b7.build(3, "mage")
    b7.upgrade(3)
    b7.upgrade(3)
    b7.specialize(3, "catrina")
    b7.build(4, "archer")
    b7.upgrade(4)
    b7.upgrade(4)
    b7.specialize(4, "musketeers")
    b7.build(5, "barracks")
    b7.upgrade(5)
    b7.upgrade(5)
    b7.specialize(5, "luchador")
    b7.call_next_wave()
    b7.call_next_wave()
    for _ in range(180):
        mgr.update(0.05)
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_l7_night.png"))

    # 5. L6 Boss 1 (Xolo-Gusano surfaced with buried towers!)
    mgr.start_level(6)
    tap_canvas(mgr, 270, 500)
    b6 = mgr.scene.battle
    b6.gold = 5000
    for si, (tt, sp) in b6.level_def["solutions"][0]["spots"].items():
        b6.build(si, tt)
        b6.upgrade(si)
        b6.upgrade(si)
        if sp:
            b6.specialize(si, sp)
    # Advance right to Boss wave
    b6.wave_idx = len(b6.waves) - 1
    b6.call_next_wave()
    # Run until worm surfaces & buries nearby towers
    surfaced_seen = False
    for _ in range(600):
        mgr.update(0.05)
        if b6.boss and not b6.boss.buried:
            surfaced_seen = True
            break
    assert surfaced_seen, "Expected Xolo-Gusano to surface!"
    mgr.update(0.05)
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_l6_worm.png"))

    # 6. L12 Boss 2 (El Charro Negro with Soul Contract & Serenata Hex!)
    mgr.start_level(12)
    tap_canvas(mgr, 270, 500)
    b12 = mgr.scene.battle
    b12.gold = 6000
    for si, (tt, sp) in b12.level_def["solutions"][0]["spots"].items():
        b12.build(si, tt)
        b12.upgrade(si)
        b12.upgrade(si)
        if sp:
            b12.specialize(si, sp)
    b12.wave_idx = len(b12.waves) - 1
    b12.call_next_wave()
    for _ in range(500):
        mgr.update(0.05)
        if b12.contract_spot is not None and any(tw.hex_timer > 0 for tw in b12.towers.values()):
            break
    mgr.scene.draw(mgr.canvas)
    pygame.image.save(mgr.canvas, str(OUT_DIR / "od2_l12_charro.png"))

    pygame.quit()
    print("Smoke test PASSED and saved all 7 PNG screenshots!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
