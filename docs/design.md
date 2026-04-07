# Tower Defense Game — Design Document

## 1. Overview

A classic tower defense game built with Python and Pygame. Players strategically place towers along a randomly generated path to prevent waves of enemies from reaching their base. The game features multiple tower types, enemy varieties, upgrade mechanics, and progressively challenging waves.

---

## 2. Core Gameplay

- Enemies spawn in waves and follow a **randomly generated** path from an entry point to the player's base.
- A new unique path is generated each game, keeping gameplay fresh.
- Players earn currency by defeating enemies and spend it to place or upgrade towers.
- The game ends when the player's health (lives) reaches zero.
- Players aim to survive as many waves as possible while maximizing their score.

---

## 3. Game States

| State | Description |
|---|---|
| **Main Menu** | Start game, view instructions, quit |
| **Playing** | Active gameplay with tower placement and enemy waves |
| **Paused** | Gameplay frozen, resume or quit options |
| **Wave Intermission** | Brief pause between waves for tower placement/upgrades |
| **Game Over** | Final score display, restart or quit |

### State Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> MainMenu
    MainMenu --> Playing : ENTER
    Playing --> Paused : P key
    Paused --> Playing : P / ESC
    Playing --> WaveIntermission : All enemies cleared
    WaveIntermission --> Playing : SPACE / Next Wave
    Playing --> GameOver : Lives reach 0
    GameOver --> MainMenu : ENTER (restart)
    MainMenu --> [*] : Q key (quit)
```

---

## 4. Map & Grid System

- The game world is rendered on a tile-based grid (16×14 tiles, each 40×40 pixels).
- **Tile types:**
  - `GROUND` (0) — buildable terrain
  - `PATH` (1) — enemy walkway (cannot place towers)
  - `ENTRY` (2) — enemy spawn point (left edge)
  - `EXIT` (3) — player's base (right edge, enemies reaching here deal damage)
- A **random serpentine path** is generated each game with the same total tile count (41 tiles) as the reference map, ensuring consistent difficulty.

### Random Path Generation

```mermaid
flowchart TD
    A[Load reference map] --> B[Count path tiles = 41]
    B --> C{Try serpentine\n3 or 5 horizontal segments}
    C --> D[Pick random rows with min gap of 2]
    D --> E[Compute segment lengths]
    E --> F{Path fits grid\nand matches tile count?}
    F -->|No| C
    F -->|Yes| G[Build grid + waypoints]
    G --> H[Set ENTRY at left edge\nSet EXIT at right edge]
```

```python
# Tile type constants
TILE_GROUND = 0  # Buildable
TILE_PATH   = 1  # Enemy walkway
TILE_ENTRY  = 2  # Spawn point
TILE_EXIT   = 3  # Player base
```

---

## 5. Towers

### 5.1 Tower Types

| Tower | Cost | Range | Fire Rate | Damage | Special |
|---|---|---|---|---|---|
| **Arrow Tower** | 100 | 120px | 1.0s | 10 | Basic single-target |
| **Cannon Tower** | 200 | 100px | 2.0s | 30 | Splash damage (50px radius) |
| **Ice Tower** | 150 | 110px | 1.5s | 5 | Slows enemies by 40% for 2s |
| **Lightning Tower** | 300 | 130px | 1.8s | 20 | Chains to 3 nearby enemies |
| **Sniper Tower** | 250 | 250px | 3.0s | 60 | Long range, single-target |

### 5.2 Tower Targeting & Firing

```mermaid
flowchart LR
    A[Tower cooldown\nexpires] --> B[Find nearest\nenemy in range]
    B --> C{Enemy found?}
    C -->|Yes| D[Create homing\nprojectile]
    D --> E[Projectile travels\ntoward target]
    E --> F{Hit target?}
    F -->|Yes| G[Apply damage\n+ effects]
    C -->|No| H[Wait for\nnext frame]
    G --> I{Splash?}
    I -->|Yes| J[Damage all enemies\nin splash radius]
    I -->|No| K{Chain?}
    K -->|Yes| L[Jump to nearby\nenemies]
    K -->|No| M[Single target hit]
