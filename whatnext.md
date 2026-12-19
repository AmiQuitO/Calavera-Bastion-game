# Oasis Defence 2.0 — Next Steps, Bugfixes & Expansion Plan

## Part 1: Level, Scenery & Geometry Revamp Architecture (Reference)

### Map Geometry Archetypes (10 Distinct Shapes Across 24 Levels)
1. **Classic S-Curve (`L1`):** Single winding road with generous inner/outer bends (tutorial).
2. **Canyon Switchbacks (`L2`, `L13`):** Tight vertical or terraced hairpins between cliffs/pyramid steps.
3. **Converging Twin Arroyo (`L3`, `L9`):** Two side/top entrances merging into a single defended chokepoint.
4. **Central Island Loop (`L4`, `L15`, `L19`):** Road circles a central landmark (Saguaro Ridge, Aztec Sun Calendar, Coco Fountain) with inner & outer tower pads.
5. **Parallel PvZ Lanes (`L5`, `L21`):** Two parallel lanes with a mid-board crossover bridge or alternating wave routing.
6. **Twin-Gate Split (`L6`, `L8`, `L14`, `L20`):** Two separate exits at the bottom, each with its own *Ofrenda Gate* (forces split defense).
7. **Quad / 3-Side Crossroads (`L10`, `L18`):** Enemies enter from top, left, and right into a central killbox.
8. **Grand Cemetery / City Maze (`L7`, `L11`, `L23`):** Full-board themed grid (graveyard rows, elevated dual-ring city terraces).
9. **Serpentine Bridge / Abyss (`L17`, `L22`):** Long winding bridge crossing a river or chasm with limited high-ground islands.
10. **Colosseum Arena (`L23`):** Oval/circular *Plaza de Toros* ring where enemies march around the sand arena while charging bulls trigger.

### Authored Scenery & Unique Level Mechanics
- **Biome 1 — Marigold Desert (L1–L6):** Oasis pools, Saguaro cactus groves, Colorado-style red canyon cliffs & mesas. Mechanics: `dust_storm`, `quicksand`, `rubble_pad`.
- **Biome 2 — Panteon Night (L7–L12):** Cemeteries, stone tombs/mausoleums, giant spooky trees, candle shrines. Mechanics: `spirit_portal`, `restless_graves`, `rubble_pad`.
- **Biome 3 — Aztec Temples (L13–L18):** Aztec city plazas, stepped pyramids, jade rivers, cave mouths, Aztec Sun Calendar. Mechanics: `blessed_pad`, `haunting`, `aztec_calendar` (`sun`/`obsidian`/`jade`), `map_trap` (*Aztec Sun Gong*), `rubble_pad`.
- **Biome 4 — Ciudad de los Muertos (L19–L24):** Coco-inspired colonial town, plazas, lanterns, marigold rivers & bridges, *Plaza de Toros*. Mechanics: `marigold_breeze`, `marigold_bridge`, `colosseum_bull`, `map_trap` (*Fiesta Mortar*), `rubble_pad`.

---

## Part 2: Action Plan for New Conversation

### Step 1: Fix Critical `AttributeError: _damage_enemy` Crash (`sim.py`) — [DONE]
- Replaced nonexistent `self._damage_enemy(e, h["dmg"], "phys")` with `self._deal_damage(e, h["dmg"], "phys", count_contract=False)` in `activate_map_trap` (`sim.py:2082`) and `_step_hazards` for `colosseum_bull` (`sim.py:2230`).
- Verified zero remaining `_damage_enemy` calls across Python modules and passed headless simulation across all 24 levels (including `L14`, `L18`, `L22`, `L23`, `L24`).

### Step 2: Fix `ofrenda_gate` Alignment, Disconnected Roads & Entity Z-Order (`render.py`, `levels.py`, `art_world.py`) — [DONE]
1. **Fix Double `+0.5` Gate Offset (`render.py:245-248`):**
   - `PolyPath.__init__` (`sim.py:44`) already stores centered coordinates `(c + 0.5)` inside `p.pts`, so `p.pts[-1][0]` is e.g. `7.5`, NOT `7`.
   - `_build_background` currently computes `(exit_col + 0.5) * TILE`, shifting every gate **27 px (half a tile) to the right**. Change it to `exit_col * TILE`.
   - Also address `L9` and `L17`, where the exit sits at `col=9` (`513 px`) and `max(86, min(CANVAS_W - 86, ...))` clamps the gate back to `454 px` (`-59 px` offset): either bring those exits to `col <= 8` or adjust the last turn.
