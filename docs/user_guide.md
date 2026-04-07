# Tower Defense — User Guide

## Getting Started

### Requirements

- Python 3.10 or later
- Pygame-CE (`pip install -r requirements.txt`)

### Launching the Game

```bash
cd td
pip install -r requirements.txt
cd src
python main.py
```

---

## Controls

| Input | Action |
|---|---|
| **ENTER** | Start game / Restart after game over |
| **SPACE** | Send next wave |
| **P** | Pause / Unpause |
| **ESC** | Cancel tower placement / Deselect tower |
| **Q** | Quit (from menu or game over screen) |
| **Left-click** | Place tower / Select tower / Click buttons |
| **Right-click** | Cancel placement / Deselect tower |

---

## Screen Layout

```
┌─────────────────────────────────────────────────────┐
│  ♥ Lives: 20    $ Gold: 500    Wave: 1   Score: 0   │  HUD Bar
├────────────────────────────────────────┬────────────┤
│                                        │            │
│                                        │  Tower     │
│                                        │  Buttons   │
│           Game Map                     │            │
│                                        │ [Arrow]    │
│     Green = buildable ground           │ [Cannon]   │
│     Tan   = enemy path                 │ [Ice]      │
│     Green dot = entry                  │ [Lightning]│
│     Red dot   = exit                   │ [Sniper]   │
│                                        │            │
│                                        │ [Upgrade]  │
│                                        │ [Sell]     │
├────────────────────────────────────────┴────────────┤
│  [Pause]  [Speed: 1x/2x]  [Next Wave]              │  Control Bar
└─────────────────────────────────────────────────────┘
```

- **HUD Bar (top):** Shows your lives, gold, current wave number, and score.
- **Map Area (center-left):** The battlefield. A random path is generated each game.
- **Tower Panel (right):** Buttons to select tower types. Grayed out if you can't afford them.
- **Control Bar (bottom):** Pause, speed toggle, and next wave button.

---

## How to Play

### 1. Start a Game

Press **ENTER** on the main menu. A new random path is generated each game.

### 2. Place Towers

1. Click a tower button on the right panel (e.g., "Arrow $100").
2. Move your mouse over the map — a preview shows the tower and its range circle.
3. Click on a **green (ground) tile** to place the tower.
4. You can keep clicking to place more of the same type.
5. Press **ESC** or **right-click** to stop placing.

> **Tip:** Towers cannot be placed on the path (tan tiles) or on tiles that already have a tower.

### 3. Send Waves

Press **SPACE** or click **Next Wave** to start the next enemy wave. Enemies spawn from the entry point (green) and follow the path toward the exit (red).

### 4. Earn Gold

- You earn gold for every enemy you kill.
- You also earn a **wave completion bonus** (25 + wave × 10 gold) when all enemies in a wave are defeated.

### 5. Upgrade & Sell Towers

- **Click a placed tower** to select it. Its stats appear in the side panel.
- Click **Upgrade** to improve damage, range, and fire rate (up to Level 3).
- Click **Sell** to remove the tower and recover 60% of your total investment.

### 6. Survive!

If enemies reach the exit, you lose lives. The game ends when lives hit zero. Try to survive as many waves as possible and maximize your score!

---

## Towers

| Tower | Cost | Range | Damage | Fire Rate | Special Ability |
|---|---|---|---|---|---|
| **Arrow** | $100 | 120 px | 10 | 1.0s | Single target |
| **Cannon** | $200 | 100 px | 30 | 2.0s | Splash damage (50 px radius) |
| **Ice** | $150 | 110 px | 5 | 1.5s | Slows enemies 40% for 2s |
| **Lightning** | $300 | 130 px | 20 | 1.8s | Chains to 3 nearby enemies |
| **Sniper** | $250 | 250 px | 60 | 3.0s | Extreme range, high damage |

### Upgrade Levels

Each tower can be upgraded twice (up to Level 3):

| Level | Cost | Damage Boost | Range Boost | Fire Rate Boost |
|---|---|---|---|---|
| 1 (base) | — | 1.0× | 1.0× | 1.0× |
| 2 | 1.5× base cost | 1.3× | 1.1× | 1.0× |
| 3 | 2.0× base cost | 1.6× | 1.2× | 1.15× |