```

### 5.3 Upgrade System

Each tower has 3 upgrade levels. Upgrades increase damage, range, and fire rate.

| Level | Cost Multiplier | Damage | Range | Fire Rate |
|---|---|---|---|---|
| Level 1 | Base | 1.0× | 1.0× | 1.0× |
| Level 2 | 1.5× base cost | 1.3× | 1.1× | 1.0× |
| Level 3 | 2.0× base cost | 1.6× | 1.2× | 1.15× |

### 5.4 Tower Placement Rules

- Towers can only be placed on `GROUND` tiles.
- One tower per tile.
- Clicking an existing tower opens upgrade/sell UI.
- Selling returns 60% of total invested cost.

---

## 6. Enemies

### 6.1 Enemy Types

| Enemy | HP | Speed (px/s) | Reward | Damage | Special |
|---|---|---|---|---|---|
| **Grunt** | 43 | 80 | 10 | 1 | None |
| **Runner** | 29 | 160 | 15 | 1 | Fast movement |
| **Tank** | 169 | 40 | 30 | 1 | High HP, slow |
| **Healer** | 57 | 80 | 25 | 1 | Heals nearby allies (5 HP/s, 60px range) |
| **Boss** | 696 | 35 | 100 | 5 | Appears every 5th wave |

### 6.2 Enemy Behavior

```mermaid
flowchart TD
    A[Enemy spawns\nat ENTRY] --> B[Follow waypoints\nalong path]
    B --> C{Reached next\nwaypoint?}
    C -->|No| D[Move toward waypoint\nspeed × 1-slow × dt]
    D --> C
    C -->|Yes| E{More waypoints?}
    E -->|Yes| B
    E -->|No| F[Reached EXIT\nDeal damage to player]
    
    G[Take damage] --> H{HP ≤ 0?}
    H -->|Yes| I[Die → award gold]
    H -->|No| J[Continue moving]
    
    K[Healer ability] --> L[Heal allies within\n60px at 5 HP/s]
```

- Enemies follow the path via waypoints with frame-rate-independent movement.
- Enemies that reach the EXIT reduce player lives (1 for most, 5 for bosses).
- Slow effects stack diminishingly (max 60% slow).

### 6.3 Wave System

```mermaid
flowchart TD
    A[Player presses\nSPACE / Next Wave] --> B[Wave number += 1]
    B --> C{Boss wave?\nwave % 5 == 0}
    C -->|Yes| D[Queue Boss FIRST\nto soak damage]
    C -->|No| E[Queue Grunts]
    D --> E
    E --> F{Wave ≥ 3?}
    F -->|Yes| G[Queue Runners]
    F -->|No| H{Wave ≥ 5?}
    G --> H
    H -->|Yes| I[Queue Tanks]
    H -->|No| J{Wave ≥ 7?}
    I --> J
    J -->|Yes| K[Queue Healers]
    J -->|No| L[Start spawning]
    K --> L