2. **Reconnect `L21` (*Mariachi Quarter*) Roads to Exit Gate (`levels.py`):**
   - Both horizontal PvZ lanes `(-1, 2) -> (10, 2)` and `(-1, 6) -> (10, 6)` currently exit off the right edge (`x=10`), leaving `ofrenda_gate` floating disconnected at the bottom right. Route both lane endings down to bottom exit(s) (`r=10`) inside `1 <= col <= 8`.
3. **Fix Banner & Gate Layering / Z-Order (`render.py`):**
   - Move `papel_banner` (plus top entrance trim/mask if needed) and the front archway of `ofrenda_gate` out of static `_bg_surface` and draw them in `draw_battle()` **after** `_draw_enemy` and projectiles, so enemies emerge from *under* the top banner and walk *into* the exit gate rather than rendering on top of them.

### Step 3: Multi-Path Strongly Pulsing Wave-Call Skull Icons (`render.py`, `scenes.py`) — [DONE]
- Replace the single hardcoded `paths[0][0]` skull button in `wave_call_button_pos` (`render.py:879`) and `handle_tap` (`scenes.py:917`) with support for **every** unique `path_idx` active in the upcoming wave (`battle.level_def["waves"][battle.wave_idx]`).
- Render a **strongly pulsing** skull icon (animated scale + double pulsing ring driven by `self.anim_time`) at each active spawn entrance, and allow tapping any of them to preview/call the next wave.

### Step 4: Fix Scenery/River Overlaps & Enrich Biome 2–4 Scenery (`levels.py`, `render.py`, `tools/validate_levels.py`) — [DONE]
1. **Fix Existing Map Collisions Found in Audit (`levels.py`):**
   - `L7` (*Candle Road*): `spooky_tree` at `(8.8, 7.5)` overlaps `spot#5@(8, 7)` — move tree to an unoccupied tile.
   - `L9` (*Weeping Canals*): river at `y=4.5` passes underneath `spot#1@(2, 4)` and `spot#3@(6, 4)` — reroute river band or move spots/add stone bridge islands.
   - `L17` (*Feathered Serpent Bridge*): river at `y=5.0` passes underneath `spot#1@(3, 4)`, `spot#2@(5, 4)`, `spot#4@(7, 4)`, `spot#7@(9, 5)`.
   - `L22` (*Catrina Promenade*): river at `y=5.0` passes underneath `spot#4@(4, 5)`.
2. **Enrich Authored Scenery in Biomes 2, 3 & 4 (`levels.py`, `render.py`):**
   - Add cohesive, dense handcrafted compositions (respecting roads, spots, and rivers):
     - **Biome 2 (*Panteon Night*):** multi-row tombstones forming real graveyards, stone mausoleums, clusters of gnarled spooky trees with hanging lanterns, roadside candle shrines.
     - **Biome 3 (*Aztec Temples*):** stepped pyramids, cobblestone plazas, carved totems, sun calendars, river banks, lush jungle framing around empty margins.
     - **Biome 4 (*Ciudad de los Muertos*):** dense colorful *Coco*-style neighborhoods, cobblestone town squares with fountains, rows of street lanterns, marigold rivers with bridges, and arena stands/railings around *Plaza de Toros* (`L23`).
3. **Automate Collision Checks (`tools/validate_levels.py`):**
   - Add validator checks ensuring no `scenery` item overlaps `spots` or `paths`, no `river` intersects `spots`, and every level's path exits reach the bottom edge (`r >= 9`) aligned with gate placement.

