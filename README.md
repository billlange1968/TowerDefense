# Tower Defense

A classic tower defense game built with Python and Pygame.

## Quick Start

```bash
pip install -r requirements.txt
cd src
python main.py
```

## How to Play

1. **ENTER** on the main menu to start.
2. Click a tower button on the right panel, then click a green tile on the map to place it.
3. Click **Next Wave** (or press **SPACE**) to send enemies.
4. Click a placed tower to view stats, upgrade, or sell it.
5. **Right-click** or **ESC** to cancel placement / deselect.
6. **P** to pause, **Speed** button to toggle 1×/2× speed.
7. Survive as many waves as possible!

## Towers

| Tower | Cost | Special |
|---|---|---|
| Arrow | $100 | Basic single-target |
| Cannon | $200 | Splash damage |
| Ice | $150 | Slows enemies |
| Lightning | $300 | Chains to 3 enemies |
| Sniper | $250 | Long range, high damage |

## Project Structure

```
td/
├── assets/maps/       Level data (JSON)
├── docs/              Design documentation
├── src/
│   ├── main.py        Entry point
│   ├── settings.py    Constants & config
│   ├── game.py        Game state manager
│   ├── map.py         Map loading & rendering
│   ├── tower.py       Tower logic
│   ├── enemy.py       Enemy logic
│   ├── projectile.py  Projectile logic
│   ├── wave_manager.py Wave spawning
│   ├── ui.py          UI drawing
│   └── utils.py       Helpers
├── requirements.txt
└── README.md
```
