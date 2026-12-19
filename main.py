"""Entry point & mobile-portrait 9:16 scaler for Calavera Bastion - Dia de los Muertos."""

from __future__ import annotations

import sys

import pygame

from art_city import CITY_ART_FNS
from art_core import SpriteBank
from art_enemies import ENEMY_ART_FNS
from art_towers import TOWER_ART_FNS
from art_world import WORLD_ART_FNS
from progress import default_progress, load_progress, save_progress, total_stars_in
from scenes import BattleScene, CodexScene, MapScene, TitleScene
from settings import CANVAS_H, CANVAS_W, CHALLENGE_ORDER, DIFFICULTIES, DIFFICULTY_RANK, FPS, MAX_CAMPAIGN_STARS, TITLE
from sound import SoundBank


class SceneManager:
    def __init__(self, screen: pygame.Surface, win_size: tuple[int, int]) -> None:
        self.screen = screen
        self.win_w, self.win_h = win_size
        self.canvas = pygame.Surface((CANVAS_W, CANVAS_H))

        all_art = {}
        all_art.update(TOWER_ART_FNS)
        all_art.update(ENEMY_ART_FNS)
        all_art.update(CITY_ART_FNS)
        all_art.update(WORLD_ART_FNS)
        self.sprites = SpriteBank(all_art)

        self.progress = load_progress()
        self.sound = SoundBank()
        self.sound.muted = not self.progress.get("sound", True)
        self.sound.set_sfx_volume(self.progress.get("sfx_vol", 1.0))
        self.sound.set_music_volume(self.progress.get("music_vol", 0.8))

        self.scene = TitleScene(self)
        self.sound.update_music(False, biome=0)

    def toggle_sound(self) -> None:
        cur = bool(self.progress.get("sound", True))
        self.progress["sound"] = not cur
        self.sound.muted = cur
        if self.sound.muted:
            self.sound.update_music(False, biome=0)
        elif not isinstance(self.scene, BattleScene):
            self.sound.update_music(False, biome=0)
        save_progress(self.progress)

    def set_sfx_volume(self, vol: float) -> None:
        v = max(0.0, min(1.0, round(float(vol), 2)))
        self.progress["sfx_vol"] = v
        if v > 0.0 and not self.progress.get("sound", True):
            self.progress["sound"] = True
            self.sound.muted = False
        self.sound.set_sfx_volume(v)
        save_progress(self.progress)

    def set_music_volume(self, vol: float) -> None:
        v = max(0.0, min(1.0, round(float(vol), 2)))
        self.progress["music_vol"] = v
        if v > 0.0 and not self.progress.get("sound", True):
            self.progress["sound"] = True
            self.sound.muted = False
        self.sound.set_music_volume(v)
        if not isinstance(self.scene, BattleScene):
            self.sound.update_music(False, biome=0)
        save_progress(self.progress)

    def toggle_auto_wave(self) -> bool:
        nxt = not bool(self.progress.get("auto_wave", False))
        self.progress["auto_wave"] = nxt
        save_progress(self.progress)
        return nxt

    def record_seen(self, enemies: set[str], bosses: set[str]) -> None:
        cur_e = set(self.progress.get("seen_enemies", []))
        cur_b = set(self.progress.get("seen_bosses", []))
        new_e = enemies - cur_e
        new_b = bosses - cur_b
        if not new_e and not new_b:
            return
        self.progress["seen_enemies"] = sorted(cur_e | new_e)
        self.progress["seen_bosses"] = sorted(cur_b | new_b)
        save_progress(self.progress)

    def reset_progress(self) -> None:
        fresh = default_progress()
        fresh["sound"] = bool(self.progress.get("sound", True))
        fresh["sfx_vol"] = float(self.progress.get("sfx_vol", 1.0))
        fresh["music_vol"] = float(self.progress.get("music_vol", 0.8))
        fresh["auto_wave"] = bool(self.progress.get("auto_wave", False))
        self.progress = fresh
        save_progress(self.progress)

    def best_difficulty_for(self, level_index: int) -> str | None:
        key = str(level_index)
        bd = self.progress.get("best_diff", {}).get(key)
        if bd in DIFFICULTY_RANK:
            return bd
        stars = int(self.progress.get("stars", {}).get(key, 0))
        if stars >= 3:
            return "hard"
        if stars == 2:
            return "medium"
        if stars >= 1:
            return "easy"
        return None

    def challenges_unlocked_for(self, level_index: int) -> bool:
        return self.best_difficulty_for(level_index) == "hard"

    def cleared_challenges_for(self, level_index: int) -> set[str]:
        raw = self.progress.get("challenges", {}).get(str(level_index), [])
        return {str(c) for c in raw if str(c) in CHALLENGE_ORDER}

    def total_stars(self) -> int:
        return total_stars_in(self.progress)

    def record_win(self, level_index: int, stars: int, difficulty: str = "hard", challenge: str | None = None) -> None:
        key = str(level_index)
        if challenge in CHALLENGE_ORDER:
            ch_map = self.progress.setdefault("challenges", {})
            cur = set(ch_map.get(key, []))
            cur.add(str(challenge))
            ch_map[key] = sorted(cur)
            save_progress(self.progress)
            return
        diff = difficulty if difficulty in DIFFICULTIES else "hard"
        capped = max(0, min(MAX_CAMPAIGN_STARS, int(stars)))
        prev = int(self.progress["stars"].get(key, 0))
        if capped > prev:
            self.progress["stars"][key] = capped
        bd_map = self.progress.setdefault("best_diff", {})
        prev_diff = bd_map.get(key)
        if DIFFICULTY_RANK[diff] > DIFFICULTY_RANK.get(prev_diff, 0):
            bd_map[key] = diff
        if level_index >= int(self.progress["unlocked"]) and level_index < 24:
            self.progress["unlocked"] = level_index + 1
        save_progress(self.progress)

    def go_title(self) -> None:
        self.sound.update_music(False, biome=0)
        self.scene = TitleScene(self)

    def go_map(self) -> None:
        self.sound.update_music(False, biome=0)
        self.scene = MapScene(self)

    def go_codex(self, return_to: str = "map") -> None:
        self.sound.update_music(False, biome=0)
        self.scene = CodexScene(self, return_to=return_to)

    def start_level(self, level_index: int, difficulty: str | None = None, challenge: str | None = None) -> None:
        if challenge in CHALLENGE_ORDER:
            self.scene = BattleScene(self, level_index, difficulty="hard", challenge=challenge)
            self.sound.update_music(False, biome=int(self.scene.level_def["biome"]))
            return
        diff = difficulty if difficulty in DIFFICULTIES else str(self.progress.get("last_diff", "medium"))
        if diff not in DIFFICULTIES:
            diff = "medium"
        if self.progress.get("last_diff") != diff:
            self.progress["last_diff"] = diff
            save_progress(self.progress)
        self.scene = BattleScene(self, level_index, difficulty=diff, challenge=None)
        self.sound.update_music(False, biome=int(self.scene.level_def["biome"]))

    def map_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        mx, my = pos
        return mx * (CANVAS_W / self.win_w), my * (CANVAS_H / self.win_h)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            lx, ly = self.map_pos(event.pos)
            self.scene.handle_tap(lx, ly)
        elif event.type == pygame.MOUSEMOTION and (event.buttons[0] & 1):
            if hasattr(self.scene, "handle_drag"):
                lx, ly = self.map_pos(event.pos)
                self.scene.handle_drag(lx, ly)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if hasattr(self.scene, "handle_release"):
                self.scene.handle_release()
        elif event.type == pygame.MOUSEWHEEL and hasattr(self.scene, "handle_scroll"):
            self.scene.handle_scroll(event.y)
        elif event.type == pygame.KEYDOWN and hasattr(self.scene, "handle_key"):
            self.scene.handle_key(event.key)

    def update(self, dt: float) -> None:
        self.scene.update(dt)

    def draw(self) -> None:
        self.scene.draw(self.canvas)
        scaled = pygame.transform.smoothscale(self.canvas, (self.win_w, self.win_h))
        self.screen.blit(scaled, (0, 0))


def compute_portrait_window_size() -> tuple[int, int]:
    info = pygame.display.Info()
    desktop_h = info.current_h if info.current_h > 0 else 960
    win_h = max(480, min(CANVAS_H, desktop_h - 120))
    win_w = round(win_h * 9 / 16)
    return win_w, win_h


def main() -> None:
    pygame.init()
    win_w, win_h = compute_portrait_window_size()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((win_w, win_h))
    clock = pygame.time.Clock()

    mgr = SceneManager(screen, (win_w, win_h))
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            else:
                mgr.handle_event(ev)
        mgr.update(dt)
        mgr.draw()
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