### Step 5: Code Audit Fixes & Technical Debt (`tools/balance_sim.py`, `sim.py`, `render.py`, `scenes.py`) — [DONE]
Execute these concrete fixes uncovered during the full-codebase audit:
1. **`tools/balance_sim.py` vs `rubble_pad` (`balance_sim.py:85-90`):**
   - On levels with `rubble_pad` (`L4`, `L8`, `L11`, `L17`, `L20`, `L23`), `can_build(spot, ...)` returns `False` when the pad is still blocked, which `simulate_plan` currently misinterprets as "wait for gold", stalling the build queue. Call `battle.clear_rubble(act[1])` before `can_build` whenever `act[1] in battle._rubble_spots`.
2. **`colosseum_bull` Charge Hit Timing & Position Sync (`sim.py:2212-2232`):**
   - Currently `colosseum_bull` deals all damage and knocks back `e.dist` once at the start of the charge (without updating `e.x, e.y` immediately), while the bull sprite runs across the arena over the next `1.4s`. Either sync enemy `(e.x, e.y)` immediately after knockback or trigger knockback/damage dynamically as the bull sweeps past enemies along `p`.
3. **Missing Visual FX in `BattleRenderer.ingest_sim_events` (`render.py:258-371`):**
   - Several emitted simulation events (`"firework"` from Fiesta Mortar, `"storm_start"`, `"breeze_start"`, `"haunt_warn"`, `"book_silence"`, `"xolo_blink"`, `"trample"`) currently produce no particles/rings in `ingest_sim_events`. Add crisp hand-drawn visual feedback for key hazards/abilities.
4. **Dead Code & Encoding Hygiene:**
   - Remove unused `_draw_glow` method in `render.py:399-411`.
   - Strip UTF-8 BOM (`\xef\xbb\xbf`) from the start of `scenes.py`.

### Step 6: Expansion Proposals (Backlog for Future Iterations) — [DONE]
- **Aztec Calendar HUD Indicator & Tooltip:** Display the active `aztec_calendar` phase bonus (*Sun*, *Obsidian*, *Jade*) clearly in the battle UI and show a concise explanation in the bottom info bar when tapped.
- **Wave Preview Per Path:** When tapping any pulsing spawn skull icon, highlight that specific path and list the enemies spawning on that lane in the bottom info card.
- **Biome Roster Guard in Validator:** Add an automated check in `tools/validate_levels.py` verifying strict biome enemy isolation on `L1–L23` and mixed finale waves on `L24`.

### Step 7: Final Verification Checklist — [DONE]
- Run `python tools/validate_levels.py` (all 24 levels, zero scenery/river/spot collisions, valid bottom exits).
- Run `python tools/smoke_test.py` (rasterization + UI screenshots).
- Run headless simulation stress test (`Battle` + `BattleRenderer`) across all 24 levels, exercising `map_trap`, `rubble_pad`, `aztec_calendar`, `colosseum_bull`, and all bosses.

---

## Part 3: Researched Ideas & Future Expansion Roadmap (Backlog)

Curated ideas inspired by proven modern Tower Defense designs (*Kingdom Rush*, *BTD6*, *Infinitode 2*, *GemCraft*) and *Día de los Muertos* / Mexican folklore, tailored to **Oasis Defence 2.0** (`data_towers.py`, `data_enemies.py`, `settings.py`, `progress.py`, `sim.py`, `render.py`, `scenes.py`).

> **Note:** Keep UI strings inside the game in **English** and avoid Unicode glyphs missing in `Segoe Print` (such as `★` — use `draw_star_poly` vector stars and `blit_text_centered` for tight pills/badges).

### A. Core Gameplay & Folklore Mechanics

1. **Ofrenda Ancestor Altar (Star-Based Meta-Progression — `progress.py`, `scenes.py`, `sim.py`):**
   - Put the new `MAX_TOTAL_STARS = 120` pool (`easy` 3★, `medium` 4★, `hard` 5★) to meaningful use.
   - Let players place collectible **Ofrenda Photographs** (ancestor portraits earned on campaign milestones/boss wins) on an altar screen and spend stars on a compact, refundable **Knowledge / Upgrade Tree** (6 small branches: *Calavera Archers*, *Calaca Cantina*, *Ofrenda Shrine*, *Cohetero Fireworks*, *Powers* `militia`/`meteor`, *Economy/Starting Gold*).
   - Keep upgrades optional/toggleable (or capped off in Challenge Modes) so `HARD` skill play remains intact.

