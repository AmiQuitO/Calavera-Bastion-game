# Oasis Defence 2.0 — Dia de los Muertos

A hand-drawn **Kingdom Rush**-inspired tactical Tower Defence campaign set during a desert **Dia de los Muertos** celebration, built completely in Python (`pygame-ce` + `numpy`) with **zero external image or audio assets**. Every tower, specialization, spirit, boss, prop, UI icon, and 6/8 Mexican *son jarocho* guitar track is procedurally synthesized at runtime.

---

## Key Features

- **Mobile-Portrait 9:16 Tactical Canvas (`540x960`):**
  - Automatically scales cleanly to fit your monitor height while maintaining crisp hand-sketched SVG artwork.
  - Designed strictly around **single-finger tap / left-click controls** (no hover dependencies), featuring the classic Kingdom Rush mobile **two-tap confirmation** pattern: first tap previews range, cost, and stats in the bottom info bar; second tap builds or upgrades.
- **Pure Tactical Economy (No Tycoon / Passive Farming):**
  - Gold comes strictly from level starting funds, slaying enemies, and calling waves early via the path-entrance **Skull Button** (which also shaves cooldown off your active powers). Selling a tower refunds 60% of total invested gold.
- **24 Campaign Levels Across 4 Biomes (72 Stars):**
  - **Biome I — Marigold Desert (Levels 1–6):** Sun-baked canyon switchbacks, culminating in **Boss 1: Xolo-Gusano, the Dune Devourer**.
  - **Biome II — Panteon Night (Levels 7–12):** Candle-lit graveyard trails, culminating in **Boss 2: El Charro Negro, Collector of Debts**.
  - **Biome III — Aztec Temples (Levels 13–18):** Jade, obsidian & gold temple ruins, culminating in **Boss 3: Mictlantecuhtli, Lord of Mictlan**.
  - **Biome IV — Ciudad de los Muertos (Levels 19–24):** Vibrant lantern-lit fiesta plazas & marigold bridges, culminating in **Boss 4: Reina Catrina, Empress of the Fiesta**.
- **Staggered Kingdom Rush Unlock Tree & 8 Map Hazards:**
  - Advancing from Level 1 to Level 21 progressively unlocks Tier 2, Tier 3, all **12 individual Tower Specializations** one-by-one, **Skill Ranks 1–3**, and upgraded **Calaca Militia** & **Marigold Meteor** powers.
  - Each biome introduces 2 thematic map hazards on its 3rd and 4th levels (`dust_storm`, `quicksand`, `spirit_portal`, `restless_graves`, `blessed_pad`, `haunting`, `marigold_breeze`, `marigold_bridge`).
- **21 Distinct Enemy Types & 2 Multi-Phase Boss Encounters:**
  - Heavily armored *Plate Armadillos* and *Jaguar Warriors*, magic-resistant *Gila Shamans* and *Dust Devils*, reviving *Calaca Debtors*, shapeshifting *Nahuales*, cloaking *Bat Brujos*, blocker-leaping *Chupacabras*, unblockable *Llorona Wisps*, haste-drumming *Night Drummers*, and *Obsidian Golems*.
  - Bosses feature bespoke interactive mechanics: **Xolo-Gusano** burrows underground and erupts with tower-burying *Tremors* (tap buried towers 3 times to dig them out!), while **El Charro Negro** curses towers with *Serenata Maldita*, issues burning *Soul Contracts* with DPS deadlines, and dismounts his flying *Espectro Caballo* protected by a *Pact Shield*.

---

## Requirements & Running the Game

Requires Python 3.10+ with `pygame-ce` and `numpy`:

```powershell
cd "Oasis Defence 2.0"
python main.py
```

---

## Controls (Tap / Left Mouse Button Only)

| Action | How to Perform |
| :--- | :--- |
| **Build Tower** | Tap an empty stone build pad -> **1st tap** on radial icon previews range & description -> **2nd tap** confirms build |
| **Upgrade / Specialize / Skills** | Tap a built tower -> **1st tap** previews upgrade, specialization, or skill rank -> **2nd tap** confirms |
| **Move Barracks Rally Point** | Tap a *Calaca Cantina* tower -> double-tap the left **Rally Flag** icon -> tap near the road inside the teal ring |
| **Sell Tower (60% Refund)** | Tap a built tower -> double-tap the bottom **Coin Pouch** icon |
| **Preview / Call Next Wave Early** | **1st tap** on the floating **Skull Button** previews incoming enemies; **2nd tap** launches the wave for bonus gold & power cooldown reduction |
| **Cast Active Powers** | Tap **Calaca Militia** (bottom-left, tap near path) or **Marigold Meteor** (tap anywhere on the board) |
| **Dig Out Buried Towers** | During the *Xolo-Gusano* boss fight, tap sand-buried towers **3 times** to clear the mound early |
| **Game Speed & Pause** | Tap **`1x` / `2x`** or the **Pause (`||`)** button in the top-right HUD |

---

## Developer Verification Tools

All headless validation and balance simulation tools live under `tools/`:

```powershell
# Validate all 24 level paths, build spot rules, enemy IDs, and wave counts
python tools/validate_levels.py

# Run deterministic multi-core balance verification (reference builds, monotype rejection, random win rates)
python tools/balance_sim.py --samples 80

# Run headless UI, SpriteBank rasterization, and boss visual smoke test
python tools/smoke_test.py
```

See [DOCUMENTATION.md](DOCUMENTATION.md) for complete tower, specialization, enemy, boss, level progression, and balance tables.
