"""Pure-Python deterministic combat & Kingdom Rush mechanics simulation (no pygame import)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Optional

from data_enemies import BOSSES, ENEMIES
from data_towers import POWERS, TOWER_ORDER, TOWERS
from progress import skill_unlock_level, stars_for_lives, unlocks_for
from settings import (
    BUILD_ANIM_DURATION,
    CHALLENGE_ORDER,
    DIFFICULTIES,
    EARLY_CALL_CD_REDUCE,
    EARLY_CALL_GOLD_PER_SEC,
    GRID_COLS,
    GRID_ROWS,
    MAX_LIVES,
    PATH_SNAP_MAX,
    RALLY_RANGE,
    SELL_REFUND_RATIO,
    WAVE_COUNTDOWN,
    challenge_config,
)


def _dist_pt_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float, float]:
    """Return (distance, closest_x, closest_y) from point (px, py) to segment (ax, ay)-(bx, by)."""
    dx = bx - ax
    dy = by - ay
    len2 = dx * dx + dy * dy
    if len2 <= 1e-9:
        return math.hypot(px - ax, py - ay), ax, ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / len2))
    cx = ax + t * dx
    cy = ay + t * dy
    return math.hypot(px - cx, py - cy), cx, cy


class PolyPath:
    """Tile-space polyline for a single enemy lane."""

    def __init__(self, waypoints: list[tuple[int, int]]) -> None:
        pts: list[tuple[float, float]] = [(c + 0.5, r + 0.5) for (c, r) in waypoints]
        # Top entrance extends above board (y = -1.6)
        if waypoints[0][1] == -1:
            pts.insert(0, (waypoints[0][0] + 0.5, -1.6))
        # Exit extends down to ofrenda gate (y = 12.0)
        if waypoints[-1][1] >= GRID_ROWS:
            pts.append((waypoints[-1][0] + 0.5, 12.0))

        self.pts = pts
        self.seg_lens: list[float] = []
        self.cum_lens: list[float] = [0.0]
        total = 0.0
        for i in range(len(pts) - 1):
            l = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            self.seg_lens.append(l)
            total += l
            self.cum_lens.append(total)
        self.total_len = total

    def point_and_normal_at(self, dist: float) -> tuple[float, float, float, float]:
        if dist <= 0.0:
            x0, y0 = self.pts[0]
            x1, y1 = self.pts[1]
            l = self.seg_lens[0] or 1.0
            tx, ty = (x1 - x0) / l, (y1 - y0) / l
            return x0, y0, -ty, tx
        if dist >= self.total_len:
            x0, y0 = self.pts[-2]
            x1, y1 = self.pts[-1]
            l = self.seg_lens[-1] or 1.0
            tx, ty = (x1 - x0) / l, (y1 - y0) / l
            return x1, y1, -ty, tx
        for i, seg_l in enumerate(self.seg_lens):
            if dist <= self.cum_lens[i + 1] or i == len(self.seg_lens) - 1:
                t = (dist - self.cum_lens[i]) / (seg_l or 1.0)
                x0, y0 = self.pts[i]
                x1, y1 = self.pts[i + 1]
                tx, ty = (x1 - x0) / (seg_l or 1.0), (y1 - y0) / (seg_l or 1.0)
                return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, -ty, tx
        x, y = self.pts[-1]
        return x, y, 1.0, 0.0

    def nearest_point(self, px: float, py: float) -> tuple[float, float, float, float]:
        """Return (dist_from_pt, cx, cy, path_dist) closest to (px, py) clamped inside board."""
        best_d = 1e9
        best = (px, py, 0.0)
        for i in range(len(self.pts) - 1):
            ax, ay = self.pts[i]
            bx, by = self.pts[i + 1]
            d, cx, cy = _dist_pt_seg(px, py, ax, ay, bx, by)
            # Keep rally points reasonably inside board [0.2..9.8]
            if 0.0 <= cx <= GRID_COLS and 0.0 <= cy <= GRID_ROWS and d < best_d:
                best_d = d
                seg_prog = math.hypot(cx - ax, cy - ay)
                best = (cx, cy, self.cum_lens[i] + seg_prog)
        if best_d >= 1e8:
            d, cx, cy = _dist_pt_seg(px, py, self.pts[0][0], self.pts[0][1], self.pts[1][0], self.pts[1][1])
            return d, cx, cy, 0.0
        return best_d, best[0], best[1], best[2]


@dataclass
class TowerState:
    spot_idx: int
    col: int
    row: int
    ttype: str
    tier: int = 1
    spec: Optional[str] = None
    skill_ranks: list[int] = field(default_factory=lambda: [0, 0])
    total_spent: int = 0
    atk_cd: float = 0.0
    skill_cds: list[float] = field(default_factory=lambda: [2.0, 2.0])
    rally: tuple[float, float] = (0.0, 0.0)
    build_anim: float = 0.0
    buried_layers: int = 0
    buried_timer: float = 0.0
    hex_timer: float = 0.0
    contract_timer: float = 0.0
    # Boss 3 (Book of Names) / hazard (haunting) state
    silenced_timer: float = 0.0   # >0: specialization skills off until cleansed (Battle.cleanse_tower)
    silence_id: int = 0           # tower group id silenced by the same Book of Names cast
    spooked_timer: float = 0.0    # >0: tower is spooked (does not fire) until calmed (Battle.calm_tower)
    spook_warn: float = 0.0       # >0: haunting warning countdown before spooked

    @property
    def x(self) -> float:
        return self.col + 0.5

    @property
    def y(self) -> float:
        return self.row + 0.5

    @property
    def disabled(self) -> bool:
        return self.buried_layers > 0 or self.hex_timer > 0.0

    def cfg(self) -> dict:
        tdef = TOWERS[self.ttype]
        if self.spec:
            return tdef["specs"][self.spec]
        return tdef["tiers"][self.tier]

    def range(self) -> float:
        return float(self.cfg()["range"])


@dataclass
class SoldierState:
    uid: int
    tower_spot: int          # -1 for militia power
    slot_idx: int
    kind: str                # "cantina", "luchador", "charro", "xolo", "alebrije", "ancestor", "militia"
    x: float
    y: float
    home_x: float
    home_y: float
    rally_x: float
    rally_y: float
    hp: float
    max_hp: float
    dmg: tuple[int, int]
    armor: float
    atk_cd: float
    atk_timer: float = 0.0
    respawn_dur: float = 10.0
    respawn_timer: float = 0.0
    dead: bool = False
    engaged_id: Optional[int] = None
    stun_timer: float = 0.0
    poison_dps: float = 0.0
    poison_timer: float = 0.0
    suplex_cd: float = 0.0
    second_wind_cd: float = 0.0
    lasso_cd: float = 0.0
    howl_cd: float = 0.0
    out_of_combat: float = 0.0
    ttl: Optional[float] = None     # for Calaca Militia power
    damage_type: str = "phys"
    is_summon: bool = False        # Alebrije / Ancestor managed as special soldier


@dataclass
class EnemyState:
    uid: int
    kind: str
    path_idx: int
    dist: float
    lat_off: float
    x: float
    y: float
    hp: float
    max_hp: float
    base_speed: float
    armor: float
    mr: float
    gold: int
    lives: int
    melee_dmg: float
    atk_cd: float
    atk_timer: float = 0.0
    flying: bool = False
    unblockable: bool = False
    elite: bool = False
    is_boss: bool = False

    # Status effects
    slow_factor: float = 0.0
    slow_timer: float = 0.0
    stun_timer: float = 0.0
    root_timer: float = 0.0
    grounded_timer: float = 0.0
    fear_timer: float = 0.0
    cloak_timer: float = 0.0
    cloak_cd: float = 0.0
    shred: float = 0.0
    shred_timer: float = 0.0
    poisons: list[tuple[int, float, float]] = field(default_factory=list)  # (source_spot, dps, rem_time)

    # Combat & special flags
    blocked_by: Optional[int] = None
    last_hit_type: str = "phys"
    heal_cd: float = 2.0
    nahual_transformed: bool = False
    revive_pending: bool = False
    revive_timer: float = 0.0
    revived_once: bool = False
    leap_used: bool = False
    stun_soldier_cd: float = 3.0
    trample_cds: dict[int, float] = field(default_factory=dict)

    # Boss-specific fields
    phase: int = 1
    buried: bool = False
    boss_cycle_timer: float = 0.0
    devour_cd: float = 2.0
    serenata_idx: int = 0
    serenata_timer: float = 0.0
    contract_cd: float = 8.0
    invuln_timer: float = 0.0
    caballo_id: Optional[int] = None
    summon_cd: float = 8.0
    portaled: bool = False        # already used a spirit_portal

    @property
    def flying_effective(self) -> bool:
        return self.flying and self.grounded_timer <= 0.0

    @property
    def untargetable(self) -> bool:
        return self.revive_pending or self.buried or self.cloak_timer > 0.0

    def effective_armor(self) -> float:
        return max(0.0, self.armor - self.shred)


@dataclass
class ProjectileState:
    uid: int
    kind: str               # "arrow", "musket", "note", "papel", "magic", "incense", "artillery", "cluster", "meteor", "rock"
    x: float
    y: float
    sx: float
    sy: float
    tx: float
    ty: float
    target_id: Optional[int]
    speed: float
    dmg: float
    damage_type: str        # "phys", "magic", "true"
    splash: float = 0.0
    is_ballistic: bool = False
    elapsed: float = 0.0
    flight_time: float = 0.9
    shred: float = 0.0
    shred_max: float = 0.5
    shred_dur: float = 0.0
    poison_dps: float = 0.0
    poison_dur: float = 0.0
    source_spot: int = -1
    spawn_caltrops: Optional[dict] = None
    stun_dur: float = 0.0


@dataclass
class ZoneState:
    uid: int
    kind: str               # "incense", "caltrops", "toro"
    x: float
    y: float
    radius: float
    timer: float
    max_timer: float
    slow: float = 0.0
    dps: float = 0.0
    # For Toro de Fuego moving zone
    path_idx: int = 0
    dist: float = 0.0
    rem_dist: float = 0.0
    dmg: float = 0.0
    knockback: float = 0.0
    hit_ids: set[int] = field(default_factory=set)


def _build_challenge_waves(raw_waves: list, mode: str) -> list:
    """Condense level waves into 1 continuous mega-wave or 3 packed waves without dropping bosses."""
    if not raw_waves:
        return []
    if mode == "single":
        merged = []
        offset = 0.0
        for w in raw_waves:
            wave_end = 0.0
            for (kind, count, interval, path_idx, delay) in w:
                eff_iv = max(0.35, float(interval) * 0.85)
                d = offset + float(delay) * 0.85
                merged.append((kind, int(count), eff_iv, int(path_idx), d))
                wave_end = max(wave_end, float(delay) * 0.85 + max(0, int(count) - 1) * eff_iv)
            offset += min(11.0, max(5.5, wave_end * 0.55 + 2.5))
        return [merged]

    n = len(raw_waves)
    if n <= 3:
        return list(raw_waves)
    k1 = max(1, n // 3)
    k2 = max(k1 + 1, (2 * n) // 3)
    buckets = [raw_waves[:k1], raw_waves[k1:k2], raw_waves[k2:]]
    out = []
    for bucket in buckets:
        merged = []
        offset = 0.0
        for w in bucket:
            wave_end = 0.0
            for (kind, count, interval, path_idx, delay) in w:
                eff_iv = max(0.38, float(interval) * 0.9)
                d = offset + float(delay) * 0.9
                merged.append((kind, int(count), eff_iv, int(path_idx), d))
                wave_end = max(wave_end, float(delay) * 0.9 + max(0, int(count) - 1) * eff_iv)
            offset += min(9.5, max(4.5, wave_end * 0.55 + 2.0))
        out.append(merged)
    return out


class Battle:
    """Deterministic simulation of a single level."""

    def __init__(self, level_def: dict, level_index: int, seed: int = 1, difficulty: str = "hard", challenge: str | None = None) -> None:
        self.level_def = level_def
        self.level_index = level_index
        self.seed = seed
        self.rng = random.Random(seed)
        self.unlocks = unlocks_for(level_index)
        self.challenge = challenge if challenge in CHALLENGE_ORDER else None
        self.challenge_cfg = challenge_config(level_index, self.challenge) if self.challenge else None
        if self.challenge_cfg is not None:
            self.difficulty = "hard"
            dcfg = DIFFICULTIES["hard"]
            self.banned_towers: set[str] = set(self.challenge_cfg["banned_towers"])
            self.no_powers = bool(self.challenge_cfg["no_powers"])
            self.no_sell = bool(self.challenge_cfg["no_sell"])
            self.max_lives = int(self.challenge_cfg["lives"])
            gold_mult = float(self.challenge_cfg["gold_mult"])
            self.waves = _build_challenge_waves(list(level_def["waves"]), str(self.challenge_cfg["waves_mode"]))
        else:
            self.difficulty = difficulty if difficulty in DIFFICULTIES else "hard"
            dcfg = DIFFICULTIES[self.difficulty]
            self.banned_towers = set()
            self.no_powers = False
            self.no_sell = False
            self.max_lives = MAX_LIVES
            gold_mult = float(dcfg["gold_mult"])
            self.waves = list(level_def["waves"])

        self.paths = [PolyPath(wp) for wp in level_def["paths"]]
        self.spots: list[tuple[int, int]] = list(level_def["spots"])
        self.hp_mult = float(level_def.get("hp_mult", 1.0)) * float(dcfg["hp_mult"])
        self.enemy_speed_mult = float(dcfg["speed_mult"])

        self.gold = int(round(int(level_def["start_gold"]) * gold_mult))
        self.lives = self.max_lives
        self.waves_total = len(self.waves)
        self.wave_idx = 0          # 0 means no wave started yet (pre)
        self.state = "pre"         # "pre", "running", "won", "lost"
        self.time_elapsed = 0.0

        # Active wave spawning state
        self._active_spawners: list[dict] = []
        self.wave_countdown = 0.0
        self.wave_spawning_done = True

        self.towers: dict[int, TowerState] = {}
        self.soldiers: list[SoldierState] = []
        self.enemies: list[EnemyState] = []
        self.projectiles: list[ProjectileState] = []
        self.zones: list[ZoneState] = []
        self.boss: Optional[EnemyState] = None

        # Boss 3 (Mictlantecuhtli) & Boss 4 (Reina Catrina) render state.
        self.boss3: Optional[dict] = None
        self.boss4: Optional[dict] = None
        self._silence_seq = 0

        # Map hazards (runtime state dicts, see HAZARDS_API.md)
        self.hazards: list[dict] = self._init_hazards()

        # Power cooldowns
        self.power_cds = {"militia": 0.0, "meteor": 0.0}

        # Discovered enemies & bosses for Ofrenda Codex
        self.seen_enemies: set[str] = set()
        self.seen_bosses: set[str] = set()

        # Boss 2 Soul Contract active tracking
        self.contract_spot: Optional[int] = None
        self.contract_timer: float = 0.0
        self.contract_dmg: float = 0.0
        self.contract_threshold: float = 600.0

        self._next_uid = 1
        self.events: list[tuple] = []

    def _uid(self) -> int:
        u = self._next_uid
        self._next_uid += 1
        return u

    def _emit(self, *ev) -> None:
        self.events.append(ev)

    # ------------------------------------------------------------------
    # Geometry helpers
    # ------------------------------------------------------------------
    def nearest_path_point(self, px: float, py: float, max_dist: float | None = None) -> tuple[float, float, int, float, float]:
        """Return (dist, cx, cy, path_idx, path_dist)."""
        best = (1e9, px, py, 0, 0.0)
        for pi, p in enumerate(self.paths):
            d, cx, cy, pdist = p.nearest_point(px, py)
            if d < best[0]:
                best = (d, cx, cy, pi, pdist)
        if max_dist is not None and best[0] > max_dist:
            # clamp toward nearest path point
            d, cx, cy, pi, pdist = best
            return d, cx, cy, pi, pdist
        return best

    def _default_rally_for(self, tx: float, ty: float, max_r: float = RALLY_RANGE) -> tuple[float, float]:
        d, cx, cy, _, _ = self.nearest_path_point(tx, ty)
        dx, dy = cx - tx, cy - ty
        dist = math.hypot(dx, dy)
        if dist <= max_r:
            return (cx, cy)
        if dist > 1e-6:
            return (tx + dx / dist * (max_r - 0.1), ty + dy / dist * (max_r - 0.1))
        return (tx, ty)

    def _formation_slot(self, rx: float, ry: float, slot_idx: int, count: int) -> tuple[float, float]:
        if count <= 1:
            return (rx, ry)
        if count == 3:
            ang = -math.pi / 2 + slot_idx * (math.tau / 3.0)
            return (rx + math.cos(ang) * 0.28, ry + math.sin(ang) * 0.28)
        ang = math.pi / 4 + slot_idx * (math.tau / count)
        return (rx + math.cos(ang) * 0.30, ry + math.sin(ang) * 0.30)

    def _sync_tower_soldiers(self, t: TowerState) -> None:
        """Create or update soldiers belonging to a barracks or summon-equipped mage."""
        old_by_slot: dict[tuple[str, int], SoldierState] = {}
        remaining: list[SoldierState] = []
        for s in self.soldiers:
            if s.tower_spot == t.spot_idx:
                old_by_slot[(s.kind, s.slot_idx)] = s
            else:
                remaining.append(s)
        self.soldiers = remaining

        cfg = t.cfg()
        rx, ry = t.rally

        if t.ttype == "barracks":
            kind = t.spec if t.spec else f"cantina_{t.tier}"
            count = int(cfg["count"])
            hp = float(cfg["hp"])
            pm = self._pad_mult(t.spot_idx)
            dmg = (cfg["dmg"][0] * pm, cfg["dmg"][1] * pm)
            armor = float(cfg["armor"])
            respawn = float(cfg["respawn"])
            cd = float(cfg["cd"])
            for i in range(count):
                fx, fy = self._formation_slot(rx, ry, i, count)
                prev = old_by_slot.get((kind, i)) or old_by_slot.get(("cantina", i))
                # Also match any previous tier slot
                if prev is None:
                    for (okind, oidx), os in old_by_slot.items():
                        if not os.is_summon and oidx == i:
                            prev = os
                            break
                if prev and not prev.dead:
                    ratio = prev.hp / max(1.0, prev.max_hp)
                    s = prev
                    s.kind = kind
                    s.max_hp = hp
                    s.hp = max(1.0, min(hp, ratio * hp + (hp - prev.max_hp) * 0.5))
                    s.dmg = dmg
                    s.armor = armor
                    s.respawn_dur = respawn
                    s.atk_cd = cd
                    s.rally_x, s.rally_y = fx, fy
                    if self.state == "pre":
                        s.x, s.y = fx, fy
                    self.soldiers.append(s)
                else:
                    self.soldiers.append(SoldierState(
                        uid=self._uid(), tower_spot=t.spot_idx, slot_idx=i, kind=kind,
                        x=fx, y=fy, home_x=t.x, home_y=t.y, rally_x=fx, rally_y=fy,
                        hp=hp, max_hp=hp, dmg=dmg, armor=armor, atk_cd=cd, respawn_dur=respawn,
                    ))

        # Special summon soldiers
        if t.spec == "xolo" and t.skill_ranks[0] > 0:
            sk = TOWERS["barracks"]["specs"]["xolo"]["skills"][0]
            hp = float(sk["values"][t.skill_ranks[0] - 1])
            fx, fy = rx + 0.12, ry - 0.12
            prev = old_by_slot.get(("alebrije", 99))
            if prev and not prev.dead:
                prev.max_hp = hp
                prev.hp = min(hp, prev.hp + 200)
                prev.rally_x, prev.rally_y = fx, fy
                self.soldiers.append(prev)
            else:
                self.soldiers.append(SoldierState(
                    uid=self._uid(), tower_spot=t.spot_idx, slot_idx=99, kind="alebrije",
                    x=fx, y=fy, home_x=t.x, home_y=t.y, rally_x=fx, rally_y=fy,
                    hp=hp, max_hp=hp, dmg=tuple(sk["dmg"]), armor=float(sk["armor"]),
                    atk_cd=1.0, respawn_dur=float(sk["respawn"]), is_summon=True,
                ))
        elif t.spec == "copal" and t.skill_ranks[1] > 0:
            sk = TOWERS["mage"]["specs"]["copal"]["skills"][1]
            hp = float(sk["values"][t.skill_ranks[1] - 1])
            arx, ary = self._default_rally_for(t.x, t.y, max_r=t.range())
            prev = old_by_slot.get(("ancestor", 99))
            if prev and not prev.dead:
                prev.max_hp = hp
                prev.hp = min(hp, prev.hp + 200)
                prev.rally_x, prev.rally_y = arx, ary
                self.soldiers.append(prev)
            else:
                self.soldiers.append(SoldierState(
                    uid=self._uid(), tower_spot=t.spot_idx, slot_idx=99, kind="ancestor",
                    x=arx, y=ary, home_x=t.x, home_y=t.y, rally_x=arx, rally_y=ary,
                    hp=hp, max_hp=hp, dmg=tuple(sk["dmg"]), armor=float(sk["armor"]),
                    atk_cd=1.1, respawn_dur=float(sk["respawn"]), damage_type="magic", is_summon=True,
                ))

    # ------------------------------------------------------------------
    # Player / Bot API & Validation Queries
    # ------------------------------------------------------------------
    def can_build(self, spot_idx: int, ttype: str) -> tuple[bool, str]:
        if spot_idx < 0 or spot_idx >= len(self.spots):
            return False, "Invalid spot"
        if spot_idx in self._rubble_spots:
            return False, f"Clear rubble ({self._rubble_cost(spot_idx)}g)"
        if spot_idx in self.towers:
            return False, "Spot occupied"
        if ttype not in TOWERS:
            return False, "Unknown tower"
        if ttype in self.banned_towers:
            return False, "Banned in this challenge"
        cost = int(TOWERS[ttype]["tiers"][1]["cost"])
        if self.gold < cost:
            return False, f"Need {cost}g"
        return True, ""

    def build(self, spot_idx: int, ttype: str) -> bool:
        ok, _ = self.can_build(spot_idx, ttype)
        if not ok:
            return False
        col, row = self.spots[spot_idx]
        cost = int(TOWERS[ttype]["tiers"][1]["cost"])
        self.gold -= cost
        build_anim = 0.0 if self.state == "pre" else BUILD_ANIM_DURATION
        t = TowerState(
            spot_idx=spot_idx, col=col, row=row, ttype=ttype,
            tier=1, total_spent=cost, build_anim=build_anim,
        )
        t.rally = self._default_rally_for(t.x, t.y)
        self.towers[spot_idx] = t
        if ttype == "barracks":
            self._sync_tower_soldiers(t)
        self._emit("build", ttype, (t.x, t.y))
        return True

    def can_upgrade(self, spot_idx: int) -> tuple[bool, str]:
        t = self.towers.get(spot_idx)
        if t is None:
            return False, "No tower"
        if t.disabled:
            return False, "Tower disabled"
        if t.spec is not None or t.tier >= 3:
            return False, "Max base tier"
        next_tier = t.tier + 1
        if next_tier > self.unlocks["max_tier"]:
            return False, f"Unlocks at Level {next_tier}"
        cost = int(TOWERS[t.ttype]["tiers"][next_tier]["cost"])
        if self.gold < cost:
            return False, f"Need {cost}g"
        return True, ""

    def upgrade(self, spot_idx: int) -> bool:
        ok, _ = self.can_upgrade(spot_idx)
        if not ok:
            return False
        t = self.towers[spot_idx]
        t.tier += 1
        cost = int(TOWERS[t.ttype]["tiers"][t.tier]["cost"])
        self.gold -= cost
        t.total_spent += cost
        t.build_anim = 0.0 if self.state == "pre" else BUILD_ANIM_DURATION
        if t.ttype == "barracks":
            self._sync_tower_soldiers(t)
        self._emit("upgrade", t.ttype, t.tier, (t.x, t.y))
        return True

    def can_specialize(self, spot_idx: int, spec_key: str) -> tuple[bool, str]:
        t = self.towers.get(spot_idx)
        if t is None:
            return False, "No tower"
        if t.disabled:
            return False, "Tower disabled"
        if t.tier != 3 or t.spec is not None:
            return False, "Requires Tier 3"
        specs = TOWERS[t.ttype]["specs"]
        if spec_key not in specs:
            return False, "Invalid spec"
        sdef = specs[spec_key]
        req_lv = int(sdef["unlock_level"])
        if spec_key not in self.unlocks["specs"]:
            return False, f"Unlocks at Level {req_lv}"
        cost = int(sdef["cost"])
        if self.gold < cost:
            return False, f"Need {cost}g"
        return True, ""

    def specialize(self, spot_idx: int, spec_key: str) -> bool:
        ok, _ = self.can_specialize(spot_idx, spec_key)
        if not ok:
            return False
        t = self.towers[spot_idx]
        sdef = TOWERS[t.ttype]["specs"][spec_key]
        cost = int(sdef["cost"])
        self.gold -= cost
        t.total_spent += cost
        t.spec = spec_key
        t.skill_ranks = [0, 0]
        t.skill_cds = [1.5, 1.5]
        t.build_anim = 0.0 if self.state == "pre" else BUILD_ANIM_DURATION
        self._sync_tower_soldiers(t)
        self._emit("specialize", t.ttype, spec_key, (t.x, t.y))
        return True

    def can_buy_skill(self, spot_idx: int, skill_idx: int) -> tuple[bool, str]:
        t = self.towers.get(spot_idx)
        if t is None or t.spec is None:
            return False, "Need specialization"
        if t.disabled:
            return False, "Tower disabled"
        if skill_idx not in (0, 1):
            return False, "Invalid skill"
        cur_rank = t.skill_ranks[skill_idx]
        max_allowed = self.unlocks["max_skill_ranks"][skill_idx]
        if cur_rank >= 3:
            return False, "Max rank"
        if cur_rank + 1 > max_allowed:
            req = skill_unlock_level(skill_idx, cur_rank + 1)
            return False, f"Unlocks at Level {req}"
        sk = TOWERS[t.ttype]["specs"][t.spec]["skills"][skill_idx]
        cost = int(sk["cost"])
        if self.gold < cost:
            return False, f"Need {cost}g"
        return True, ""

    def buy_skill(self, spot_idx: int, skill_idx: int) -> bool:
        ok, _ = self.can_buy_skill(spot_idx, skill_idx)
        if not ok:
            return False
        t = self.towers[spot_idx]
        sk = TOWERS[t.ttype]["specs"][t.spec]["skills"][skill_idx]
        cost = int(sk["cost"])
        self.gold -= cost
        t.total_spent += cost
        t.skill_ranks[skill_idx] += 1
        t.skill_cds[skill_idx] = min(t.skill_cds[skill_idx], 1.0)
        self._sync_tower_soldiers(t)
        self._emit("skill_up", t.spec, skill_idx, t.skill_ranks[skill_idx], (t.x, t.y))
        return True

    def sell(self, spot_idx: int) -> int:
        if self.no_sell:
            return 0
        t = self.towers.pop(spot_idx, None)
        if t is None:
            return 0
        refund = int(round(t.total_spent * SELL_REFUND_RATIO))
        self.gold += refund
        # Release any engaged enemies & remove soldiers
        removed_uids = {s.uid for s in self.soldiers if s.tower_spot == spot_idx}
        for e in self.enemies:
            if e.blocked_by in removed_uids:
                e.blocked_by = None
        self.soldiers = [s for s in self.soldiers if s.tower_spot != spot_idx]
        if self.contract_spot == spot_idx:
            self.contract_spot = None
        self._emit("sell", t.ttype, (t.x, t.y))
        return refund

    def can_set_rally(self, spot_idx: int, pos: tuple[float, float]) -> tuple[bool, str]:
        t = self.towers.get(spot_idx)
        if t is None or t.ttype != "barracks":
            return False, "Not barracks"
        px, py = pos
        if math.hypot(px - t.x, py - t.y) > RALLY_RANGE:
            return False, "Outside rally range"
        pdist, _, _, _, _ = self.nearest_path_point(px, py)
        if pdist > PATH_SNAP_MAX:
            return False, "Must be near path"
        return True, ""

    def set_rally(self, spot_idx: int, pos: tuple[float, float]) -> bool:
        ok, _ = self.can_set_rally(spot_idx, pos)
        if not ok:
            return False
        t = self.towers[spot_idx]
        _, cx, cy, _, _ = self.nearest_path_point(pos[0], pos[1])
        # Keep within rally range if path snap stepped out slightly
        dx, dy = cx - t.x, cy - t.y
        d = math.hypot(dx, dy)
        if d > RALLY_RANGE:
            cx = t.x + dx / d * RALLY_RANGE
            cy = t.y + dy / d * RALLY_RANGE
        t.rally = (cx, cy)
        bar_soldiers = [s for s in self.soldiers if s.tower_spot == spot_idx and not s.is_summon]
        cnt = len(bar_soldiers)
        for idx, s in enumerate(bar_soldiers):
            fx, fy = self._formation_slot(cx, cy, idx, cnt)
            s.rally_x, s.rally_y = fx, fy
            if self.state == "pre":
                s.x, s.y = fx, fy
            # Disengage so soldier repositions
            if s.engaged_id is not None:
                for e in self.enemies:
                    if e.uid == s.engaged_id and e.blocked_by == s.uid:
                        e.blocked_by = None
                s.engaged_id = None
        # Also move summon soldiers immediately during pre-wave setup
        if self.state == "pre":
            for s in self.soldiers:
                if s.tower_spot == spot_idx and s.is_summon:
                    fx, fy = cx + 0.12, cy - 0.12
                    s.rally_x, s.rally_y = fx, fy
                    s.x, s.y = fx, fy
        self._emit("rally", (cx, cy))
        return True

    def can_cast_power(self, name: str, pos: tuple[float, float]) -> tuple[bool, str]:
        if self.no_powers:
            return False, "Powers disabled in challenge"
        if name not in POWERS:
            return False, "Unknown power"
        if name == "militia" and not self.unlocks["militia"]:
            return False, "Locked"
        if name == "meteor" and not self.unlocks["meteor"]:
            return False, "Unlocks at Level 2"
        if self.power_cds.get(name, 0.0) > 0.0:
            return False, "On cooldown"
        if name == "militia":
            d, _, _, _, _ = self.nearest_path_point(pos[0], pos[1])
            if d > PATH_SNAP_MAX:
                return False, "Tap near path"
        return True, ""

    def cast_power(self, name: str, pos: tuple[float, float]) -> bool:
        ok, _ = self.can_cast_power(name, pos)
        if not ok:
            return False
        pdef = POWERS[name]
        tier_cfg = pdef["upgraded"] if self.unlocks["upgraded_powers"] else pdef["base"]
        self.power_cds[name] = float(pdef["cd"])

        if name == "militia":
            _, cx, cy, _, _ = self.nearest_path_point(pos[0], pos[1])
            cnt = int(tier_cfg["count"])
            for i in range(cnt):
                fx, fy = self._formation_slot(cx, cy, i, cnt)
                self.soldiers.append(SoldierState(
                    uid=self._uid(), tower_spot=-1, slot_idx=i, kind="militia",
                    x=fx, y=fy, home_x=fx, home_y=fy, rally_x=fx, rally_y=fy,
                    hp=float(tier_cfg["hp"]), max_hp=float(tier_cfg["hp"]),
                    dmg=tuple(tier_cfg["dmg"]), armor=float(tier_cfg["armor"]),
                    atk_cd=1.0, respawn_dur=999.0, ttl=float(tier_cfg["dur"]),
                ))
            self._emit("power_militia", (cx, cy))
        elif name == "meteor":
            cnt = int(tier_cfg["count"])
            dmg = float(tier_cfg["dmg"])
            rad = float(tier_cfg["radius"])
            for i in range(cnt):
                ox = self.rng.uniform(-0.7, 0.7) if i > 0 else 0.0
                oy = self.rng.uniform(-0.7, 0.7) if i > 0 else 0.0
                tx = max(0.3, min(GRID_COLS - 0.3, pos[0] + ox))
                ty = max(0.3, min(GRID_ROWS - 0.3, pos[1] + oy))
                self.projectiles.append(ProjectileState(
                    uid=self._uid(), kind="meteor",
                    x=tx + 0.6, y=-1.5 - i * 0.45,
                    sx=tx + 0.6, sy=-1.5 - i * 0.45,
                    tx=tx, ty=ty, target_id=None, speed=0.0,
                    dmg=dmg, damage_type="phys", splash=rad,
                    is_ballistic=True, flight_time=0.45 + i * 0.14,
                ))
            self._emit("power_meteor", pos)
        return True

    def dig_tower(self, spot_idx: int) -> bool:
        t = self.towers.get(spot_idx)
        if t is None or t.buried_layers <= 0:
            return False
        t.buried_layers -= 1
        if t.buried_layers <= 0:
            t.buried_timer = 0.0
            self._emit("dig_clear", (t.x, t.y))
        else:
            self._emit("dig_tap", (t.x, t.y))
        return True

    def can_call_wave(self) -> bool:
        if self.state in ("won", "lost"):
            return False
        if self.wave_idx >= self.waves_total:
            return False
        return self.state == "pre" or self.wave_spawning_done

    def early_call_preview(self) -> tuple[int, float]:
        """Return (bonus_gold, cd_shave_seconds) for calling the next wave right now."""
        if self.state == "running" and self.wave_countdown > 0.0:
            rem = self.wave_countdown
            return (math.ceil(rem * EARLY_CALL_GOLD_PER_SEC), round(rem * EARLY_CALL_CD_REDUCE, 1))
        return (0, 0.0)

    def call_next_wave(self) -> int:
        if not self.can_call_wave():
            return 0
        bonus = 0
        if self.state == "running" and self.wave_countdown > 0.0:
            rem = self.wave_countdown
            bonus = math.ceil(rem * EARLY_CALL_GOLD_PER_SEC)
            self.gold += bonus
            for k in self.power_cds:
                self.power_cds[k] = max(0.0, self.power_cds[k] - rem * EARLY_CALL_CD_REDUCE)
        self.state = "running"
        self.wave_idx += 1
        wave_groups = self.waves[self.wave_idx - 1]
        self._active_spawners = []
        for (kind, count, interval, path_idx, delay) in wave_groups:
            self._active_spawners.append({
                "kind": kind,
                "remaining": int(count),
                "interval": float(interval),
                "path_idx": int(path_idx) % len(self.paths),
                "timer": float(delay),
            })
        self.wave_spawning_done = False
        self.wave_countdown = 0.0
        self._emit("wave_call", self.wave_idx, bonus)
        return bonus

    def preview_next_wave(self, path_idx: int | None = None) -> dict[str, int]:
        if self.wave_idx >= self.waves_total:
            return {}
        counts: dict[str, int] = {}
        num_paths = max(1, len(self.paths))
        for (kind, count, _iv, pi, _del) in self.waves[self.wave_idx]:
            if path_idx is not None and (int(pi) % num_paths) != path_idx:
                continue
            k = kind.replace("boss:", "")
            counts[k] = counts.get(k, 0) + int(count)
        return counts

    # ------------------------------------------------------------------
    # Spawning & Damage Application
    # ------------------------------------------------------------------
    def _spawn_enemy(self, kind: str, path_idx: int, dist: float = 0.0, is_summon: bool = False) -> EnemyState:
        p = self.paths[path_idx % len(self.paths)]
        if kind.startswith("boss:"):
            bkey = kind.split(":", 1)[1]
            bdef = BOSSES[bkey]
            x, y, nx, ny = p.point_and_normal_at(dist)
            hp = float(bdef["hp"]) * self.hp_mult
            boss = EnemyState(
                uid=self._uid(), kind=bkey, path_idx=path_idx, dist=dist, lat_off=0.0,
                x=x, y=y, hp=hp, max_hp=hp,
                base_speed=float(bdef.get("speed", bdef.get("mounted_speed", 1.0))),
                armor=float(bdef["armor"]), mr=float(bdef["mr"]),
                gold=int(bdef["gold"]), lives=MAX_LIVES,
                melee_dmg=float(bdef.get("melee_dmg", 60.0)), atk_cd=float(bdef.get("atk_cd", 1.5)),
                flying=False,
                unblockable=(bkey == "charro_negro"),
                elite=True, is_boss=True,
                buried=(bkey == "xolo_gusano"),
                boss_cycle_timer=(float(bdef["buried_dur_p1"]) if bkey == "xolo_gusano" else 0.0),
                contract_cd=float(bdef.get("contract_first", 8.0)),
            )
            self.enemies.append(boss)
            self.boss = boss
            self.seen_bosses.add(bkey)
            if bkey == "mictlantecuhtli":
                self._init_boss3(boss, bdef)
            elif bkey == "reina_catrina":
                self._init_boss4(boss, bdef)
            self._emit("boss_spawn", bkey, (x, y))
            return boss

        edef = ENEMIES[kind]
        lat = self.rng.uniform(-0.24, 0.24) if not is_summon else self.rng.uniform(-0.18, 0.18)
        x, y, nx, ny = p.point_and_normal_at(dist)
        hp = float(edef["hp"]) * self.hp_mult
        e = EnemyState(
            uid=self._uid(), kind=kind, path_idx=path_idx, dist=dist, lat_off=lat,
            x=x + nx * lat, y=y + ny * lat, hp=hp, max_hp=hp,
            base_speed=float(edef["speed"]), armor=float(edef["armor"]), mr=float(edef["mr"]),
            gold=0 if is_summon else int(edef["gold"]), lives=int(edef["lives"]),
            melee_dmg=float(edef["melee_dmg"]), atk_cd=float(edef["atk_cd"]),
            flying=bool(edef["flying"]), unblockable=bool(edef["unblockable"]),
            elite=bool(edef["elite"]),
            cloak_cd=(float(edef.get("cloak_cd", 0.0)) if "blink_cd" not in edef
                      else float(edef["blink_cd"]) * self.rng.uniform(0.4, 1.0)),
            heal_cd=float(edef.get("heal_cd", 4.0)),
            stun_soldier_cd=float(edef.get("stun_soldier_cd", 5.0)),
        )
        self.enemies.append(e)
        self.seen_enemies.add(kind)
        return e

    def _deal_damage(self, e: EnemyState, raw_dmg: float, dtype: str, count_contract: bool = True) -> float:
        if e.hp <= 0 or e.revive_pending or e.invuln_timer > 0.0 or e.buried:
            return 0.0
        if dtype == "phys":
            eff = e.effective_armor()
            dmg = raw_dmg * (1.0 - min(0.95, eff))
        elif dtype == "magic":
            dmg = raw_dmg * (1.0 - min(0.95, e.mr))
        else:
            dmg = raw_dmg

        # Charro Negro Pact Shield while caballo lives
        if e.kind == "charro_negro" and e.phase == 2 and e.caballo_id is not None:
            if any(en.uid == e.caballo_id and en.hp > 0 for en in self.enemies):
                dmg *= (1.0 - BOSSES["charro_negro"]["pact_reduction"])

        dmg = max(1.0, dmg) if raw_dmg > 0 else 0.0
        if e.kind == "mictlantecuhtli" and self.boss3 is not None and self.boss3["exposed"] > 0.0:
            dmg *= float(BOSSES["mictlantecuhtli"]["exposed_dmg_mult"])
        e.hp -= dmg
        e.last_hit_type = dtype

        # Soul Contract tracking
        if count_contract and e.kind == "charro_negro" and self.contract_spot is not None:
            self.contract_dmg += dmg
            if self.contract_dmg >= self.contract_threshold:
                self.contract_spot = None
                self.contract_timer = 0.0
                self.contract_dmg = 0.0
                e.stun_timer = BOSSES["charro_negro"]["contract_stun"]
                self._emit("contract_broken", (e.x, e.y))

        return dmg

    # ------------------------------------------------------------------
    # Simulation Step (strict order, internal substeps <= 1/30 s)
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        if self.state in ("pre", "won", "lost"):
            return
        rem = min(dt, 0.25)
        while rem > 1e-6:
            step = min(rem, 1.0 / 30.0)
            self._step(step)
            rem -= step
            if self.state in ("won", "lost"):
                break

    def _step(self, dt: float) -> None:
        self.time_elapsed += dt
        self._step_spawner(dt)
        self._step_hazards(dt)
        self._step_enemies(dt)
        if self.state == "lost":
            return
        self._step_soldiers(dt)
        self._step_towers(dt)
        self._step_projectiles(dt)
        self._step_zones(dt)
        self._step_powers(dt)
        self._step_bosses(dt)
        self._cleanup_dead()
        self._check_victory_defeat()

    # 1. Wave Spawner
    def _step_spawner(self, dt: float) -> None:
        if not self.wave_spawning_done:
            any_left = False
            for sp in self._active_spawners:
                if sp["remaining"] <= 0:
                    continue
                any_left = True
                sp["timer"] -= dt
                while sp["timer"] <= 0.0 and sp["remaining"] > 0:
                    self._spawn_enemy(sp["kind"], sp["path_idx"])
                    sp["remaining"] -= 1
                    sp["timer"] += sp["interval"]
            if not any_left:
                self.wave_spawning_done = True
                if self.wave_idx < self.waves_total:
                    self.wave_countdown = WAVE_COUNTDOWN
        else:
            if self.wave_idx < self.waves_total and self.wave_countdown > 0.0:
                self.wave_countdown -= dt
                if self.wave_countdown <= 0.0:
                    self.call_next_wave()

    # 2. Enemies: statuses, movement, abilities, reaching gate
    def _step_enemies(self, dt: float) -> None:
        # Collect night_drummer positions for haste aura
        drummers = [(e.x, e.y) for e in self.enemies if e.kind == "night_drummer" and e.hp > 0 and not e.revive_pending]

        for e in list(self.enemies):
            if e.invuln_timer > 0.0:
                e.invuln_timer = max(0.0, e.invuln_timer - dt)

            # Calaca Debtor reforming
            if e.revive_pending:
                e.revive_timer -= dt
                if e.revive_timer <= 0.0:
                    e.revive_pending = False
                    e.revived_once = True
                    e.hp = e.max_hp * 0.50
                    self._emit("revive", (e.x, e.y))
                continue

            if e.hp <= 0.0:
                continue

            # Tick poisons (one active stack per source tower)
            if e.poisons:
                new_poisons = []
                for src_spot, dps, rtime in e.poisons:
                    self._deal_damage(e, dps * dt, "true", count_contract=False)
                    if rtime - dt > 0.0:
                        new_poisons.append((src_spot, dps, rtime - dt))
                e.poisons = new_poisons
                if e.hp <= 0.0:
                    continue

            # Status timers
            if e.slow_timer > 0.0:
                e.slow_timer = max(0.0, e.slow_timer - dt)
                if e.slow_timer <= 0.0:
                    e.slow_factor = 0.0
            if e.stun_timer > 0.0:
                e.stun_timer = max(0.0, e.stun_timer - dt)
            if e.root_timer > 0.0:
                e.root_timer = max(0.0, e.root_timer - dt)
            if e.grounded_timer > 0.0:
                e.grounded_timer = max(0.0, e.grounded_timer - dt)
            if e.fear_timer > 0.0:
                e.fear_timer = max(0.0, e.fear_timer - dt)
            if e.shred_timer > 0.0:
                e.shred_timer = max(0.0, e.shred_timer - dt)
                if e.shred_timer <= 0.0:
                    e.shred = 0.0

            # Cloak cycle (Bat Brujo)
            if e.kind == "bat_brujo":
                if e.cloak_timer > 0.0:
                    e.cloak_timer = max(0.0, e.cloak_timer - dt)
                else:
                    e.cloak_cd -= dt
                    if e.cloak_cd <= 0.0:
                        e.cloak_timer = float(ENEMIES["bat_brujo"]["cloak_dur"])
                        e.cloak_cd = float(ENEMIES["bat_brujo"]["cloak_cd"])

            # Xolo Spirit blink (phase-through): untargetable and slips past blockers
            if e.kind == "xolo_spirit":
                if e.cloak_timer > 0.0:
                    e.cloak_timer = max(0.0, e.cloak_timer - dt)
                    if e.blocked_by is not None:
                        e.blocked_by = None
                else:
                    e.cloak_cd -= dt
                    if e.cloak_cd <= 0.0:
                        e.cloak_timer = float(ENEMIES["xolo_spirit"]["blink_dur"])
                        e.cloak_cd = float(ENEMIES["xolo_spirit"]["blink_cd"])
                        e.blocked_by = None
                        self._emit("xolo_blink", (e.x, e.y))

            # Cempasuchil Wraith healing aura
            if e.kind == "cempasuchil_wraith" and e.stun_timer <= 0.0:
                arad = float(ENEMIES["cempasuchil_wraith"]["aura_radius"])
                ahps = float(ENEMIES["cempasuchil_wraith"]["aura_hps"]) * dt
                for ally in self.enemies:
                    if ally is not e and ally.hp > 0 and not ally.revive_pending and not ally.is_boss and ally.hp < ally.max_hp:
                        if math.hypot(ally.x - e.x, ally.y - e.y) <= arad:
                            ally.hp = min(ally.max_hp, ally.hp + ahps)

            # Nahual shapeshift at <= 50% HP
            if e.kind == "nahual" and not e.nahual_transformed and e.hp <= e.max_hp * 0.50:
                e.nahual_transformed = True
                e.base_speed = float(ENEMIES["nahual"]["nahual_speed"])
                e.armor = float(ENEMIES["nahual"]["nahual_armor"])
                self._emit("nahual_shift", (e.x, e.y))

            # Gila Shaman healing pulse
            if e.kind == "gila_shaman" and e.stun_timer <= 0.0:
                e.heal_cd -= dt
                if e.heal_cd <= 0.0:
                    e.heal_cd = float(ENEMIES["gila_shaman"]["heal_cd"])
                    rad = float(ENEMIES["gila_shaman"]["heal_radius"])
                    amt = float(ENEMIES["gila_shaman"]["heal_amount"])
                    for ally in self.enemies:
                        if ally.hp > 0 and not ally.revive_pending and math.hypot(ally.x - e.x, ally.y - e.y) <= rad:
                            ally.hp = min(ally.max_hp, ally.hp + amt)
                    self._emit("shaman_heal", (e.x, e.y))

            # Stun prevents action & movement
            if e.stun_timer > 0.0:
                continue

            # Validate blocker
            blocker: Optional[SoldierState] = None
            if e.blocked_by is not None:
                for s in self.soldiers:
                    if s.uid == e.blocked_by and not s.dead and s.hp > 0:
                        blocker = s
                        break
                if blocker is None:
                    e.blocked_by = None

            # Blocked melee combat
            if blocker is not None and not e.unblockable and not e.flying_effective and e.fear_timer <= 0.0:
                if e.kind == "jaguar_warrior":
                    e.stun_soldier_cd -= dt
                    if e.stun_soldier_cd <= 0.0:
                        e.stun_soldier_cd = float(ENEMIES["jaguar_warrior"]["stun_soldier_cd"])
                        blocker.stun_timer = float(ENEMIES["jaguar_warrior"]["stun_soldier_dur"])
                        self._emit("jaguar_stun", (blocker.x, blocker.y))

                e.atk_timer -= dt
                if e.atk_timer <= 0.0:
                    e.atk_timer = e.atk_cd
                    dmg = e.melee_dmg * (1.0 - blocker.armor)
                    if e.kind == "jaguar_calaca":
                        dmg = e.melee_dmg + blocker.max_hp * float(ENEMIES["jaguar_calaca"]["rend_pct"])
                    blocker.hp -= max(1.0, dmg)
                    blocker.out_of_combat = 0.0
                    if e.kind == "rattler":
                        blocker.poison_dps = float(ENEMIES["rattler"]["poison_soldier_dps"])
                        blocker.poison_timer = float(ENEMIES["rattler"]["poison_soldier_dur"])
                    if e.kind == "chupacabra":
                        e.hp = min(e.max_hp, e.hp + dmg)
                    self._emit("melee_hit", (blocker.x, blocker.y))
                continue

            # Movement along path
            if e.root_timer > 0.0:
                continue
            if e.kind == "xolo_gusano" and not e.buried:
                continue
            if e.kind == "charro_negro" and e.serenata_timer > 0.0:
                continue

            spd = e.base_speed * self.enemy_speed_mult * self._breeze_speed_mult() * self._calendar_enemy_speed_mult()
            if not e.flying_effective:
                spd *= self._quicksand_mult(e.x, e.y)
            if e.slow_factor > 0.0:
                eff_slow = e.slow_factor * (0.5 if e.is_boss else 1.0)
                spd *= (1.0 - min(0.85, eff_slow))
            if drummers and e.kind != "night_drummer":
                for dx, dy in drummers:
                    if math.hypot(e.x - dx, e.y - dy) <= 1.5:
                        spd *= 1.40
                        break

            if e.fear_timer > 0.0:
                e.dist = max(0.0, e.dist - spd * 0.5 * dt)
            else:
                prev_dist = e.dist
                e.dist += spd * dt
                self._portal_check(e, prev_dist)

            p = self.paths[e.path_idx]
            x, y, nx, ny = p.point_and_normal_at(e.dist)
            e.x = x + nx * e.lat_off
            e.y = y + ny * e.lat_off

            if e.dist >= p.total_len:
                if e.is_boss:
                    self.lives = 0
                else:
                    self.lives = max(0, self.lives - e.lives)
                e.hp = -9999.0
                if e.blocked_by is not None:
                    e.blocked_by = None
                self._emit("leak", e.kind, e.lives, (e.x, e.y))
                if self.lives <= 0:
                    self.state = "lost"
                    return

    # 3. Soldiers: respawn, poison, healing, blocking & melee attacks
    def _step_soldiers(self, dt: float) -> None:
        # Remove expired militia
        alive_soldiers: list[SoldierState] = []
        for s in self.soldiers:
            if s.ttl is not None:
                s.ttl -= dt
                if s.ttl <= 0.0:
                    for e in self.enemies:
                        if e.blocked_by == s.uid:
                            e.blocked_by = None
                    continue
            alive_soldiers.append(s)
        self.soldiers = alive_soldiers

        for s in self.soldiers:
            if s.dead:
                s.respawn_timer -= dt
                if s.respawn_timer <= 0.0:
                    s.dead = False
                    s.hp = s.max_hp
                    s.x = s.home_x
                    s.y = s.home_y
                    s.engaged_id = None
                    s.stun_timer = 0.0
                    s.poison_timer = 0.0
                continue

            if s.hp <= 0.0:
                s.dead = True
                s.respawn_timer = s.respawn_dur
                if s.engaged_id is not None:
                    for e in self.enemies:
                        if e.uid == s.engaged_id and e.blocked_by == s.uid:
                            e.blocked_by = None
                    s.engaged_id = None
                self._emit("soldier_die", s.kind, (s.x, s.y))
                continue

            if s.poison_timer > 0.0:
                s.poison_timer -= dt
                s.hp -= s.poison_dps * dt
                if s.hp <= 0.0:
                    continue

            if s.suplex_cd > 0.0:
                s.suplex_cd = max(0.0, s.suplex_cd - dt)
            if s.second_wind_cd > 0.0:
                s.second_wind_cd = max(0.0, s.second_wind_cd - dt)
            if s.lasso_cd > 0.0:
                s.lasso_cd = max(0.0, s.lasso_cd - dt)
            if s.howl_cd > 0.0:
                s.howl_cd = max(0.0, s.howl_cd - dt)

            # Luchador Second Wind
            if s.kind == "luchador" and s.tower_spot in self.towers:
                t = self.towers[s.tower_spot]
                if t.skill_ranks[1] > 0 and s.hp < s.max_hp * 0.30 and s.second_wind_cd <= 0.0 and t.silenced_timer <= 0.0:
                    sk = TOWERS["barracks"]["specs"]["luchador"]["skills"][1]
                    heal_pct = sk["values"][t.skill_ranks[1] - 1]
                    s.hp = min(s.max_hp, s.hp + s.max_hp * heal_pct)
                    s.second_wind_cd = float(sk["cd"])
                    self._emit("second_wind", (s.x, s.y))

            if s.stun_timer > 0.0:
                s.stun_timer = max(0.0, s.stun_timer - dt)
                continue
            if s.tower_spot in self.towers and self.towers[s.tower_spot].spooked_timer > 0.0:
                continue
            qs_mult = self._quicksand_mult(s.x, s.y)

            # Tower-level barracks auto-skills (lasso / howl) triggered from barracks rally
            if s.slot_idx == 0 and s.tower_spot in self.towers:
                t = self.towers[s.tower_spot]
                if not t.disabled and t.silenced_timer <= 0.0:
                    if t.spec == "charro" and t.skill_ranks[0] > 0 and s.lasso_cd <= 0.0:
                        sk = TOWERS["barracks"]["specs"]["charro"]["skills"][0]
                        rx, ry = t.rally
                        flyer = None
                        best_d = -1.0
                        for e in self.enemies:
                            if e.hp > 0 and not e.untargetable and e.flying_effective and math.hypot(e.x - rx, e.y - ry) <= float(sk["radius"]):
                                if e.dist > best_d:
                                    best_d = e.dist
                                    flyer = e
                        if flyer is not None:
                            flyer.grounded_timer = float(sk["values"][t.skill_ranks[0] - 1])
                            s.lasso_cd = float(sk["cd"])
                            self._emit("lasso", (s.x, s.y), (flyer.x, flyer.y))

                    if t.spec == "xolo" and t.skill_ranks[1] > 0 and s.howl_cd <= 0.0:
                        sk = TOWERS["barracks"]["specs"]["xolo"]["skills"][1]
                        rx, ry = t.rally
                        cands = [e for e in self.enemies if e.hp > 0 and not e.untargetable and not e.is_boss and math.hypot(e.x - rx, e.y - ry) <= float(sk["radius"])]
                        if len(cands) >= 1:
                            dur = float(sk["values"][t.skill_ranks[1] - 1])
                            for e in cands:
                                e.fear_timer = max(e.fear_timer, dur)
                                if e.blocked_by is not None:
                                    e.blocked_by = None
                            s.howl_cd = float(sk["cd"])
                            self._emit("howl", (rx, ry))

            # Validate engaged target
            target: Optional[EnemyState] = None
            if s.engaged_id is not None:
                for e in self.enemies:
                    if e.uid == s.engaged_id and e.hp > 0 and not e.untargetable and not e.flying_effective and not e.unblockable:
                        if math.hypot(e.x - s.rally_x, e.y - s.rally_y) <= 1.45:
                            target = e
                        break
                if target is None:
                    s.engaged_id = None

            # Seek new target within 1.0 tile of rally
            if target is None:
                unblocked = []
                blocked_nearby = []
                for e in self.enemies:
                    if e.hp <= 0 or e.untargetable or e.flying_effective or e.unblockable or e.fear_timer > 0.0:
                        continue
                    if math.hypot(e.x - s.rally_x, e.y - s.rally_y) <= 1.05:
                        if e.blocked_by is None:
                            unblocked.append(e)
                        else:
                            blocked_nearby.append(e)
                if unblocked:
                    target = max(unblocked, key=lambda en: en.dist)
                    # Chupacabra leap once
                    if target.kind == "chupacabra" and not target.leap_used:
                        target.leap_used = True
                        target.dist += 0.90
                        p = self.paths[target.path_idx]
                        nx_p, ny_p, nnx, nny = p.point_and_normal_at(target.dist)
                        target.x = nx_p + nnx * target.lat_off
                        target.y = ny_p + nny * target.lat_off
                        self._emit("leap", (target.x, target.y))
                        target = None
                    else:
                        target.blocked_by = s.uid
                        s.engaged_id = target.uid
                elif blocked_nearby:
                    target = max(blocked_nearby, key=lambda en: en.dist)
                    s.engaged_id = target.uid

            if target is None:
                # Move back to formation slot & regen gently when out of combat
                s.out_of_combat += dt
                if s.out_of_combat > 2.5 and s.hp < s.max_hp:
                    s.hp = min(s.max_hp, s.hp + s.max_hp * 0.08 * dt)
                dx, dy = s.rally_x - s.x, s.rally_y - s.y
                d = math.hypot(dx, dy)
                if d > 0.03:
                    step = min(d, 2.6 * dt * qs_mult)
                    s.x += dx / d * step
                    s.y += dy / d * step
                continue

            s.out_of_combat = 0.0
            # Approach engaged enemy
            dx, dy = target.x - s.x, target.y - s.y
            d = math.hypot(dx, dy)
            if d > 0.36:
                step = min(d, 2.8 * dt * qs_mult)
                s.x += dx / d * step
                s.y += dy / d * step
                continue

            # Luchador Suplex
            if s.kind == "luchador" and s.tower_spot in self.towers:
                t = self.towers[s.tower_spot]
                if t.skill_ranks[0] > 0 and s.suplex_cd <= 0.0 and t.silenced_timer <= 0.0:
                    sk = TOWERS["barracks"]["specs"]["luchador"]["skills"][0]
                    dmg = float(sk["values"][t.skill_ranks[0] - 1])
                    self._deal_damage(target, dmg, "phys")
                    if not target.is_boss:
                        target.stun_timer = max(target.stun_timer, float(sk["stun"]))
                    s.suplex_cd = float(sk["cd"])
                    self._emit("suplex", (target.x, target.y))

            s.atk_timer -= dt
            if s.atk_timer <= 0.0:
                s.atk_timer = s.atk_cd
                base_dmg = self.rng.uniform(s.dmg[0], s.dmg[1])
                if s.kind == "charro" and s.tower_spot in self.towers:
                    t = self.towers[s.tower_spot]
                    if t.skill_ranks[1] > 0:
                        sk = TOWERS["barracks"]["specs"]["charro"]["skills"][1]
                        mult = 1.0 + sk["values"][t.skill_ranks[1] - 1]
                        cleaved = [
                            e for e in self.enemies
                            if e.hp > 0 and not e.untargetable and not e.flying_effective
                            and math.hypot(e.x - s.x, e.y - s.y) <= 0.85
                        ]
                        for ce in cleaved:
                            self._deal_damage(ce, base_dmg * mult, "phys")
                        self._emit("whirl", (s.x, s.y))
                        continue
                self._deal_damage(target, base_dmg, s.damage_type)

    # 4. Towers & Auto-Skills
    def _find_targets(self, tx: float, ty: float, rng_tiles: float, hits_air: bool, hits_ground: bool) -> list[EnemyState]:
        out = []
        for e in self.enemies:
            if e.hp <= 0 or e.untargetable:
                continue
            is_air = e.flying_effective
            if is_air and not hits_air:
                continue
            if (not is_air) and not hits_ground:
                continue
            if math.hypot(e.x - tx, e.y - ty) <= rng_tiles:
                out.append(e)
        out.sort(key=lambda en: en.dist, reverse=True)  # "first" = farthest progress
        return out

    def _step_towers(self, dt: float) -> None:
        for t in self.towers.values():
            if t.build_anim > 0.0:
                t.build_anim = max(0.0, t.build_anim - dt)
            if t.hex_timer > 0.0:
                t.hex_timer = max(0.0, t.hex_timer - dt)
            if t.buried_layers > 0:
                t.buried_timer -= dt
                if t.buried_timer <= 0.0:
                    t.buried_layers = 0
            if t.silenced_timer > 0.0:
                t.silenced_timer = max(0.0, t.silenced_timer - dt)
            if t.spook_warn > 0.0:
                t.spook_warn = max(0.0, t.spook_warn - dt)
            if t.spooked_timer > 0.0:
                t.spooked_timer = max(0.0, t.spooked_timer - dt)
            if t.disabled:
                continue
            if t.ttype == "barracks":
                continue
            if t.spooked_timer > 0.0:
                continue

            cfg = t.cfg()
            t.atk_cd = max(0.0, t.atk_cd - dt)
            t.skill_cds[0] = max(0.0, t.skill_cds[0] - dt)
            t.skill_cds[1] = max(0.0, t.skill_cds[1] - dt)

            hits_air = bool(cfg.get("hits_air", TOWERS[t.ttype]["hits_air"]))
            hits_ground = bool(cfg.get("hits_ground", TOWERS[t.ttype]["hits_ground"]))
            rng_tiles = float(cfg["range"]) * self._range_mult()
            targets = self._find_targets(t.x, t.y, rng_tiles, hits_air, hits_ground)

            # Specialization Active Auto-Skills (silenced by Boss 3's Book of Names)
            if t.spec and t.silenced_timer <= 0.0:
                self._run_tower_skills(t, targets)

            if t.atk_cd <= 0.0 and targets:
                t.atk_cd = float(cfg["cd"]) * self._calendar_tower_cd_mult()
                self._fire_tower_primary(t, cfg, targets)

    def _fire_tower_primary(self, t: TowerState, cfg: dict, targets: list[EnemyState]) -> None:
        main = targets[0]
        dmg_lo, dmg_hi = cfg["dmg"]
        pm = self._pad_mult(t.spot_idx)
        dmg_lo, dmg_hi = dmg_lo * pm, dmg_hi * pm
        dtype = cfg.get("damage_type", TOWERS[t.ttype]["damage_type"])

        # Chain towers: Candle Choir & Campana de los Muertos
        if t.spec in ("candle", "campana"):
            max_targets = int(cfg["chain_base"])
            decay = float(cfg["chain_decay"])
            dmg_mult = 1.0
            if t.spec == "candle" and t.skill_ranks[0] > 0:
                max_targets += int(TOWERS["mage"]["specs"]["candle"]["skills"][0]["values"][t.skill_ranks[0] - 1])
            elif t.spec == "campana" and t.skill_ranks[1] > 0:
                max_targets += 2
                dmg_mult += TOWERS["artillery"]["specs"]["campana"]["skills"][1]["dmg_bonus"][t.skill_ranks[1] - 1]

            chain_targets = [main]
            cur = main
            used = {main.uid}
            while len(chain_targets) < max_targets:
                nxt = None
                best_d = 2.0
                for cand in self.enemies:
                    if cand.uid in used or cand.hp <= 0 or cand.untargetable:
                        continue
                    d = math.hypot(cand.x - cur.x, cand.y - cur.y)
                    if d <= best_d:
                        best_d = d
                        nxt = cand
                if nxt is None:
                    break
                chain_targets.append(nxt)
                used.add(nxt.uid)
                cur = nxt

            base = self.rng.uniform(dmg_lo, dmg_hi) * dmg_mult
            pts = [(t.x, t.y - 0.35)]
            for idx, ct in enumerate(chain_targets):
                self._deal_damage(ct, base * (decay ** idx), "magic")
                pts.append((ct.x, ct.y))
            self._emit("chain", t.spec, pts)
            return

        # Papel Picado extra confetti targets
        if t.spec == "papel":
            shot_count = 1 + (int(TOWERS["archer"]["specs"]["papel"]["skills"][1]["values"][t.skill_ranks[1] - 1]) if t.skill_ranks[1] > 0 else 0)
            for tgt in targets[:shot_count]:
                dmg = self.rng.uniform(dmg_lo, dmg_hi)
                if tgt.flying_effective:
                    dmg *= float(cfg.get("air_mult", 2.0))
                self.projectiles.append(ProjectileState(
                    uid=self._uid(), kind="papel",
                    x=t.x, y=t.y - 0.35, sx=t.x, sy=t.y - 0.35,
                    tx=tgt.x, ty=tgt.y, target_id=tgt.uid,
                    speed=9.0, dmg=dmg, damage_type="phys",
                    shred=float(cfg["shred_per_hit"]),
                    shred_max=float(cfg["shred_max"]),
                    shred_dur=float(cfg["shred_dur"]),
                ))
            self._emit("shoot", "papel", (t.x, t.y))
            return

        # Artillery Ballistic Shells (0.9s predicted path position)
        if t.ttype == "artillery":
            p = self.paths[main.path_idx]
            if main.blocked_by is not None or main.stun_timer > 0.0 or main.root_timer > 0.0:
                eff_v = 0.0
            else:
                spd = main.base_speed * (1.0 - min(0.85, main.slow_factor * (0.5 if main.is_boss else 1.0)))
                eff_v = -spd * 0.5 if main.fear_timer > 0.0 else spd
            lead_dist = max(0.0, min(p.total_len, main.dist + eff_v * 0.90))
            px, py, nx, ny = p.point_and_normal_at(lead_dist)
            tx, ty = px + nx * main.lat_off, py + ny * main.lat_off
            caltrop_cfg = None
            if t.spec == "pinata":
                slow = float(cfg["caltrop_slow"])
                dur = float(cfg["caltrop_dur"])
                if t.skill_ranks[1] > 0:
                    sk1 = TOWERS["artillery"]["specs"]["pinata"]["skills"][1]
                    slow += sk1["slow_bonus"][t.skill_ranks[1] - 1]
                    dur += sk1["dur_bonus"][t.skill_ranks[1] - 1]
                caltrop_cfg = {"radius": float(cfg["caltrop_radius"]), "dur": dur, "slow": slow, "dps": float(cfg["caltrop_dps"])}
            art_kind = "pinata" if t.spec == "pinata" else ("castillo" if t.spec == "castillo" else f"artillery_{t.tier}")
            self.projectiles.append(ProjectileState(
                uid=self._uid(), kind=art_kind,
                x=t.x, y=t.y - 0.35, sx=t.x, sy=t.y - 0.35,
                tx=tx, ty=ty, target_id=None, speed=0.0,
                dmg=self.rng.uniform(dmg_lo, dmg_hi), damage_type="phys",
                splash=float(cfg["splash"]), is_ballistic=True, flight_time=0.90,
                spawn_caltrops=caltrop_cfg,
            ))
            self._emit("shoot", art_kind, (t.x, t.y))
            return

        # Standard Archer / Sniper / Lantern / Mage / Spirit / Guillotine homing bolts
        dmg = self.rng.uniform(dmg_lo, dmg_hi)
        if t.ttype == "archer":
            speed = 9.0
            pkind = t.spec if t.spec in ("musketeers", "mariachi") else "arrow"
        else:
            speed = 7.0
            if t.spec == "copal":
                pkind = "incense"
            elif t.spec == "catrina":
                pkind = "catrina"
            else:
                pkind = f"magic_{t.tier}"

        p_dps, p_dur = 0.0, 0.0
        if t.spec == "mariachi" and t.skill_ranks[0] > 0:
            sk0 = TOWERS["archer"]["specs"]["mariachi"]["skills"][0]
            p_dps = float(sk0["values"][t.skill_ranks[0] - 1])
            p_dur = float(sk0["dur"])

        shred, shred_max, shred_dur = 0.0, 0.0, 0.0
        if t.spec == "copal":
            shred = float(cfg["shred_on_hit"])
            shred_max = shred
            shred_dur = float(cfg["shred_dur"])

        self.projectiles.append(ProjectileState(
            uid=self._uid(), kind=pkind,
            x=t.x, y=t.y - 0.35, sx=t.x, sy=t.y - 0.35,
            tx=main.x, ty=main.y, target_id=main.uid,
            speed=speed, dmg=dmg, damage_type=dtype,
            shred=shred, shred_max=shred_max, shred_dur=shred_dur,
            poison_dps=p_dps, poison_dur=p_dur, source_spot=t.spot_idx,
        ))
        self._emit("shoot", pkind, (t.x, t.y))

    def _run_tower_skills(self, t: TowerState, targets: list[EnemyState]) -> None:
        spec = t.spec
        assert spec is not None
        skills = TOWERS[t.ttype]["specs"][spec]["skills"]

        # Archer Specs
        if spec == "musketeers":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and targets:
                sk = skills[0]
                tgt = targets[0]
                self._deal_damage(tgt, float(sk["values"][t.skill_ranks[0] - 1]), "true")
                t.skill_cds[0] = float(sk["cd"])
                self._emit("sniper", (t.x, t.y), (tgt.x, tgt.y))
            if t.skill_ranks[1] > 0 and t.skill_cds[1] <= 0.0 and targets:
                sk = skills[1]
                tgt = targets[0]
                dmg = float(sk["values"][t.skill_ranks[1] - 1])
                rad = float(sk["radius"])
                for e in self.enemies:
                    if e.hp > 0 and not e.untargetable and math.hypot(e.x - tgt.x, e.y - tgt.y) <= rad:
                        self._deal_damage(e, dmg, "phys")
                t.skill_cds[1] = float(sk["cd"])
                self._emit("shrapnel", (tgt.x, tgt.y), rad)

        elif spec == "mariachi":
            if t.skill_ranks[1] > 0 and t.skill_cds[1] <= 0.0 and len(targets) >= 2:
                sk = skills[1]
                dur = float(sk["values"][t.skill_ranks[1] - 1])
                for e in targets:
                    if not e.is_boss:
                        e.stun_timer = max(e.stun_timer, dur)
                t.skill_cds[1] = float(sk["cd"])
                self._emit("grito", (t.x, t.y))

        elif spec == "papel":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and targets:
                sk = skills[0]
                tgt = targets[0]
                dur = float(sk["values"][t.skill_ranks[0] - 1])
                rad = float(sk["radius"])
                for e in self.enemies:
                    if e.hp > 0 and not e.untargetable and math.hypot(e.x - tgt.x, e.y - tgt.y) <= rad:
                        if not e.is_boss:
                            e.root_timer = max(e.root_timer, dur)
                        if e.flying:
                            e.grounded_timer = max(e.grounded_timer, dur)
                t.skill_cds[0] = float(sk["cd"])
                self._emit("paper_net", (tgt.x, tgt.y), rad)

        # Mage Specs
        elif spec == "catrina":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and targets:
                sk = skills[0]
                tgt = max(targets, key=lambda en: en.hp)
                if not tgt.is_boss and not tgt.elite:
                    tgt.hp = -999.0
                    tgt.revive_once = False  # magic instakill prevents debtor revive
                    tgt.last_hit_type = "magic"
                else:
                    self._deal_damage(tgt, float(sk["values"][t.skill_ranks[0] - 1]), "magic")
                t.skill_cds[0] = float(sk["cd_by_rank"][t.skill_ranks[0] - 1])
                self._emit("kiss", (t.x, t.y), (tgt.x, tgt.y))
            if t.skill_ranks[1] > 0 and t.skill_cds[1] <= 0.0 and targets:
                sk = skills[1]
                tgt = targets[0]
                rad = float(sk["radius"])
                cap = int(sk["values"][t.skill_ranks[1] - 1])
                back = float(sk["back_tiles"])
                warped = 0
                for e in self.enemies:
                    if warped >= cap:
                        break
                    if e.hp > 0 and not e.untargetable and not e.is_boss and math.hypot(e.x - tgt.x, e.y - tgt.y) <= rad:
                        e.dist = max(0.0, e.dist - back)
                        if e.blocked_by is not None:
                            e.blocked_by = None
                        p = self.paths[e.path_idx]
                        nx_p, ny_p, nnx, nny = p.point_and_normal_at(e.dist)
                        e.x = nx_p + nnx * e.lat_off
                        e.y = ny_p + nny * e.lat_off
                        warped += 1
                if warped > 0:
                    t.skill_cds[1] = float(sk["cd"])
                    self._emit("warp_back", (tgt.x, tgt.y))

        elif spec == "copal":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and targets:
                sk = skills[0]
                tgt = targets[0]
                self.zones.append(ZoneState(
                    uid=self._uid(), kind="incense", x=tgt.x, y=tgt.y,
                    radius=float(sk["radius"]), timer=float(sk["dur"]), max_timer=float(sk["dur"]),
                    slow=float(sk["values"][t.skill_ranks[0] - 1]),
                ))
                t.skill_cds[0] = float(sk["cd"])
                self._emit("incense_cloud", (tgt.x, tgt.y))

        elif spec == "candle":
            if t.skill_ranks[1] > 0 and t.skill_cds[1] <= 0.0:
                sk = skills[1]
                # Vigil Flare can reveal cloaked enemies in range!
                flare_targets = [
                    e for e in self.enemies
                    if e.hp > 0 and not e.revive_pending and not e.buried
                    and math.hypot(e.x - t.x, e.y - t.y) <= t.range()
                ]
                if flare_targets:
                    dmg = float(sk["values"][t.skill_ranks[1] - 1])
                    rev_dur = float(sk["reveal_dur"])
                    for e in flare_targets:
                        e.cloak_timer = 0.0
                        e.cloak_cd = rev_dur
                        self._deal_damage(e, dmg, "magic")
                    t.skill_cds[1] = float(sk["cd"])
                    self._emit("vigil_flare", (t.x, t.y), t.range())

        # Artillery Specs
        elif spec == "castillo":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and targets:
                sk = skills[0]
                count = int(sk["values"][t.skill_ranks[0] - 1])
                tgt = targets[0]
                for i in range(count):
                    ox = self.rng.uniform(-0.7, 0.7)
                    oy = self.rng.uniform(-0.7, 0.7)
                    self.projectiles.append(ProjectileState(
                        uid=self._uid(), kind="cluster",
                        x=t.x, y=t.y - 0.35, sx=t.x, sy=t.y - 0.35,
                        tx=tgt.x + ox, ty=tgt.y + oy, target_id=None, speed=0.0,
                        dmg=float(sk["dmg"]), damage_type="phys", splash=float(sk["splash"]),
                        is_ballistic=True, flight_time=0.55 + i * 0.06,
                    ))
                t.skill_cds[0] = float(sk["cd"])
                self._emit("cluster", (t.x, t.y))
            if t.skill_ranks[1] > 0 and t.skill_cds[1] <= 0.0 and targets:
                sk = skills[1]
                _, cx, cy, pidx, pdist = self.nearest_path_point(t.x, t.y)
                self.zones.append(ZoneState(
                    uid=self._uid(), kind="toro", x=cx, y=cy, radius=0.65,
                    timer=3.0, max_timer=3.0, path_idx=pidx, dist=pdist,
                    rem_dist=float(sk["run_tiles"]),
                    dmg=float(sk["values"][t.skill_ranks[1] - 1]),
                    knockback=float(sk["knockback"]),
                ))
                t.skill_cds[1] = float(sk["cd"])
                self._emit("toro_spawn", (cx, cy))

        elif spec == "pinata":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and len(targets) >= 2:
                sk = skills[0]
                tgt = targets[0]
                self.projectiles.append(ProjectileState(
                    uid=self._uid(), kind="mega_pinata",
                    x=t.x, y=t.y - 0.35, sx=t.x, sy=t.y - 0.35,
                    tx=tgt.x, ty=tgt.y, target_id=None, speed=0.0,
                    dmg=float(sk["values"][t.skill_ranks[0] - 1]),
                    damage_type="phys", splash=float(sk["radius"]),
                    is_ballistic=True, flight_time=0.75, stun_dur=float(sk["stun"]),
                ))
                t.skill_cds[0] = float(sk["cd"])
                self._emit("mega_pinata", (t.x, t.y))

        elif spec == "campana":
            if t.skill_ranks[0] > 0 and t.skill_cds[0] <= 0.0 and len(targets) >= 2:
                sk = skills[0]
                dur = float(sk["values"][t.skill_ranks[0] - 1])
                for e in targets:
                    if not e.is_boss:
                        e.stun_timer = max(e.stun_timer, dur)
                t.skill_cds[0] = float(sk["cd"])
                self._emit("toll", (t.x, t.y), t.range())

    # 5. Projectiles
    def _step_projectiles(self, dt: float) -> None:
        keep: list[ProjectileState] = []
        for p in self.projectiles:
            if p.is_ballistic:
                p.elapsed += dt
                prog = min(1.0, p.elapsed / max(0.05, p.flight_time))
                p.x = p.sx + (p.tx - p.sx) * prog
                p.y = p.sy + (p.ty - p.sy) * prog
                if prog >= 1.0:
                    # Splash impacts ground (except meteor hits any)
                    hits_air = (p.kind == "meteor")
                    for e in self.enemies:
                        if e.hp <= 0 or e.untargetable:
                            continue
                        if e.flying_effective and not hits_air:
                            continue
                        if math.hypot(e.x - p.tx, e.y - p.ty) <= p.splash:
                            self._deal_damage(e, p.dmg, p.damage_type)
                            if p.stun_dur > 0.0 and not e.is_boss:
                                e.stun_timer = max(e.stun_timer, p.stun_dur)
                    if p.spawn_caltrops is not None:
                        cc = p.spawn_caltrops
                        self.zones.append(ZoneState(
                            uid=self._uid(), kind="caltrops", x=p.tx, y=p.ty,
                            radius=cc["radius"], timer=cc["dur"], max_timer=cc["dur"],
                            slow=cc["slow"], dps=cc["dps"],
                        ))
                    self._emit("impact", p.kind, (p.tx, p.ty), p.splash)
                else:
                    keep.append(p)
                continue

            # Homing projectile
            tgt = None
            if p.target_id is not None:
                for e in self.enemies:
                    if e.uid == p.target_id and e.hp > 0 and not e.untargetable:
                        tgt = e
                        p.tx, p.ty = e.x, e.y
                        break
            dx, dy = p.tx - p.x, p.ty - p.y
            d = math.hypot(dx, dy)
            step = p.speed * dt
            if d <= step + 0.12:
                if tgt is not None:
                    self._deal_damage(tgt, p.dmg, p.damage_type)
                    if p.shred > 0.0:
                        tgt.shred = min(p.shred_max, tgt.shred + p.shred) if p.kind == "papel" else max(tgt.shred, p.shred)
                        tgt.shred_timer = p.shred_dur
                    if p.poison_dps > 0.0:
                        replaced = False
                        for idx_p, (psrc, pdps, pdur) in enumerate(tgt.poisons):
                            if psrc == p.source_spot:
                                tgt.poisons[idx_p] = (p.source_spot, max(pdps, p.poison_dps), p.poison_dur)
                                replaced = True
                                break
                        if not replaced:
                            tgt.poisons.append((p.source_spot, p.poison_dps, p.poison_dur))
                self._emit("hit", p.kind, (p.tx, p.ty))
            else:
                p.x += dx / d * step
                p.y += dy / d * step
                keep.append(p)
        self.projectiles = keep

    # 6. Zones & Toro de Fuego
    def _step_zones(self, dt: float) -> None:
        keep: list[ZoneState] = []
        for z in self.zones:
            z.timer -= dt
            if z.timer <= 0.0:
                continue
            if z.kind == "toro":
                move = min(z.rem_dist, 3.8 * dt)
                z.dist = max(0.0, z.dist - move)
                z.rem_dist -= move
                px, py, _, _ = self.paths[z.path_idx].point_and_normal_at(z.dist)
                z.x, z.y = px, py
                for e in self.enemies:
                    if e.hp > 0 and not e.untargetable and not e.flying_effective and e.uid not in z.hit_ids:
                        if math.hypot(e.x - z.x, e.y - z.y) <= z.radius:
                            z.hit_ids.add(e.uid)
                            self._deal_damage(e, z.dmg, "phys")
                            if not e.is_boss:
                                e.dist = max(0.0, e.dist - z.knockback)
                if z.rem_dist > 0.01 and z.dist > 0.01:
                    keep.append(z)
                continue

            # Incense & caltrops affect ground foes
            for e in self.enemies:
                if e.hp <= 0 or e.untargetable:
                    continue
                if z.kind == "caltrops" and e.flying_effective:
                    continue
                if math.hypot(e.x - z.x, e.y - z.y) <= z.radius:
                    if z.slow > 0.0:
                        e.slow_factor = max(e.slow_factor, z.slow)
                        e.slow_timer = max(e.slow_timer, 0.25)
                    if z.dps > 0.0:
                        self._deal_damage(e, z.dps * dt, "phys", count_contract=False)
            keep.append(z)
        self.zones = keep

    # 7. Powers
    def _step_powers(self, dt: float) -> None:
        for k in self.power_cds:
            if self.power_cds[k] > 0.0:
                self.power_cds[k] = max(0.0, self.power_cds[k] - dt)

    # 8. Unique Boss Mechanics
    def _step_bosses(self, dt: float) -> None:
        if self.boss is None or self.boss.hp <= 0.0:
            return
        b = self.boss

        # ---------- BOSS 1: Xolo-Gusano, the Dune Devourer ----------
        if b.kind == "xolo_gusano":
            cfg = BOSSES["xolo_gusano"]
            if b.phase == 1 and b.hp <= b.max_hp * 0.50:
                b.phase = 2
                self._emit("boss_phase", "xolo_gusano", 2, (b.x, b.y))

            b.boss_cycle_timer -= dt
            if b.buried:
                if b.boss_cycle_timer <= 0.0:
                    # Erupt! Tremor + bury nearby towers + spit minions
                    b.buried = False
                    b.boss_cycle_timer = float(cfg["surfaced_dur_p2"] if b.phase == 2 else cfg["surfaced_dur_p1"])
                    b.devour_cd = 1.5
                    for t in self.towers.values():
                        if math.hypot(t.x - b.x, t.y - b.y) <= float(cfg["tremor_radius"]):
                            t.buried_layers = int(cfg["bury_taps"])
                            t.buried_timer = float(cfg["bury_timeout"])
                    spit_kind = "armadillo" if b.phase == 2 else "scarab"
                    spit_cnt = 2 if b.phase == 2 else 3
                    p = self.paths[b.path_idx]
                    for i in range(spit_cnt):
                        d = min(p.total_len - 0.5, max(0.2, b.dist + (i - 1) * 0.3))
                        self._spawn_enemy(spit_kind, b.path_idx, dist=d, is_summon=True)
                    self._emit("boss_surface", "xolo_gusano", (b.x, b.y))
            else:
                b.devour_cd -= dt
                if b.devour_cd <= 0.0:
                    b.devour_cd = float(cfg["devour_cd"])
                    cands = [s for s in self.soldiers if not s.dead and s.hp > 0 and math.hypot(s.x - b.x, s.y - b.y) <= float(cfg["devour_radius"])]
                    if cands:
                        victim = cands[0]
                        victim.hp = -999.0
                        self._emit("boss_devour", (victim.x, victim.y))
                if b.boss_cycle_timer <= 0.0:
                    b.buried = True
                    b.boss_cycle_timer = float(cfg["buried_dur_p2"] if b.phase == 2 else cfg["buried_dur_p1"])
                    self._emit("boss_burrow", (b.x, b.y))

        # ---------- BOSS 2: El Charro Negro, Collector of Debts ----------
        elif b.kind == "charro_negro":
            cfg = BOSSES["charro_negro"]
            if b.phase == 1 and b.hp <= b.max_hp * 0.50:
                b.phase = 2
                b.invuln_timer = 1.5
                b.unblockable = False
                b.base_speed = float(cfg["foot_speed"])
                cab = self._spawn_enemy("caballo", b.path_idx, dist=b.dist, is_summon=True)
                b.caballo_id = cab.uid
                self._emit("boss_phase", "charro_negro", 2, (b.x, b.y))

            # Phase 1 trample
            if b.phase == 1:
                for uid_k in list(b.trample_cds.keys()):
                    b.trample_cds[uid_k] -= dt
                    if b.trample_cds[uid_k] <= 0.0:
                        del b.trample_cds[uid_k]
                for s in self.soldiers:
                    if not s.dead and s.hp > 0 and s.uid not in b.trample_cds:
                        if math.hypot(s.x - b.x, s.y - b.y) <= 0.65:
                            s.hp -= float(cfg["trample_dmg"])
                            b.trample_cds[s.uid] = 1.2
                            self._emit("trample", (s.x, s.y))

                # Serenata Maldita at 25/50/75%
                if b.serenata_timer > 0.0:
                    b.serenata_timer -= dt
                elif b.serenata_idx < len(cfg["serenata_stops"]):
                    frac = b.dist / max(1.0, self.paths[b.path_idx].total_len)
                    if frac >= cfg["serenata_stops"][b.serenata_idx]:
                        b.serenata_idx += 1
                        b.serenata_timer = float(cfg["serenata_dur"])
                        for t in self.towers.values():
                            if math.hypot(t.x - b.x, t.y - b.y) <= float(cfg["serenata_radius"]):
                                t.hex_timer = max(t.hex_timer, float(cfg["serenata_dur"]))
                        self._emit("serenata", (b.x, b.y), float(cfg["serenata_radius"]))

            # Phase 2 summoning calaca_debtors
            if b.phase == 2:
                b.summon_cd -= dt
                if b.summon_cd <= 0.0:
                    b.summon_cd = float(cfg["summon_cd"])
                    p = self.paths[b.path_idx]
                    for i in range(3):
                        d = min(p.total_len - 0.5, max(0.2, b.dist + (i - 1) * 0.25))
                        self._spawn_enemy("calaca_debtor", b.path_idx, dist=d, is_summon=True)
                    self._emit("boss_summon", (b.x, b.y))

            # Soul Contract cycle
            if self.contract_spot is not None:
                self.contract_timer -= dt
                if self.contract_spot not in self.towers:
                    self.contract_spot = None
                elif self.contract_timer <= 0.0:
                    spot_k = self.contract_spot
                    self.contract_spot = None
                    self._apply_contract_penalty(spot_k)
            else:
                b.contract_cd -= dt
                if b.contract_cd <= 0.0 and self.towers:
                    b.contract_cd = float(cfg["contract_cd"])
                    target_t = max(self.towers.values(), key=lambda tw: (tw.total_spent, tw.tier))
                    self.contract_spot = target_t.spot_idx
                    self.contract_timer = float(cfg["contract_dur"])
                    self.contract_dmg = 0.0
                    self.contract_threshold = float(cfg["contract_dmg_p2"] if b.phase == 2 else cfg["contract_dmg_p1"])
                    self._emit("contract_start", (target_t.x, target_t.y))

        # ---------- BOSS 3: Mictlantecuhtli, Lord of Mictlan ----------
        elif b.kind == "mictlantecuhtli":
            self._step_boss3(b, dt)

        # ---------- BOSS 4: Reina Catrina, Empress of the Fiesta ----------
        elif b.kind == "reina_catrina":
            self._step_boss4(b, dt)

    def _apply_contract_penalty(self, spot_idx: int) -> None:
        t = self.towers.get(spot_idx)
        if t is None:
            return
        if t.spec is not None:
            t.spec = None
            t.skill_ranks = [0, 0]
            t.tier = 3
            self._sync_tower_soldiers(t)
        elif t.tier > 1:
            t.tier -= 1
            if t.ttype == "barracks":
                self._sync_tower_soldiers(t)
        else:
            self.towers.pop(spot_idx, None)
            removed = {s.uid for s in self.soldiers if s.tower_spot == spot_idx}
            for e in self.enemies:
                if e.blocked_by in removed:
                    e.blocked_by = None
            self.soldiers = [s for s in self.soldiers if s.tower_spot != spot_idx]
        self._emit("contract_fail", (t.x, t.y))

    # ------------------------------------------------------------------
    # Map hazards (levels' "hazards" list) -- see HAZARDS_API.md
    # ------------------------------------------------------------------
    def _init_hazards(self) -> list[dict]:
        self._pad_map: dict[int, float] = {}
        self._rubble_spots: set[int] = set()
        self._rubble_costs: dict[int, int] = {}
        out: list[dict] = []
        for hd in self.level_def.get("hazards", []):
            kind = hd["kind"]
            h: dict = {"kind": kind}
            if kind == "dust_storm":
                h.update(
                    first=float(hd["first"]), period=float(hd["period"]), duration=float(hd["duration"]),
                    warn=float(hd.get("warn", 2.0)), range_mult=float(hd.get("range_mult", 0.7)),
                    start_in=float(hd["first"]), warning=False, warn_left=0.0, active=False, t_left=0.0,
                )
            elif kind == "quicksand":
                tiles = [tuple(t) for t in hd["tiles"]]
                h.update(tiles=tiles, tile_set=set(tiles), speed_mult=float(hd.get("speed_mult", 0.55)))
            elif kind == "spirit_portal":
                pidx = int(hd.get("path", 0))
                p = self.paths[pidx]
                ec, er = hd["enter"]
                xc, xr = hd["exit"]
                e_d = p.nearest_point(ec + 0.5, er + 0.5)[3]
                x_d = p.nearest_point(xc + 0.5, xr + 0.5)[3]
                h.update(
                    path=pidx, enter=(ec, er), exit=(xc, xr),
                    enter_xy=(ec + 0.5, er + 0.5), exit_xy=(xc + 0.5, xr + 0.5),
                    enter_dist=e_d, exit_dist=x_d,
                    pulse_enter=0.0, pulse_exit=0.0, used=0,
                )
            elif kind == "restless_graves":
                graves = []
                for g in hd["graves"]:
                    gp, gc, gr = int(g[0]), int(g[1]), int(g[2])
                    gdist = self.paths[gp].nearest_point(gc + 0.5, gr + 0.5)[3]
                    graves.append({"path": gp, "tile": (gc, gr), "x": gc + 0.5, "y": gr + 0.5,
                                   "dist": gdist, "warn": 0.0, "erupt": 0.0})
                h.update(
                    first=float(hd["first"]), period=float(hd["period"]), count=int(hd["count"]),
                    warn=float(hd.get("warn", 2.0)), spawn=str(hd.get("spawn", "calaca_debtor")),
                    per_grave=int(hd.get("per_grave", 1)),
                    graves=graves, next_in=float(hd["first"]), warning=False, warn_left=0.0, _rot=0,
                )
            elif kind == "blessed_pad":
                pads = [int(i) for i in hd["pads"]]
                dm = float(hd.get("dmg_mult", 1.25))
                h.update(pads=pads, dmg_mult=dm)
                for i in pads:
                    self._pad_map[i] = dm
            elif kind == "haunting":
                h.update(
                    first=float(hd["first"]), period=float(hd["period"]), duration=float(hd["duration"]),
                    warn=float(hd.get("warn", 1.5)), next_in=float(hd["first"]),
                    state="idle", warning=False, warn_left=0.0, active=False, t_left=0.0, spot=-1,
                )
            elif kind == "marigold_breeze":
                h.update(
                    first=float(hd["first"]), period=float(hd["period"]), duration=float(hd["duration"]),
                    warn=float(hd.get("warn", 2.0)), speed_mult=float(hd.get("speed_mult", 1.30)),
                    start_in=float(hd["first"]), warning=False, warn_left=0.0, active=False, t_left=0.0,
                )
            elif kind == "marigold_bridge":
                tiles = [tuple(t) for t in hd["tiles"]]
                h.update(tiles=tiles, tile_set=set(tiles), heal_hps=float(hd.get("heal_hps", 25.0)))
            elif kind == "rubble_pad":
                spots = [int(i) for i in hd["spots"]]
                rcost = int(hd.get("cost", 75))
                h.update(spots=spots, cost=rcost)
                for i in spots:
                    self._rubble_spots.add(i)
                    self._rubble_costs[i] = rcost
            elif kind == "map_trap":
                h.update(
                    pos=tuple(hd["pos"]), target=tuple(hd["target"]),
                    radius=float(hd.get("radius", 1.8)), dmg=float(hd.get("dmg", 140.0)),
                    stun=float(hd.get("stun", 2.5)), cd=float(hd.get("cd", 22.0)),
                    cd_left=0.0, style=str(hd.get("style", "gong")),
                )
            elif kind == "aztec_calendar":
                h.update(
                    pos=tuple(hd["pos"]), period=float(hd.get("period", 14.0)),
                    timer=float(hd.get("period", 14.0)), phase="sun",
                )
            elif kind == "colosseum_bull":
                h.update(
                    first=float(hd.get("first", 8.0)), period=float(hd.get("period", 16.0)),
                    path=int(hd.get("path", 0)), dmg=float(hd.get("dmg", 120.0)),
                    push=float(hd.get("push", 1.2)), next_in=float(hd.get("first", 8.0)),
                    active_t=0.0, bx=0.0, by=0.0,
                )
            else:
                raise ValueError(f"unknown hazard kind {kind}")
            out.append(h)
        return out

    def _pad_mult(self, spot_idx: int) -> float:
        m = self._pad_map.get(spot_idx, 1.0)
        for h in self.hazards:
            if h["kind"] == "aztec_calendar" and h["phase"] == "jade":
                m *= 1.20
        return m

    def _calendar_tower_cd_mult(self) -> float:
        for h in self.hazards:
            if h["kind"] == "aztec_calendar" and h["phase"] == "sun":
                return 0.80
        return 1.0

    def _calendar_enemy_speed_mult(self) -> float:
        for h in self.hazards:
            if h["kind"] == "aztec_calendar" and h["phase"] == "obsidian":
                return 0.80
        return 1.0

    def _rubble_cost(self, spot_idx: int) -> int:
        return self._rubble_costs.get(spot_idx, 75)

    def clear_rubble(self, spot_idx: int) -> bool:
        if spot_idx not in self._rubble_spots:
            return False
        cost = self._rubble_cost(spot_idx)
        if self.gold < cost:
            return False
        self.gold -= cost
        self._rubble_spots.discard(spot_idx)
        for h in self.hazards:
            if h["kind"] == "rubble_pad" and spot_idx in h["spots"]:
                h["spots"].remove(spot_idx)
        sc, sr = self.spots[spot_idx]
        self._emit("build", "rubble", (sc + 0.5, sr + 0.5))
        return True

    def activate_map_trap(self, idx: int) -> bool:
        traps = [h for h in self.hazards if h["kind"] == "map_trap"]
        if not (0 <= idx < len(traps)):
            return False
        h = traps[idx]
        if h["cd_left"] > 0.0:
            return False
        h["cd_left"] = h["cd"]
        tx, ty = h["target"]
        rad = h["radius"]
        for e in self.enemies:
            if e.hp > 0.0 and not e.untargetable and math.hypot(e.x - tx, e.y - ty) <= rad:
                self._deal_damage(e, h["dmg"], "phys", count_contract=False)
                e.stun_timer = max(e.stun_timer, h["stun"])
        self._emit("toll" if h["style"] == "gong" else "firework", (tx, ty), rad)
        return True

    def _range_mult(self) -> float:
        m = 1.0
        for h in self.hazards:
            if h["kind"] == "dust_storm" and h["active"]:
                m *= h["range_mult"]
        return m

    def _quicksand_mult(self, x: float, y: float) -> float:
        for h in self.hazards:
            if h["kind"] == "quicksand" and (int(math.floor(x)), int(math.floor(y))) in h["tile_set"]:
                return h["speed_mult"]
        return 1.0

    def _breeze_speed_mult(self) -> float:
        m = 1.0
        for h in self.hazards:
            if h["kind"] == "marigold_breeze" and h["active"]:
                m *= h["speed_mult"]
        return m

    def _portal_check(self, e: EnemyState, prev_dist: float) -> None:
        if e.is_boss or e.portaled or not self.hazards:
            return
        for h in self.hazards:
            if h["kind"] == "spirit_portal" and h["path"] == e.path_idx:
                if prev_dist < h["enter_dist"] <= e.dist:
                    e.dist = h["exit_dist"] + (e.dist - h["enter_dist"])
                    e.portaled = True
                    h["pulse_enter"] = 1.0
                    h["pulse_exit"] = 1.0
                    h["used"] += 1
                    self._emit("portal_jump", h["enter_xy"], h["exit_xy"])
                    return

    def _step_hazards(self, dt: float) -> None:
        for h in self.hazards:
            k = h["kind"]
            if k == "dust_storm":
                if h["active"]:
                    h["t_left"] -= dt
                    if h["t_left"] <= 0.0:
                        h["active"] = False
                        h["t_left"] = 0.0
                        h["start_in"] = max(h["warn"] + 1.0, h["period"] - h["duration"])
                        self._emit("storm_end")
                else:
                    h["start_in"] -= dt
                    h["warning"] = h["start_in"] <= h["warn"]
                    h["warn_left"] = max(0.0, h["start_in"]) if h["warning"] else 0.0
                    if h["start_in"] <= 0.0:
                        h["active"] = True
                        h["warning"] = False
                        h["warn_left"] = 0.0
                        h["t_left"] = h["duration"]
                        self._emit("storm_start")
            elif k == "spirit_portal":
                h["pulse_enter"] = max(0.0, h["pulse_enter"] - dt / 0.8)
                h["pulse_exit"] = max(0.0, h["pulse_exit"] - dt / 0.8)
            elif k == "restless_graves":
                for g in h["graves"]:
                    if g["erupt"] > 0.0:
                        g["erupt"] = max(0.0, g["erupt"] - dt / 0.8)
                if h["warning"]:
                    h["warn_left"] -= dt
                    for g in h["graves"]:
                        if g["warn"] > 0.0:
                            g["warn"] = max(0.0, g["warn"] - dt)
                    if h["warn_left"] <= 0.0:
                        h["warning"] = False
                        h["warn_left"] = 0.0
                        for g in h["graves"]:
                            if g["warn"] <= 0.0 and g.get("armed"):
                                g["armed"] = False
                                g["erupt"] = 1.0
                                for _ in range(h["per_grave"]):
                                    en = self._spawn_enemy(h["spawn"], g["path"], dist=g["dist"], is_summon=True)
                                    en.revived_once = True   # grave skeletons do not reform
                                self._emit("grave_erupt", (g["x"], g["y"]))
                        h["next_in"] = max(h["warn"] + 1.0, h["period"])
                else:
                    h["next_in"] -= dt
                    if h["next_in"] <= h["warn"] and self._graves_have_targets(h):
                        # pick `count` graves, rotating deterministically through the list
                        n = len(h["graves"])
                        for j in range(min(h["count"], n)):
                            g = h["graves"][(h["_rot"] + j) % n]
                            g["warn"] = max(h["warn"], h["next_in"], 0.01)
                            g["armed"] = True
                        h["_rot"] = (h["_rot"] + h["count"]) % n
                        h["warning"] = True
                        h["warn_left"] = max(0.01, h["next_in"])
            elif k == "haunting":
                self._step_haunting(h, dt)
            elif k == "marigold_breeze":
                if h["active"]:
                    h["t_left"] -= dt
                    if h["t_left"] <= 0.0:
                        h["active"] = False
                        h["t_left"] = 0.0
                        h["start_in"] = max(h["warn"] + 1.0, h["period"] - h["duration"])
                        self._emit("breeze_end")
                else:
                    h["start_in"] -= dt
                    h["warning"] = h["start_in"] <= h["warn"]
                    h["warn_left"] = max(0.0, h["start_in"]) if h["warning"] else 0.0
                    if h["start_in"] <= 0.0:
                        h["active"] = True
                        h["warning"] = False
                        h["warn_left"] = 0.0
                        h["t_left"] = h["duration"]
                        self._emit("breeze_start")
            elif k == "marigold_bridge":
                heal = h["heal_hps"] * dt
                for e in self.enemies:
                    if e.hp > 0.0 and not e.is_boss and (int(math.floor(e.x)), int(math.floor(e.y))) in h["tile_set"]:
                        e.hp = min(e.max_hp, e.hp + heal)
            elif k == "map_trap":
                if h["cd_left"] > 0.0:
                    h["cd_left"] = max(0.0, h["cd_left"] - dt)
            elif k == "aztec_calendar":
                h["timer"] -= dt
                if h["timer"] <= 0.0:
                    h["timer"] = h["period"]
                    order = ("sun", "obsidian", "jade")
                    h["phase"] = order[(order.index(h["phase"]) + 1) % 3]
            elif k == "colosseum_bull":
                p = self.paths[h["path"]]
                if h["active_t"] > 0.0:
                    prev_d = float(h.get("last_d", p.total_len))
                    h["active_t"] = max(0.0, h["active_t"] - dt)
                    prog = 1.0 - (h["active_t"] / 1.4)
                    d = min(p.total_len - 0.3, max(0.3, p.total_len * (1.0 - prog)))
                    bx, by, _, _ = p.point_and_normal_at(d)
                    h["bx"], h["by"] = bx, by
                    h["last_d"] = d
                    lo_d = 0.0 if h["active_t"] <= 0.0 else d - 0.7
                    hi_d = prev_d + 0.7
                    hit_ids: set[int] = h.setdefault("hit_ids", set())
                    for e in self.enemies:
                        if (
                            e.uid not in hit_ids
                            and e.hp > 0.0
                            and e.path_idx == h["path"]
                            and not e.flying_effective
                            and not e.untargetable
                            and lo_d <= e.dist <= hi_d
                        ):
                            hit_ids.add(e.uid)
                            self._deal_damage(e, h["dmg"], "phys", count_contract=False)
                            e.dist = max(0.2, e.dist - h["push"])
                            if e.blocked_by is not None:
                                e.blocked_by = None
                            ex, ey, enx, eny = p.point_and_normal_at(e.dist)
                            e.x = ex + enx * e.lat_off
                            e.y = ey + eny * e.lat_off
                            self._emit("trample", (e.x, e.y))
                else:
                    h["next_in"] -= dt
                    if h["next_in"] <= 0.0:
                        h["next_in"] = h["period"]
                        h["active_t"] = 1.4
                        h["last_d"] = p.total_len
                        h["hit_ids"] = set()
                        bx, by, _, _ = p.point_and_normal_at(p.total_len - 0.3)
                        h["bx"], h["by"] = bx, by
                        self._emit("lasso", (bx, by))

    @staticmethod
    def _graves_have_targets(h: dict) -> bool:
        return bool(h["graves"])

    def _step_haunting(self, h: dict, dt: float) -> None:
        st = h["state"]
        tw = self.towers.get(h["spot"]) if h["spot"] >= 0 else None
        if st in ("warn", "spooked") and tw is None:
            st = h["state"] = "idle"
            h["warning"] = h["active"] = False
            h["spot"] = -1
            h["next_in"] = h["period"]
        if st == "idle":
            h["next_in"] -= dt
            if h["next_in"] <= 0.0 and self.towers:
                spots = sorted(self.towers.keys())
                pick = spots[self.rng.randrange(len(spots))]
                tw = self.towers[pick]
                h["spot"] = pick
                h["state"] = "warn"
                h["warning"] = True
                h["warn_left"] = h["warn"]
                tw.spook_warn = h["warn"]
                self._emit("haunt_warn", (tw.x, tw.y))
        elif st == "warn":
            h["warn_left"] -= dt
            if tw is not None and tw.spook_warn <= 0.0 and tw.spooked_timer <= 0.0 and h["warn_left"] > 0.0:
                # calmed early during the warning
                h["state"] = "idle"
                h["warning"] = False
                h["warn_left"] = 0.0
                h["spot"] = -1
                h["next_in"] = h["period"]
            elif h["warn_left"] <= 0.0 and tw is not None:
                h["state"] = "spooked"
                h["warning"] = False
                h["warn_left"] = 0.0
                h["active"] = True
                h["t_left"] = h["duration"]
                tw.spook_warn = 0.0
                tw.spooked_timer = h["duration"]
                self._emit("haunt_start", (tw.x, tw.y))
        elif st == "spooked":
            h["t_left"] = tw.spooked_timer if tw is not None else 0.0
            if tw is None or tw.spooked_timer <= 0.0:
                h["state"] = "idle"
                h["active"] = False
                h["t_left"] = 0.0
                h["spot"] = -1
                h["next_in"] = h["period"]

    def calm_tower(self, spot_idx: int) -> bool:
        """Player tap: calm a spooked (or about-to-be-spooked) tower (haunting hazard)."""
        t = self.towers.get(spot_idx)
        if t is None or (t.spooked_timer <= 0.0 and t.spook_warn <= 0.0):
            return False
        t.spooked_timer = 0.0
        t.spook_warn = 0.0
        self._emit("calm", (t.x, t.y))
        return True

    def cleanse_tower(self, spot_idx: int) -> bool:
        """Player tap: cleanse a silenced tower; clears the whole Book of Names group (Boss 3)."""
        t = self.towers.get(spot_idx)
        if t is None or t.silenced_timer <= 0.0:
            return False
        gid = t.silence_id
        for tw in self.towers.values():
            if tw.silenced_timer > 0.0 and tw.silence_id == gid:
                tw.silenced_timer = 0.0
        self._emit("cleanse", (t.x, t.y))
        return True

    # ------------------------------------------------------------------
    # Boss 3: Mictlantecuhtli (Nine Rivers / Book of Names / Mask Shatter)
    # ------------------------------------------------------------------
    def _init_boss3(self, b: EnemyState, cfg: dict) -> None:
        self.boss3 = {
            "phase": 1,
            "invuln": 0.0,
            "exposed": 0.0,            # >0 after mask shatter: boss takes +35% damage
            "shatter_pulse": 0.0,      # 1.0 -> 0.0 over ~1s when the mask shatters (render burst)
            "rivers_timer": float(cfg["rivers_first"]),
            "rivers": {"warn": 0.0, "warn_max": float(cfg["rivers_warn"]), "x": b.x, "y": b.y,
                       "radius": float(cfg["rivers_radius"]), "uids": [], "pulse": 0.0},
            "book_timer": float(cfg["book_first"]),
            "book": {"warn": 0.0, "warn_max": float(cfg["book_warn"]), "active": False, "t_left": 0.0,
                     "x": 0.0, "y": 0.0, "radius": float(cfg["book_radius_p1"]), "spot": -1, "spots": [],
                     "id": 0, "last_spot": -1},
            "summon_timer": float(cfg["summon_cd"]),
        }

    def _step_boss3(self, b: EnemyState, dt: float) -> None:
        cfg = BOSSES["mictlantecuhtli"]
        st = self.boss3
        if st is None:
            return
        st["invuln"] = b.invuln_timer
        if st["exposed"] > 0.0 and b.invuln_timer <= 0.0:
            st["exposed"] = max(0.0, st["exposed"] - dt)
        if st["shatter_pulse"] > 0.0:
            st["shatter_pulse"] = max(0.0, st["shatter_pulse"] - dt)

        # ----- Phase 2: the mask shatters at 50% HP -----
        if b.phase == 1 and b.hp <= b.max_hp * 0.50:
            b.phase = 2
            st["phase"] = 2
            b.invuln_timer = float(cfg["shatter_invuln"])
            b.base_speed = float(cfg["p2_speed"])
            b.armor = float(cfg["p2_armor"])
            b.mr = float(cfg["p2_mr"])
            st["exposed"] = float(cfg["exposed_dur"])
            st["shatter_pulse"] = 1.0
            st["rivers_timer"] = min(st["rivers_timer"], 6.0)
            st["book_timer"] = min(st["book_timer"], 8.0)
            p = self.paths[b.path_idx]
            for i in range(int(cfg["shatter_spirits"])):
                d = min(p.total_len - 0.5, max(0.2, b.dist + (i - 1) * 0.35))
                self._spawn_enemy(cfg["summon_kind"], b.path_idx, dist=d, is_summon=True)
            self._emit("boss_phase", "mictlantecuhtli", 2, (b.x, b.y))
        p2 = (b.phase == 2)

        # ----- Nine Rivers: drag the strongest nearby blockers away -----
        rv = st["rivers"]
        if rv["warn"] > 0.0:
            rv["x"], rv["y"] = b.x, b.y
            rv["warn"] -= dt
            if rv["warn"] <= 0.0:
                rv["warn"] = 0.0
                rv["pulse"] = 1.0
                reach = float(cfg["rivers_radius"]) * 1.15
                for uid in rv["uids"]:
                    for s in self.soldiers:
                        if s.uid == uid and not s.dead and s.hp > 0.0 and math.hypot(s.x - b.x, s.y - b.y) <= reach:
                            for e in self.enemies:
                                if e.blocked_by == s.uid:
                                    e.blocked_by = None
                            s.engaged_id = None
                            s.x, s.y = s.home_x, s.home_y
                            s.stun_timer = float(cfg["rivers_stun"])
                            self._emit("rivers_pull", (s.x, s.y))
                rv["uids"] = []
                st["rivers_timer"] = float(cfg["rivers_cd_p2"] if p2 else cfg["rivers_cd_p1"])
        else:
            rv["pulse"] = max(0.0, rv["pulse"] - dt)
            st["rivers_timer"] -= dt
            if st["rivers_timer"] <= 0.0:
                n_t = int(cfg["rivers_targets_p2"] if p2 else cfg["rivers_targets_p1"])
                rad = float(cfg["rivers_radius"])
                near = [s for s in self.soldiers if not s.dead and s.hp > 0.0 and math.hypot(s.x - b.x, s.y - b.y) <= rad]
                near.sort(key=lambda s: (-s.max_hp, s.uid))
                if near:
                    rv["uids"] = [s.uid for s in near[:n_t]]
                    rv["warn"] = float(cfg["rivers_warn"])
                    rv["x"], rv["y"] = b.x, b.y
                    self._emit("rivers_warn", (b.x, b.y), rad)
                else:
                    st["rivers_timer"] = 3.0

        # ----- Book of Names: silence tower skills in an area until cleansed -----
        bk = st["book"]
        if bk["active"]:
            bk["t_left"] -= dt
            still = [t for t in self.towers.values() if t.silenced_timer > 0.0 and t.silence_id == bk["id"]]
            if not still or bk["t_left"] <= 0.0:
                for t in still:
                    t.silenced_timer = 0.0
                bk["active"] = False
                bk["t_left"] = 0.0
                bk["spots"] = []
                st["book_timer"] = float(cfg["book_cd_p2"] if p2 else cfg["book_cd_p1"])
            else:
                bk["spots"] = [t.spot_idx for t in still]
        elif bk["warn"] > 0.0:
            bk["warn"] -= dt
            if bk["warn"] <= 0.0:
                bk["warn"] = 0.0
                self._silence_seq += 1
                bk["id"] = self._silence_seq
                hit = [t for t in self.towers.values()
                       if math.hypot(t.x - bk["x"], t.y - bk["y"]) <= bk["radius"]]
                if hit:
                    for t in hit:
                        t.silenced_timer = float(cfg["book_dur"])
                        t.silence_id = bk["id"]
                    bk["active"] = True
                    bk["t_left"] = float(cfg["book_dur"])
                    bk["spots"] = [t.spot_idx for t in hit]
                    self._emit("book_silence", (bk["x"], bk["y"]), bk["radius"])
                else:
                    st["book_timer"] = 4.0
        else:
            st["book_timer"] -= dt
            if st["book_timer"] <= 0.0:
                if self.towers:
                    cands = [t for t in self.towers.values() if t.spec is not None] or list(self.towers.values())
                    alt = [t for t in cands if t.spot_idx != bk["last_spot"]]
                    cands = alt or cands
                    tgt = max(cands, key=lambda t: (t.total_spent, -t.spot_idx))
                    bk["spot"] = tgt.spot_idx
                    bk["last_spot"] = tgt.spot_idx
                    bk["x"], bk["y"] = tgt.x, tgt.y
                    bk["radius"] = float(cfg["book_radius_p2"] if p2 else cfg["book_radius_p1"])
                    bk["warn"] = float(cfg["book_warn"])
                    self._emit("book_warn", (tgt.x, tgt.y), bk["radius"])
                else:
                    st["book_timer"] = 3.0

        # ----- Phase 2 spirit summons -----
        if p2:
            st["summon_timer"] -= dt
            if st["summon_timer"] <= 0.0:
                st["summon_timer"] = float(cfg["summon_cd"])
                p = self.paths[b.path_idx]
                for i in range(int(cfg["summon_count"])):
                    d = min(p.total_len - 0.5, max(0.2, b.dist + (i - 0.5) * 0.4))
                    self._spawn_enemy(cfg["summon_kind"], b.path_idx, dist=d, is_summon=True)
                self._emit("boss_summon", (b.x, b.y))

    # ------------------------------------------------------------------
    # Boss 4: Reina Catrina (Marigold Waltz / Fiesta Encore / Confetti Barrage)
    # ------------------------------------------------------------------
    def _init_boss4(self, b: EnemyState, cfg: dict) -> None:
        self.boss4 = {
            "phase": 1,
            "waltz_timer": float(cfg["waltz_first"]),
            "waltz_pulse": 0.0,
            "encore_timer": float(cfg["encore_first"]),
            "encore_warn": 0.0,
            "encore_spot": -1,
            "confetti_timer": float(cfg["confetti_cd"]),
            "confetti_pulse": 0.0,
            "summon_timer": float(cfg["summon_cd"]),
        }

    def _step_boss4(self, b: EnemyState, dt: float) -> None:
        cfg = BOSSES["reina_catrina"]
        st = self.boss4
        if st is None:
            return

        # Phase 2: Grand Finale at 50% HP
        if b.phase == 1 and b.hp <= b.max_hp * 0.50:
            b.phase = 2
            st["phase"] = 2
            b.invuln_timer = float(cfg["shatter_invuln"])
            b.base_speed = float(cfg["p2_speed"])
            p = self.paths[b.path_idx]
            for idx, kind in enumerate(("alebrije", "alebrije", "cempasuchil_wraith")):
                d = min(p.total_len - 0.5, max(0.2, b.dist + (idx - 1) * 0.35))
                self._spawn_enemy(kind, b.path_idx, dist=d, is_summon=True)
            self._emit("boss_phase", "reina_catrina", 2, (b.x, b.y))
        p2 = (b.phase == 2)

        # Marigold Waltz: heals nearby enemies
        st["waltz_pulse"] = max(0.0, st["waltz_pulse"] - dt)
        st["waltz_timer"] -= dt
        if st["waltz_timer"] <= 0.0:
            st["waltz_timer"] = float(cfg["waltz_cd_p2"] if p2 else cfg["waltz_cd_p1"])
            st["waltz_pulse"] = 1.0
            rad = float(cfg["waltz_radius"])
            heal = float(cfg["waltz_heal"])
            for e in self.enemies:
                if e.hp > 0.0 and not e.is_boss and math.hypot(e.x - b.x, e.y - b.y) <= rad:
                    e.hp = min(e.max_hp, e.hp + heal)
            self._emit("boss_waltz", (b.x, b.y), rad)

        # Fiesta Encore: telegraphed charm disabling highest-investment tower
        if st["encore_warn"] > 0.0:
            st["encore_warn"] -= dt
            if st["encore_warn"] <= 0.0:
                st["encore_warn"] = 0.0
                tgt = self.towers.get(st["encore_spot"])
                if tgt is not None:
                    tgt.hex_timer = max(tgt.hex_timer, float(cfg["encore_dur"]))
                    self._emit("boss_encore", (tgt.x, tgt.y))
                st["encore_spot"] = -1
                st["encore_timer"] = float(cfg["encore_cd_p2"] if p2 else cfg["encore_cd_p1"])
        else:
            st["encore_timer"] -= dt
            if st["encore_timer"] <= 0.0:
                if self.towers:
                    tgt = max(self.towers.values(), key=lambda t: (t.total_spent, -t.spot_idx))
                    st["encore_spot"] = tgt.spot_idx
                    st["encore_warn"] = float(cfg["encore_warn"])
                else:
                    st["encore_timer"] = 3.0

        # Phase 2: Confetti Barrage + Alebrije summons
        st["confetti_pulse"] = max(0.0, st["confetti_pulse"] - dt)
        if p2:
            st["confetti_timer"] -= dt
            if st["confetti_timer"] <= 0.0:
                st["confetti_timer"] = float(cfg["confetti_cd"])
                st["confetti_pulse"] = 1.0
                rad = float(cfg["confetti_radius"])
                for s in self.soldiers:
                    if not s.dead and s.hp > 0.0 and math.hypot(s.x - b.x, s.y - b.y) <= rad:
                        s.stun_timer = max(s.stun_timer, float(cfg["confetti_stun"]))
                        s.hp = max(0.0, s.hp - float(cfg["confetti_dmg"]))
                        if s.hp <= 0.0:
                            s.dead = True
                self._emit("boss_confetti", (b.x, b.y), rad)

            st["summon_timer"] -= dt
            if st["summon_timer"] <= 0.0:
                st["summon_timer"] = float(cfg["summon_cd"])
                p = self.paths[b.path_idx]
                for i in range(2):
                    d = min(p.total_len - 0.5, max(0.2, b.dist + (i - 0.5) * 0.4))
                    self._spawn_enemy("alebrije", b.path_idx, dist=d, is_summon=True)
                self._emit("boss_summon", (b.x, b.y))

    # 9. Cleanup Dead Enemies (rewards, revive, split)
    def _cleanup_dead(self) -> None:
        alive: list[EnemyState] = []
        new_spawns: list[EnemyState] = []
        for e in self.enemies:
            if e.hp > 0.0 or e.revive_pending:
                alive.append(e)
                continue
            # Clear soldier blockers
            if e.blocked_by is not None:
                for s in self.soldiers:
                    if s.uid == e.blocked_by:
                        s.engaged_id = None
                e.blocked_by = None

            # Leaked off map
            if e.hp <= -5000.0:
                continue

            # Calaca Debtor revive once unless killed by magic
            if e.kind == "calaca_debtor" and not e.revived_once and e.last_hit_type != "magic":
                e.revive_pending = True
                e.revive_timer = 3.0
                e.hp = 1.0
                alive.append(e)
                self._emit("debtor_down", (e.x, e.y))
                continue

            self.gold += e.gold
            self._emit("death", e.kind, e.gold, (e.x, e.y))

            # Saguaro Golem split into 2 Cactlings
            if e.kind == "saguaro_golem":
                p = self.paths[e.path_idx]
                for off in (-0.18, 0.18):
                    d = min(p.total_len - 0.3, max(0.0, e.dist + off))
                    c = self._spawn_enemy("cactling", e.path_idx, dist=d, is_summon=True)
                    new_spawns.append(c)

            if e.is_boss and self.boss and e.uid == self.boss.uid:
                self.contract_spot = None
                self.boss = None
                if self.boss3 is not None:
                    for tw in self.towers.values():
                        tw.silenced_timer = 0.0
                    self.boss3 = None
                self._emit("boss_die", e.kind, (e.x, e.y))

        # Note: _spawn_enemy appended new_spawns directly to self.enemies, so merge carefully
        self.enemies = alive + [ns for ns in new_spawns if ns not in alive]

    # 10. Victory / Defeat Check
    def _check_victory_defeat(self) -> None:
        if self.lives <= 0:
            self.state = "lost"
            return
        if self.wave_idx >= self.waves_total and self.wave_spawning_done:
            if not self.enemies:
                self.state = "won"
                self._emit("win", self.stars())

    def stars(self) -> int:
        if self.challenge is not None:
            return 1 if self.lives > 0 else 0
        return stars_for_lives(self.lives, self.difficulty)