2. **Playable Hero Unit (Kingdom Rush Style — `sim.py`, `art_world.py`, `scenes.py`):**
   - Add 1 movable Hero per level (chosen on the level preview card or unlocked by biome) with tap-to-move rally, auto-respawn on defeat, XP/level-up inside battle, and **1 active button**:
     - **Xolo Spirit Guide:** fast skirmisher that reveals cloaked foes (e.g., `bat_brujo` / `cloak_timer`), senses buried bonuses, and blinks across bends.
     - **El Mariachi:** ranged support whose melody aura speeds up adjacent towers' attack cadence.
     - **Luchador Champion:** heavy blocker who holds bosses (`xolo_gusano`, `charro_negro`, `mictlantecuhtli`, `reina_catrina`) with a ground-slam stun.
   - Bonus synergy: allow a **modular Alebrije companion** skin/spirit form that shifts color/trait based on which hero or biome is active.

3. **Per-Tower Targeting Priority (`sim.py`, `scenes.py`, `render.py`):**
   - Add a cycling target-mode pill (`FIRST` / `LAST` / `STRONG` / `CLOSE`) inside the radial tower upgrade menu.
   - Huge tactical payoff for *Musketeers* (`musketeers`), *La Catrina* (`catrina`), and *Paper Cutters* (`papel`), letting snipers focus elites/bosses while splash/slow towers thin the lead pack.

4. **Folklore Mini-Events & Interactive Props (`sim.py`, `render.py`, `levels.py`):**
   - **Chaneque / Alux Sprites:** rare mischievous sprite appears mid-wave on an open tile; tapping offers a small risk/reward trade (pay gold/corn offering → temporary tower fire-rate or gold blessing; ignore → harmless short prank like dusting a tower slow for 3s).
   - **Pan de Muerto Drops:** occasional glowing offering dropped by elites/pinatas (`pinata`) — tap to collect for instant blocker heal (*Calaca Cantina*), minor life restore, or small gold/cooldown boost.
   - **Cempasúchil Marigold Zones:** temporary petal safe-zones / trails (tied to powers or `marigold_breeze`) that reveal cloaked enemies and slightly cleanse hazards/debuffs on passing blockers.
   - **Fiesta Rhythm Surge (La Catrina / Mariachi Beat):** every N seconds, a brief visual/audio beat window pulses along the HUD/banner; casting `militia`/`meteor`, firing a `map_trap`, or calling a wave early during the pulse grants a bonus (extra dmg, shorter cooldown, or bonus gold).

### B. New Game Modes & Replayability

5. **Endless / Fiesta Freeplay Mode (`sim.py`, `scenes.py`, `progress.py`):**
   - Unlockable per biome or after clearing a level: infinite escalating waves with rotating enemy mixes and periodic boss gauntlets (*Xolo Gusano*, *Charro Negro*, *Mictlantecuhtli*, *Reina Catrina*).
   - Persist `best_endless_wave` per level in `save_data.json` and show a badge on the campaign map.

6. **Heroic & Iron Challenge Modes (`levels.py`, `sim.py`, `scenes.py`):**
   - Per-map optional challenge rules inspired by *Kingdom Rush*:
     - **Heroic:** fewer/harder waves, strict 1-life or tighter gold, specific wave pressure.
     - **Iron:** locked tower categories (e.g., no *Cohetero Fireworks* or no *Ofrenda Shrine*), single continuous wave surge, or no selling.
   - Reward with distinct vector medal/emblem icons on the campaign node (without breaking the 120-star scale).

7. **Battle Modifiers / Mutators (Risk/Reward — `settings.py`, `scenes.py`, `sim.py`):**
   - Optional pre-battle toggles on the level preview card (e.g., *Swift Spirits*, *Armored Parade*, *No Powers*, *Fragile Gate*) that stack a score/gold multiplier or cosmetic bragging-rights badge.

### C. UI, UX & Quality of Life (QOL)

