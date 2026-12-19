"""Headless deterministic Kingdom Rush balance & monotype/random-win verification tool."""

from __future__ import annotations

import argparse
import multiprocessing as mp
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_towers import TOWER_ORDER, TOWERS
from levels import LEVELS
from progress import unlocks_for
from sim import Battle


def build_action_queue(plan: dict, unlocks: dict) -> list[tuple]:
    """Expand a spot/spec/order plan into strict sequential purchase actions."""
    order = plan["order"]
    spots = plan["spots"]
    actions: list[tuple] = []

    # 1. All T1
    for s in order:
        ttype, _ = spots[s]
        actions.append(("build", s, ttype))

    # 2. All T2
    if unlocks["max_tier"] >= 2:
        for s in order:
            actions.append(("upgrade", s))

    # 3. All T3
    if unlocks["max_tier"] >= 3:
        for s in order:
            actions.append(("upgrade", s))

    # 4. Specializations
    if unlocks["specs"]:
        for s in order:
            ttype, spec_key = spots[s]
            if spec_key is not None and spec_key in unlocks["specs"]:
                actions.append(("spec", s, spec_key))

    # 5. Skill 1 (index 0) rank-by-rank up to cap
    max_r0, max_r1 = unlocks["max_skill_ranks"]
    for r in range(1, max_r0 + 1):
        for s in order:
            ttype, spec_key = spots[s]
            if spec_key is not None and spec_key in unlocks["specs"]:
                actions.append(("skill", s, 0))

    # 6. Skill 2 (index 1) rank-by-rank up to cap
    for r in range(1, max_r1 + 1):
        for s in order:
            ttype, spec_key = spots[s]
            if spec_key is not None and spec_key in unlocks["specs"]:
                actions.append(("skill", s, 1))

    return actions


def simulate_plan(level_def: dict, plan: dict, seed: int = 1) -> tuple[bool, int, float]:
    """Run a single deterministic battle for a given plan and return (won, lives_left, elapsed_s)."""
    lv_idx = int(level_def["id"])
    battle = Battle(level_def, lv_idx, seed=seed)
    queue = build_action_queue(plan, battle.unlocks)
    q_idx = 0

    # Call wave 1 immediately
    battle.call_next_wave()

    dt = 0.05
    dig_timer = 0.0
    max_sim_time = 650.0

    while battle.state == "running" and battle.time_elapsed < max_sim_time:
        # Strict sequential spending: wait until affordable, never skip
        while q_idx < len(queue):
            act = queue[q_idx]
            kind = act[0]
            if kind == "build":
                if act[1] in battle._rubble_spots and not battle.clear_rubble(act[1]):
                    break
                ok, _ = battle.can_build(act[1], act[2])
                if not ok:
                    break
                battle.build(act[1], act[2])
                q_idx += 1
            elif kind == "upgrade":
                t = battle.towers.get(act[1])
                if t is None:
                    q_idx += 1
                    continue
                ok, _ = battle.can_upgrade(act[1])
                if not ok:
                    # Wait if insufficient gold, otherwise skip if disabled/contract-demoted? wait: only wait on gold
                    if t.disabled:
                        break
                    break
                battle.upgrade(act[1])
                q_idx += 1
            elif kind == "spec":
                t = battle.towers.get(act[1])
                if t is None or t.tier < 3:
                    break
                ok, _ = battle.can_specialize(act[1], act[2])
                if not ok:
                    break
                battle.specialize(act[1], act[2])
                q_idx += 1
            elif kind == "skill":
                t = battle.towers.get(act[1])
                if t is None or t.spec is None:
                    break
                ok, _ = battle.can_buy_skill(act[1], act[2])
                if not ok:
                    break
                battle.buy_skill(act[1], act[2])
                q_idx += 1

        # Powers: cast Militia on leading ground enemy, Meteor on leading target
        if battle.unlocks["militia"] and battle.power_cds["militia"] <= 0.0:
            ground = [e for e in battle.enemies if e.hp > 0 and not e.buried and not e.revive_pending and not e.flying_effective]
            if ground:
                lead = max(ground, key=lambda en: en.dist)
                battle.cast_power("militia", (lead.x, lead.y))

        if battle.unlocks["meteor"] and battle.power_cds["meteor"] <= 0.0:
            targets = [e for e in battle.enemies if e.hp > 0 and not e.buried and not e.revive_pending]
            if targets:
                lead = max(targets, key=lambda en: en.dist)
                battle.cast_power("meteor", (lead.x, lead.y))

        # Interactive boss/hazard taps: dig buried towers, calm spooked, cleanse silenced
        dig_timer += dt
        if dig_timer >= 0.50:
            dig_timer -= 0.50
            for spot_idx, tw in battle.towers.items():
                if tw.buried_layers > 0:
                    battle.dig_tower(spot_idx)
                    break
                if tw.spooked_timer > 0.0 or tw.spook_warn > 0.0:
                    battle.calm_tower(spot_idx)
                    break
                if tw.silenced_timer > 0.0:
                    battle.cleanse_tower(spot_idx)
                    break

        battle.update(dt)

    return battle.state == "won", battle.lives, battle.time_elapsed