### Tower Strategy Tips

- **Arrow towers** are cheap and effective early. Place several along the path.
- **Cannon towers** excel against clustered groups — place at corners where enemies bunch up.
- **Ice towers** don't deal much damage but their slow effect lets other towers fire more shots.
- **Lightning towers** are great against swarms — the chain effect hits multiple enemies per shot.
- **Sniper towers** pick off high-HP enemies from far away. Good for covering long stretches.

---

## Enemies

| Enemy | HP | Speed | Reward | Damage | Appears | Special |
|---|---|---|---|---|---|---|
| **Grunt** | 43 | 80 px/s | $10 | 1 life | Wave 1+ | Basic enemy |
| **Runner** | 29 | 160 px/s | $15 | 1 life | Wave 3+ | Very fast |
| **Tank** | 169 | 40 px/s | $30 | 1 life | Wave 5+ | High HP, slow |
| **Healer** | 57 | 80 px/s | $25 | 1 life | Wave 7+ | Heals nearby allies |
| **Boss** | 696 | 35 px/s | $100 | 5 lives | Every 5th wave | Massive HP, spawns first |

### Enemy Visual Guide

- **Grunt** — Red circle (radius 10)
- **Runner** — Green circle (radius 8, smaller and fast)
- **Tank** — Blue-gray circle (radius 14, large)
- **Healer** — Yellow circle (radius 10, heals allies within range)
- **Boss** — Purple circle (radius 18, very large)
- **Slowed enemies** — Light blue ring around them

### Health Bars

Every enemy displays a small health bar above them. Green portion = remaining HP.

---

## Wave System

Waves escalate in difficulty as the game progresses:

- **Waves 1–2:** Grunts only
- **Waves 3–4:** Grunts + Runners
- **Waves 5–6:** Grunts + Runners + Tanks
- **Waves 7+:** All enemy types including Healers
- **Every 5th wave (5, 10, 15...):** A Boss spawns **first**, leading the wave to soak tower fire while other enemies follow behind

The number of enemies in each group increases with every wave, and spawn intervals tighten, making later waves increasingly hectic.

---

## Economy Tips

| Income Source | Amount |
|---|---|
| Starting gold | $500 |
| Kill Grunt | +$10 |
| Kill Runner | +$15 |
| Kill Tank | +$30 |
| Kill Healer | +$25 |
| Kill Boss | +$100 |
| Wave clear bonus | $25 + (wave# × $10) |
| Sell tower | 60% of total invested |

### Budget Strategy

- Start with 2–3 Arrow towers to handle early waves.
- Save gold for key upgrades before wave 5 when Tanks appear.
- Don't over-invest in one tower — spread coverage along the path.
- Sell poorly positioned towers to fund better placements (you only get 60% back, so plan ahead).

---

## Game Speed

Click the **Speed** button in the control bar (or toggle between waves) to switch between:

- **1×** — Normal speed
- **2×** — Double speed (enemies, towers, and projectiles all move twice as fast)

Use 2× speed to breeze through easy early waves, and switch back to 1× when things get intense.

---

## Random Maps

Every time you start a new game (or restart after game over), a **brand new path** is randomly generated. The path always:

- Enters from the **left edge** of the map
- Exits at the **right edge** of the map
- Zigzags across the grid in a serpentine pattern
- Has the **same total length** every game (41 tiles)

This keeps each playthrough fresh — you need to adapt your tower placement strategy to the new layout every time!

---

## FAQ

**Q: How do I start a wave?**
A: Press **SPACE** or click the **Next Wave** button in the bottom control bar.

**Q: Why is a tower button grayed out?**
A: You don't have enough gold to buy that tower.

**Q: Can I undo a tower placement?**
A: You can't undo, but you can sell the tower for 60% of what you spent.

**Q: Why did I lose 5 lives at once?**
A: A Boss enemy reached the exit. Bosses deal 5 damage to your lives.

**Q: The enemies are too fast to handle!**
A: Use Ice towers to slow them down, and try placing towers at path corners where enemies spend more time in range.

**Q: How do Healers work?**
A: Enemy Healers restore HP to other enemies within 60 pixels at a rate of 5 HP/s. Prioritize killing Healers quickly!