8. **Ofrenda Codex / Bestiary & Tower Encyclopedia (`scenes.py`, `data_enemies.py`, `data_towers.py`) — [DONE]:**
   - Reuse the existing **36 enemies** (`ENEMIES`), **4 bosses** (`BOSSES`), **4 tower trees + 12 specs** (`TOWERS`), **2 powers** (`POWERS`), and **map hazard descriptions** to build a tabbed illustrated Codex screen accessible from the Title/Map.
   - Entries unlock automatically as the player encounters them and display real HP, speed, armor/MR, abilities, and biome icons alongside the procedural sprites.

9. **Floating Combat Text, Hit-Flash & Armor/MR Readability (`render.py`, `sim.py`) — [PARTIAL: Badges DONE, Text/Hit-Flash skipped]:**
   - *(Skipped per request)* Floating popups for crits, `+gold` bounties, early-call bonuses, trap hits, and enemy hit-flash.
   - *(Done)* Tiny shield/crystal icon badges on high-armor (`>= 25%`) vs. high-magic-resist (`>= 25%`) enemies & bosses, with shredded-armor orange tint.

10. **Wave-Call Bonus Preview & Post-Battle Tower Stats (`sim.py`, `render.py`, `scenes.py`) — [PARTIAL: Bonus Preview DONE, Tower Stats/MVP skipped]:**
    - *(Done)* Show exact early-call bonus gold (`+Xg`) and power cooldown shave (`-Ys CD`) directly in the bottom preview card when tapping a pulsing spawn skull.
    - *(Skipped per request)* Per-tower `kills` / `damage_dealt` tracking and **MVP Tower** highlight on Victory/Defeat overlays.

11. **Controls, Speed & Audio Settings (`scenes.py`, `sound.py`, `progress.py`) — [DONE]:**
    - **Keyboard Hotkeys:** `Space` (pause), `1`/`2` (`militia`/`meteor`), `F` (speed cycle), `R` (quick restart), `Esc` (close radial menu / cancel targeting / overlays).
    - **3x Speed Option** (`1x` / `2x` / `3x` with sub-stepped simulation) and **Auto-Wave Toggle** (top HUD + Pause + Settings).
    - **Pause Menu Improvements:** inline Retry, Difficulty quick-switch row, Auto-Wave toggle, and Settings button.
    - **Separate SFX & Music Volume Sliders** + persisted 2-step **Reset Progress** confirmation in Settings overlay.

### D. Balancing, Testing & Build Automation

12. **Hard-Mode Balance Pass (`tools/balance_sim.py`, `levels.py`, `settings.py`):**
    - Re-run and tune levels where `balance_sim.py` still fails default `HARD` reference plans (e.g., `L6`, `L9`, `L21`), and extend `balance_sim.py` to report target win/clear margins across all three difficulties (`easy` / `medium` / `hard`).

13. **Reproducible Build Script & UI Glyph Guard (`build_exe.ps1`, `tools/`):**
    - Check a clean `.spec` file and `build_exe.ps1` script into the repo to automate: `tools/validate_levels.py` → `tools/smoke_test.py` → `tools/radial_test.py` → `PyInstaller` single-file EXE build, plus a unit test verifying `save_data.json` backward-compatibility migrations.
    - Add a small automated **UI Glyph Guard** scanning user-facing strings against `Segoe Print`'s supported character map so missing-glyph tofu boxes (`□`) never sneak back in.

### E. Suggested Priority Order

| Tier | Ideas | Why First |
| --- | --- | --- |
| **Quick Wins (Low Effort, High Impact)** | #3 Targeting priority (`FIRST/LAST/STRONG/CLOSE`), #10 Early-call bonus & per-tower kills/MVP, #11 Hotkeys + `3x` speed + auto-wave, #13 `build_exe.ps1` & glyph guard | Small surgical edits to `sim.py`/`scenes.py`/`tools/` with immediate player delight |
| **Medium Features** | #8 Ofrenda Codex/Bestiary, #9 Floating combat text & armor/MR badges, #1 Ofrenda Ancestor Altar (star spending), #12 Hard-mode balance pass | Reuses existing data/sprites and gives the new 120-star pool real progression |
| **Big Expansion** | #2 Playable Hero unit (+ Alebrije), #4 Folklore mini-events (*Chaneques*, *Pan de Muerto*, *Fiesta Rhythm*), #5 Endless mode, #6/#7 Challenge modes & Mutators | Major replayability & signature *Día de los Muertos* identity |