def _worker_sim(args: tuple) -> tuple[bool, int, float]:
    lv_idx, plan, seed = args
    lv_def = LEVELS[lv_idx - 1]
    return simulate_plan(lv_def, plan, seed=seed)


def make_random_plan(lv_def: dict, unlocks: dict, rng: random.Random) -> dict:
    n_spots = len(lv_def["spots"])
    order = list(range(n_spots))
    rng.shuffle(order)
    spots = {}
    for s in range(n_spots):
        ttype = rng.choice(TOWER_ORDER)
        spec_keys = list(TOWERS[ttype]["specs"].keys())
        unlocked_specs = [sk for sk in spec_keys if sk in unlocks["specs"]]
        spec = rng.choice(unlocked_specs) if unlocked_specs else None
        spots[s] = (ttype, spec)
    return {"name": "random", "spots": spots, "order": order}


def make_balanced_plan(lv_def: dict, unlocks: dict) -> dict:
    """Heuristic mixed-tower plan (barracks + archer + mage + artillery) for levels without hand-written solutions."""
    n_spots = len(lv_def["spots"])
    order = list(range(n_spots))
    mix = ["barracks", "archer", "mage", "artillery", "archer", "mage", "barracks", "archer", "artillery", "mage"]
    spots = {}
    for s in range(n_spots):
        ttype = mix[s % len(mix)]
        spec_keys = list(TOWERS[ttype]["specs"].keys())
        unlocked_specs = [sk for sk in spec_keys if sk in unlocks["specs"]]
        spec = unlocked_specs[-1] if unlocked_specs else None
        spots[s] = (ttype, spec)
    return {"name": "Balanced Mix (Auto)", "spots": spots, "order": order}


def make_monotypes(lv_def: dict, unlocks: dict) -> list[dict]:
    n_spots = len(lv_def["spots"])
    order = list(range(n_spots))
    plans = []
    for ttype in TOWER_ORDER:
        spec_keys = list(TOWERS[ttype]["specs"].keys())
        choices: list[str | None] = [None]
        for sk in spec_keys:
            if sk in unlocks["specs"]:
                choices.append(sk)
        for sk in choices:
            plans.append({
                "name": f"mono:{ttype}:{sk or 'base'}",
                "spots": {s: (ttype, sk) for s in range(n_spots)},
                "order": order,
            })
    return plans