```

**Wave scaling (1.1× multiplier applied):**

| Group | Count Formula | Appears From |
|---|---|---|
| Grunts | round((5 + n×2) × 1.1) | Wave 1 |
| Runners | round((2 + n) × 1.1) | Wave 3 |
| Tanks | max(1, round((n÷3) × 1.1)) | Wave 5 |
| Healers | max(1, round((n÷4) × 1.1)) | Wave 7 |
| Boss | 1 (spawns first) | Every 5th wave |

---

## 7. Projectiles & Combat

- Towers create **homing projectile** objects that travel toward their target.
- Projectile speed: 300–500 px/s depending on tower type.
- If the target dies mid-flight, the projectile disappears.
- **Splash damage** is calculated at the impact point against all enemies in radius.
- **Chain lightning** jumps to up to 3 additional nearby enemies.
- **Slow effects** have a max cap of 60%; strongest slow takes priority.

---

## 8. Economy

| Action | Amount |
|---|---|
| Starting currency | 500 |
| Starting lives | 20 |
| Kill Grunt | +10 |
| Kill Runner | +15 |
| Kill Tank | +30 |
| Kill Healer | +25 |
| Kill Boss | +100 |
| Wave completion bonus | 25 + (wave_number × 10) |
| Sell tower | 60% of total cost invested |

---

## 9. UI Layout

```
┌─────────────────────────────────────────────────────┐
│  ♥ Lives: 20    $ Gold: 500    Wave: 1   Score: 0   │  ← HUD Bar
├────────────────────────────────────────┬────────────┤
│                                        │            │
│                                        │  Tower     │
│           Game Map Area                │  Selection │
│           (640 × 560)                  │  Panel     │
│                                        │  (160×560) │
│     Random serpentine path with        │            │
│     ENTRY on left, EXIT on right       │ [Arrow]    │
│                                        │ [Cannon]   │
│                                        │ [Ice]      │
│                                        │ [Lightning]│
│                                        │ [Sniper]   │
│                                        │            │
│                                        │ [Upgrade]  │
│                                        │ [Sell]     │
├────────────────────────────────────────┴────────────┤
│  [Pause]  [Speed: 1x/2x]  [Next Wave]              │  ← Control Bar
└─────────────────────────────────────────────────────┘
```

### UI Component Hierarchy

```mermaid
graph TD
    UI[UI Manager]
    UI --> HUD[HUD Bar]
    HUD --> Lives[♥ Lives]
    HUD --> Gold[$ Gold]
    HUD --> Wave[Wave Counter]
    HUD --> Score[Score]
    
    UI --> Panel[Side Panel]
    Panel --> TB1[Arrow Button]
    Panel --> TB2[Cannon Button]
    Panel --> TB3[Ice Button]
    Panel --> TB4[Lightning Button]
    Panel --> TB5[Sniper Button]
    Panel --> Upgrade[Upgrade Button]
    Panel --> Sell[Sell Button]
    
    UI --> CB[Control Bar]
    CB --> Pause[Pause]
    CB --> Speed[Speed Toggle]
    CB --> NextWave[Next Wave]
    
    UI --> Preview[Placement Preview]
    Preview --> Ghost[Ghost Tower]
    Preview --> Range[Range Circle]
```

### Key UI Elements

- **HUD Bar** — lives, currency, wave counter, score
- **Tower Panel** — tower buttons with cost labels; grayed out if unaffordable
- **Selected Tower Info** — shows stats, upgrade cost, sell value when a placed tower is clicked
- **Control Bar** — pause, speed toggle (1×/2×), manual next-wave button
- **Hover Preview** — semi-transparent tower with range circle when placing

---

## 10. Architecture

### 10.1 Project Structure

```
td/
├── docs/
│   ├── design.md          ← This document
│   └── user_guide.md      ← Player guide
├── assets/
│   └── maps/
│       └── level_01.json  Reference map (used for path length)
├── src/
│   ├── main.py            Entry point, game loop
│   ├── settings.py        Constants & configuration
│   ├── game.py            Game state manager
│   ├── map.py             Map loading, random path generation, rendering
│   ├── tower.py           Tower placement, upgrades, targeting
│   ├── enemy.py           Enemy movement, health, status effects
│   ├── projectile.py      Homing projectiles, splash, chain
│   ├── wave_manager.py    Wave generation & spawning
│   ├── ui.py              HUD, panels, buttons
│   └── utils.py           Helpers (distance, grid conversion, etc.)
├── requirements.txt
└── README.md
```

### 10.2 Class Diagram

```mermaid
classDiagram
    class Game {
        +state: str
        +lives: int
        +gold: int
        +score: int
        +wave_number: int
        +speed: int
        +handle_event(event)
        +update(dt)
        +draw(surface)
        +place_tower(type, col, row)
        +sell_tower(tower)
        +upgrade_tower(tower)
    }
    
    class Map {
        +grid: list
        +waypoints: list
        +entry_cell: tuple
        +exit_cell: tuple
        +is_buildable(col, row) bool
        +draw(surface)
    }
    
    class WaveManager {
        +wave_number: int
        +active: bool
        +wave_complete: bool
        +start_next_wave() int
        +update(dt, enemies)
        +all_spawned() bool
    }
    
    class Tower {
        +type: str
        +col: int
        +row: int
        +level: int
        +damage: float
        +range: float
        +fire_rate: float
        +update(dt, enemies, projectiles)
        +upgrade()
        +sell_value: int
    }
    
    class Enemy {
        +type: str
        +hp: float
        +base_speed: float
        +alive: bool
        +reached_end: bool
        +update(dt, all_enemies)
        +take_damage(amount)
        +apply_slow(amount, duration)
    }
    
    class Projectile {
        +damage: float
        +speed: float
        +splash_radius: float
        +chain_count: int
        +alive: bool
        +update(dt, all_enemies)
    }
    
    class UI {
        +draw(surface, game_state)
        +tower_button_at(pos) str
        +update_hover(pos, gold)
    }
    
    Game --> Map
    Game --> WaveManager
    Game --> UI
    Game o-- Tower : towers list
    Game o-- Enemy : enemies list
    Game o-- Projectile : projectiles list
    WaveManager ..> Enemy : creates
    Tower ..> Projectile : creates
