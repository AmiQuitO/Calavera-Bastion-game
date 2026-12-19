# Oasis Defence 2.0 — Documentation

A Kingdom Rush-inspired tower defence in pygame with a Día de los Muertos theme.
All art is procedural hand-drawn-style SVG (no asset files); all audio is synthesized.
Run with `python main.py` (needs `pygame-ce`, `numpy`).

## Design
- Portrait 9:16 mobile layout: 540x960 logical canvas, scaled to a fixed window.
- 10x10 board (54 px tiles), fixed stone build pads (6–10 per map), tap-only controls.
- Two-tap confirmation (1st tap previews range/info, 2nd tap confirms), like Kingdom Rush mobile.
- No tycoon/passive income. Gold comes only from starting gold, kill bounties, early wave-call bonus and 60% sell refund.
- Minimal UI: top HUD, radial menu on pads/towers, skull wave-call button at the path entrance, bottom bar (2 powers + info panel).

## Architecture
| File | Role |
|---|---|
| `settings.py` | Layout, palettes |
| `data_towers.py` | 4 towers, 12 specializations, 24 skills, 2 powers |
| `data_enemies.py` | 32 enemies + 4 bosses |
| `levels.py` | 24 levels across 4 biomes (72 stars): paths, pads, hazards, waves |
| `progress.py` | Per-level cumulative unlocks, save file, stars |
| `sim.py` | Deterministic pygame-free combat simulation |
| `art_*.py`, `render.py` | Procedural SVG sprites and drawing |
| `scenes.py`, `main.py`, `sound.py` | Scenes, loop, audio |
| `tools/` | `validate_levels.py`, `balance_sim.py`, `smoke_test.py` |

## Towers
- **Calavera Archers** (ranged, fast): Musketeers, Mariachi (stacking poison), Papel Picado.
- **Calaca Cantina** (barracks): Luchador and other blocker specializations.
- **Ofrenda Shrine** (magic): Copal, La Catrina (Kiss of Death), Candle.
- **Cohetero Fireworks** (artillery, splash): Piñata and others.

Each tower has T1→T3 with distinct visuals, then 3 specializations, each with 2 skills of 3 ranks (dots under the base).
Powers: Calaca Militia, Marigold Meteor.

## Per-level unlocks (cumulative)
- **L1:** Base Tier 1 towers only + Calaca Militia · **L2:** Tier 2 + Marigold Meteor · **L3:** Tier 3
- **L4:** Marigold Musketeers + Skill 1 (Rank 1) · **L5:** Luchador Arena · **L6:** Castillo de Fuegos
- **L7:** La Catrina Sorceress + Skill 2 (Rank 1) · **L8:** Candle Choir · **L9:** Campana de los Muertos + Upgraded Powers · **L10:** Charro Lassos + Skill Rank 2
- **L13:** Copal Incense Shrine · **L15:** Xolo Spirit Kennel
- **L19:** Mariachi Band · **L20:** Papel Picado Cutters + Skill Rank 3 (Max) · **L21:** Pinata Bombard

## Enemies, hazards and bosses
- **4 Biomes (24 Levels):** Biome I *Marigold Desert* (L1–6), Biome II *Panteón Night* (L7–12), Biome III *Aztec Temples* (L13–18), Biome IV *Ciudad de los Muertos* (L19–24).
- **8 Map Hazards (2 per biome, introduced on L3/L4 of each biome):** `dust_storm` (L3), `quicksand` (L4), `spirit_portal` (L9), `restless_graves` (L10), `blessed_pad` (L15), `haunting` (L16), `marigold_breeze` (L21), `marigold_bridge` (L22).
- **Bosses:**
  - **Xolo-Gusano (L6):** burrows (untargetable), surfaces with a Tremor that buries nearby towers in sand (3 taps / 10 s to dig out), devours blockers.
  - **El Charro Negro (L12):** mounted trample, Serenata Maldita (hexes towers), Soul Contract DPS check, Phase 2 spectral horse with Pact Shield.
  - **Mictlantecuhtli (L18):** Nine Rivers pulls blockers, Book of Names silences specialization skills (tap to cleanse), mask shatters at 50% HP.
  - **Reina Catrina (L24):** Marigold Waltz heals nearby foes, Fiesta Encore charms towers, Phase 2 Confetti Barrage stuns blockers and summons Alebrijes.

## Balance methodology
`tools/balance_sim.py` runs the simulation headlessly and checks, per level: (1) two reference solutions with different compositions win on seeds 1–3; (2) from L2, every single-type plan loses; (3) random full-board plans stay under a win-rate cap.

### Audio & UI
- **13 procedural music tracks (`sound.py`):** warm acoustic theme for Title & Campaign Map, plus 4 biome themes × 3 adaptive states (`calm`, 8s `tense` after losing a life, and `boss`).
- **UI & Navigation (`scenes.py`, `ui_util.py`):** Title screen with campaign progress pill and `CONTINUE` button; scrollable 24-level map with 4 biome quick-jump tabs and scrollbar.

### Status (honest report)
All 24 levels pass `tools/validate_levels.py` (orthogonal paths, valid spots, converging exits) and `tools/smoke_test.py` (112 sprites rasterized, UI & boss smoke checks). `tools/balance_sim.py` was updated for 24 levels with `make_balanced_plan` and interactive boss/hazard taps; tower specialization costs were tuned to ~`0.95x / 1.00x / 1.10x` upgraded DPS-to-gold (`L10` verified PASS). Full 24-level `balance_sim.py` tuning remains optional for future fine-tuning.

## Future plans
- Finish balance pass (stronger anti-monotype wave design, per-level enemy resistances).
- Biome 3, more bosses (mid-biome mini-bosses), heroes, Iron/Heroic challenge modes, endless mode, tower-specific achievements, more languages.
