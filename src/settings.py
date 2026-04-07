"""Game constants and configuration."""

import os

# ── Display ──────────────────────────────────────────────────────────────────
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 640
FPS = 60
TITLE = "Tower Defense"

# ── Grid ─────────────────────────────────────────────────────────────────────
TILE_SIZE = 40
MAP_COLS = 16  # 640 / 40
MAP_ROWS = 14  # 560 / 40

# ── Layout regions (pixels) ─────────────────────────────────────────────────
HUD_HEIGHT = 40
MAP_AREA_X = 0
MAP_AREA_Y = HUD_HEIGHT
MAP_AREA_W = MAP_COLS * TILE_SIZE  # 640
MAP_AREA_H = MAP_ROWS * TILE_SIZE  # 560
PANEL_X = MAP_AREA_W
PANEL_Y = HUD_HEIGHT
PANEL_W = SCREEN_WIDTH - MAP_AREA_W  # 160
PANEL_H = MAP_AREA_H
CONTROL_BAR_Y = HUD_HEIGHT + MAP_AREA_H
CONTROL_BAR_H = SCREEN_HEIGHT - CONTROL_BAR_Y  # 40

# ── Tile types ───────────────────────────────────────────────────────────────
TILE_GROUND = 0
TILE_PATH = 1
TILE_ENTRY = 2
TILE_EXIT = 3

# ── Colours ──────────────────────────────────────────────────────────────────
COL_BG = (30, 30, 30)
COL_GROUND = (34, 120, 50)
COL_PATH = (180, 160, 110)
COL_ENTRY = (50, 180, 50)
COL_EXIT = (180, 50, 50)
COL_GRID_LINE = (0, 0, 0)
COL_HUD_BG = (20, 20, 40)
COL_PANEL_BG = (25, 25, 45)
COL_CONTROL_BG = (20, 20, 40)
COL_WHITE = (255, 255, 255)
COL_YELLOW = (255, 215, 0)
COL_RED = (220, 50, 50)
COL_GREEN = (50, 200, 50)
COL_BLUE = (70, 130, 230)
COL_CYAN = (0, 200, 220)
COL_ORANGE = (230, 150, 30)
COL_GRAY = (130, 130, 130)
COL_DARK_GRAY = (60, 60, 60)
COL_HP_BG = (60, 0, 0)
COL_HP_FG = (0, 200, 0)
COL_TOWER_RANGE = (255, 255, 255, 60)

# ── Gameplay ─────────────────────────────────────────────────────────────────
STARTING_LIVES = 20
STARTING_GOLD = 500
SELL_REFUND_RATE = 0.60
WAVE_INTERMISSION = 5.0  # seconds between waves
BOSS_WAVE_INTERVAL = 5
MAX_SLOW = 0.60  # maximum slow percentage

# ── Tower data ───────────────────────────────────────────────────────────────
TOWER_DATA = {
    "arrow": {
        "name": "Arrow",
        "cost": 100,
        "range": 120,
        "fire_rate": 1.0,
        "damage": 10,
        "color": (139, 90, 43),
        "projectile_color": (180, 130, 60),
        "projectile_speed": 400,
        "splash_radius": 0,
        "slow_amount": 0.0,
        "slow_duration": 0.0,
        "chain_count": 0,
    },
    "cannon": {
        "name": "Cannon",
        "cost": 200,
        "range": 100,
        "fire_rate": 2.0,
        "damage": 30,
        "color": (80, 80, 80),
        "projectile_color": (50, 50, 50),
        "projectile_speed": 300,
        "splash_radius": 50,
        "slow_amount": 0.0,
        "slow_duration": 0.0,
        "chain_count": 0,
    },
    "ice": {
        "name": "Ice",
        "cost": 150,
        "range": 110,
        "fire_rate": 1.5,
        "damage": 5,
        "color": (100, 180, 240),
        "projectile_color": (150, 220, 255),
        "projectile_speed": 350,
        "splash_radius": 0,
        "slow_amount": 0.40,
        "slow_duration": 2.0,
        "chain_count": 0,
    },
    "lightning": {
        "name": "Lightning",
        "cost": 300,
        "range": 130,
        "fire_rate": 1.8,
        "damage": 20,
        "color": (200, 200, 50),
        "projectile_color": (255, 255, 100),
        "projectile_speed": 500,
        "splash_radius": 0,
        "slow_amount": 0.0,
        "slow_duration": 0.0,
        "chain_count": 3,
    },
    "sniper": {
        "name": "Sniper",
        "cost": 250,
        "range": 250,
        "fire_rate": 3.0,
        "damage": 60,
        "color": (160, 50, 50),
        "projectile_color": (200, 80, 80),
        "projectile_speed": 500,
        "splash_radius": 0,
        "slow_amount": 0.0,
        "slow_duration": 0.0,
        "chain_count": 0,
    },
}

# Upgrade multipliers: (cost_mult, damage_mult, range_mult, fire_rate_mult)
UPGRADE_LEVELS = [
    (1.0, 1.0, 1.0, 1.0),     # Level 1 (base)
    (1.5, 1.3, 1.1, 1.0),     # Level 2
    (2.0, 1.6, 1.2, 1.15),    # Level 3
]

# ── Enemy data ───────────────────────────────────────────────────────────────
ENEMY_DATA = {
    "grunt": {
        "name": "Grunt",
        "hp": 43,
        "speed": 80,    # pixels per second
        "reward": 10,
        "damage": 1,
        "color": (180, 60, 60),
        "radius": 10,
    },
    "runner": {
        "name": "Runner",
        "hp": 29,
        "speed": 160,
        "reward": 15,
        "damage": 1,
        "color": (60, 180, 60),
        "radius": 8,
    },
    "tank": {
        "name": "Tank",
        "hp": 169,
        "speed": 40,
        "reward": 30,
        "damage": 1,
        "color": (100, 100, 160),
        "radius": 14,
    },
    "healer": {
        "name": "Healer",
        "hp": 57,
        "speed": 80,
        "reward": 25,
        "damage": 1,
        "color": (220, 180, 50),
        "radius": 10,
        "heal_range": 60,
        "heal_rate": 5,  # hp per second to nearby allies
    },
    "boss": {
        "name": "Boss",
        "hp": 696,
        "speed": 35,
        "reward": 100,
        "damage": 5,
        "color": (180, 40, 180),
        "radius": 18,
    },
}

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
MAPS_DIR = os.path.join(ASSETS_DIR, "maps")