```

### 10.3 Game Loop Sequence

```mermaid
sequenceDiagram
    participant Main
    participant Game
    participant WaveManager
    participant Enemies
    participant Towers
    participant Projectiles
    participant UI
    
    loop Every frame
        Main->>Game: handle_event(event)
        Main->>Game: update(dt)
        Game->>WaveManager: update(dt, enemies)
        WaveManager-->>Enemies: spawn new Enemy
        Game->>Enemies: update(dt)
        Game->>Towers: update(dt, enemies, projectiles)
        Towers-->>Projectiles: create Projectile
        Game->>Projectiles: update(dt, enemies)
        Projectiles-->>Enemies: apply damage/effects
        Game->>Game: remove dead entities
        Game->>Game: check wave completion
        Main->>Game: draw(surface)
        Game->>UI: draw(surface, game_state)
    end
```

---

## 11. Technical Details

| Parameter | Value |
|---|---|
| **Framework** | Pygame-CE 2.x |
| **Python Version** | 3.10+ |
| **Resolution** | 800 × 640 |
| **FPS Target** | 60 |
| **Grid** | 16 columns × 14 rows |
| **Tile Size** | 40 × 40 px |
| **Map Format** | JSON (reference only; paths are random) |

### Key Pygame Features Used

- `pygame.time.Clock` for frame timing
- `pygame.font` for text rendering
- `pygame.draw` for towers, enemies, range circles, health bars, and UI elements
- Delta-time based movement for frame-rate independence
- Speed toggle (1× / 2× effective dt)

---

## 12. Data-Driven Design

Tower stats, enemy stats, and gameplay constants are defined in `settings.py` as Python dictionaries, enabling quick balance tuning without structural code changes.

### Data Flow

```mermaid
flowchart LR
    Settings[settings.py] --> Tower[Tower]
    Settings --> Enemy[Enemy]
    Settings --> WaveManager[WaveManager]
    Settings --> Map[Map]
    Settings --> UI[UI]
    
    RefMap[level_01.json] --> Map
    Map -->|waypoints| WaveManager
    WaveManager -->|spawns| Enemy
    Tower -->|fires| Projectile[Projectile]
    Projectile -->|damages| Enemy
```

---

## 13. Stretch Goals / Future Enhancements

- [ ] Sound effects and background music
- [ ] Sprite-based graphics (PNG assets) instead of `pygame.draw`
- [ ] Tower special abilities with cooldowns
- [ ] Enemy armor types and tower damage types (physical/magic)
- [ ] Save/load game state
- [ ] High score leaderboard (local SQLite)
- [ ] Particle effects for explosions, ice, lightning
- [ ] Map editor tool
- [ ] Multiple difficulty presets
- [ ] Multiplayer co-op (shared map, split economy)

---

## 14. Development Milestones

| Phase | Deliverables | Est. Duration |
|---|---|---|
| **M1 — Prototype** | Window, grid, single tower + enemy, basic path following | 1 week |
| **M2 — Core Loop** | Multiple towers, waves, economy, basic UI | 1 week |
| **M3 — Polish** | All tower/enemy types, upgrades, sound, menus | 1 week |
| **M4 — Balancing** | Playtesting, stat tuning, bug fixing | 1 week |
| **M5 — Extras** | Stretch goals, final polish | Ongoing |