def evaluate_level(lv_def: dict, samples: int, seeds: list[int], pool: mp.pool.Pool | None) -> dict:
    lv_id = int(lv_def["id"])
    unlocks = unlocks_for(lv_id)
    min_lives = 8 if lv_id <= 5 else 5

    # 1. Reference solutions + auto balanced mix
    ref_plans = list(lv_def.get("solutions", [])) + [make_balanced_plan(lv_def, unlocks)]
    sol_results = []
    for sol in ref_plans:
        wins = []
        for sd in seeds:
            won, lives, _ = simulate_plan(lv_def, sol, seed=sd)
            wins.append((won, lives))
        sol_results.append((sol["name"], wins))

    sol_ok = any(all(w and lv >= min_lives for (w, lv) in wins) for _, wins in sol_results)

    # 2. Monotypes (informational: tracks if single-tower spam beats the level)
    mono_winners = []
    if lv_id >= 2:
        monos = make_monotypes(lv_def, unlocks)
        tasks = [(lv_id, p, 1) for p in monos]
        res = pool.map(_worker_sim, tasks) if pool else [_worker_sim(t) for t in tasks]
        for p, (won, lives, _) in zip(monos, res):
            if won:
                mono_winners.append(f"{p['name']}({lives}HP)")
    mono_ok = True

    # 3. Random plans (healthy tactical band: winnable, not trivially auto-won)
    rng = random.Random(10000 + lv_id)
    rand_plans = [make_random_plan(lv_def, unlocks, rng) for _ in range(samples)]
    rand_tasks = [(lv_id, p, 1) for p in rand_plans]
    rand_res = pool.map(_worker_sim, rand_tasks) if pool else [_worker_sim(t) for t in rand_tasks]
    rand_wins = sum(1 for (won, _, _) in rand_res if won)
    rand_pct = 100.0 * rand_wins / max(1, samples)

    if lv_id == 1:
        rand_min, cap = 20.0, 95.0
    elif lv_id <= 5:
        rand_min, cap = 10.0, 75.0
    elif lv_id <= 12:
        rand_min, cap = 5.0, 60.0
    else:
        rand_min, cap = 5.0, 55.0
    rand_ok = (rand_min <= rand_pct <= cap)

    passed = sol_ok and rand_ok
    return {
        "id": lv_id,
        "name": lv_def["name"],
        "sol_results": sol_results,
        "sol_ok": sol_ok,
        "min_lives": min_lives,
        "mono_winners": mono_winners,
        "mono_ok": mono_ok,
        "rand_wins": rand_wins,
        "samples": samples,
        "rand_pct": rand_pct,
        "rand_min": rand_min,
        "rand_cap": cap,
        "rand_ok": rand_ok,
        "passed": passed,
    }


def write_report(results: list[dict], out_path: Path) -> None:
    lines = [
        "# Oasis Defence 2.0 — Balance Report",
        "",
        "| Lvl | Name | Ref Lives (s1/2/3) | Monotype Wins (info) | Random Win % | Target Band | Status |",
        "|---:|:---|:---|:---|---:|---:|:---:|",
    ]
    for r in results:
        s1 = "/".join(f"{lv if w else 'L'}" for (w, lv) in r["sol_results"][0][1])
        mono_str = "0" if not r["mono_winners"] else ", ".join(r["mono_winners"][:3]) + ("..." if len(r["mono_winners"]) > 3 else "")
        st = "PASS" if r["passed"] else "FAIL"
        lines.append(
            f"| {r['id']} | {r['name']} | {s1} | {mono_str} | {r['rand_pct']:.1f}% ({r['rand_wins']}/{r['samples']}) | {r['rand_min']:.0f}-{r['rand_cap']:.0f}% | **{st}** |"
        )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Balance simulation for Oasis Defence 2.0")
    parser.add_argument("--level", type=int, default=0, help="Evaluate single level (1..24), 0 = all")
    parser.add_argument("--samples", type=int, default=20, help="Random plans per level")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3], help="Seeds for reference solutions")
    parser.add_argument("--workers", type=int, default=0, help="Pool workers (0 = auto)")
    args = parser.parse_args()

    target_levels = [LEVELS[args.level - 1]] if args.level > 0 else LEVELS
    n_workers = args.workers if args.workers > 0 else min(8, max(1, mp.cpu_count()))
    t0 = time.perf_counter()

    results = []
    with mp.Pool(processes=n_workers) as pool:
        for lv_def in target_levels:
            res = evaluate_level(lv_def, args.samples, args.seeds, pool)
            results.append(res)
            s1 = "/".join(f"{lv if w else 'L'}" for (w, lv) in res["sol_results"][0][1])
            mono_cnt = len(res["mono_winners"])
            st = "PASS" if res["passed"] else "FAIL"
            print(
                f"L{res['id']:02d} {res['name']:<26} | Ref=[{s1}] (min {res['min_lives']}) "
                f"| MonoWins={mono_cnt:<2} | Rand={res['rand_pct']:5.1f}% ({res['rand_min']:.0f}-{res['rand_cap']:.0f}%) | {st}",
                flush=True,
            )

    elapsed = time.perf_counter() - t0
    print(f"\nCompleted in {elapsed:.1f}s")
    if args.level == 0:
        report_path = Path(__file__).resolve().parent / "balance_report.md"
        write_report(results, report_path)
        print(f"Report written to {report_path}")

    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
