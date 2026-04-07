"""Tower – placed on grid, targets enemies, fires projectiles."""

from __future__ import annotations
import pygame
from settings import (
    TOWER_DATA, UPGRADE_LEVELS, TILE_SIZE,
    MAP_AREA_X, MAP_AREA_Y, COL_WHITE, COL_DARK_GRAY,
)
from utils import distance, grid_to_pixel
from projectile import Projectile


class Tower:
    """A single placed tower."""

    def __init__(self, tower_type: str, col: int, row: int):
        data = TOWER_DATA[tower_type]
        self.type = tower_type
        self.col = col
        self.row = row
        self.x, self.y = grid_to_pixel(col, row)
        self.level = 0  # index into UPGRADE_LEVELS (0 = level 1)

        # Base stats (from data)
        self.base_cost: int = data["cost"]
        self.base_range: float = data["range"]
        self.base_fire_rate: float = data["fire_rate"]
        self.base_damage: float = data["damage"]

        self.color: tuple = data["color"]
        self.projectile_color: tuple = data["projectile_color"]
        self.projectile_speed: float = data["projectile_speed"]
        self.splash_radius: float = data["splash_radius"]
        self.slow_amount: float = data["slow_amount"]
        self.slow_duration: float = data["slow_duration"]
        self.chain_count: int = data["chain_count"]

        self.name: str = data["name"]
        self.total_invested: int = self.base_cost  # tracks money spent for sell

        # Cooldown
        self.cooldown: float = 0.0

        # Currently targeted enemy (for drawing range indicator etc.)
        self.target = None

    # ── computed stats ───────────────────────────────────────────────────
    @property
    def damage(self) -> float:
        _, dmg_m, _, _ = UPGRADE_LEVELS[self.level]
        return self.base_damage * dmg_m

    @property
    def range(self) -> float:
        _, _, rng_m, _ = UPGRADE_LEVELS[self.level]
        return self.base_range * rng_m

    @property
    def fire_rate(self) -> float:
        _, _, _, fr_m = UPGRADE_LEVELS[self.level]
        return self.base_fire_rate / fr_m  # faster = smaller interval

    @property
    def sell_value(self) -> int:
        from settings import SELL_REFUND_RATE
        return int(self.total_invested * SELL_REFUND_RATE)

    def upgrade_cost(self) -> int | None:
        """Return cost for next level, or None if max."""
        if self.level + 1 >= len(UPGRADE_LEVELS):
            return None
        cost_m, _, _, _ = UPGRADE_LEVELS[self.level + 1]
        return int(self.base_cost * cost_m)

    def can_upgrade(self) -> bool:
        return self.level + 1 < len(UPGRADE_LEVELS)

    def upgrade(self) -> int:
        """Upgrade and return the cost paid."""
        cost = self.upgrade_cost()
        if cost is None:
            return 0
        self.level += 1
        self.total_invested += cost
        return cost

    # ── targeting & shooting ─────────────────────────────────────────────
    def update(self, dt: float, enemies: list, projectiles: list):
        self.cooldown -= dt

        # Pick target: closest to exit (most distance_travelled)
        self.target = None
        best_dist_travelled = -1
        for enemy in enemies:
            if not enemy.alive:
                continue
            d = distance(self.x, self.y, enemy.x, enemy.y)
            if d <= self.range and enemy.distance_travelled > best_dist_travelled:
                best_dist_travelled = enemy.distance_travelled
                self.target = enemy

        if self.target and self.cooldown <= 0:
            self.cooldown = self.fire_rate
            proj = Projectile(
                x=self.x, y=self.y,
                target=self.target,
                damage=self.damage,
                speed=self.projectile_speed,
                color=self.projectile_color,
                splash_radius=self.splash_radius,
                slow_amount=self.slow_amount,
                slow_duration=self.slow_duration,
                chain_count=self.chain_count,
            )
            projectiles.append(proj)

    # ── drawing ──────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface, selected: bool = False):
        # Tower body
        size = TILE_SIZE - 6
        rect = pygame.Rect(self.x - size // 2, self.y - size // 2, size, size)
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, COL_WHITE if selected else COL_DARK_GRAY, rect, 2)

        # Level pips
        for i in range(self.level + 1):
            pip_x = self.x - 6 + i * 6
            pip_y = self.y + size // 2 + 2
            pygame.draw.circle(surface, COL_WHITE, (pip_x, pip_y), 2)

        # Range circle (only when selected)
        if selected:
            range_surf = pygame.Surface(
                (int(self.range * 2), int(self.range * 2)), pygame.SRCALPHA
            )
            pygame.draw.circle(
                range_surf, (255, 255, 255, 40),
                (int(self.range), int(self.range)), int(self.range),
            )
            pygame.draw.circle(
                range_surf, (255, 255, 255, 80),
                (int(self.range), int(self.range)), int(self.range), 1,
            )
            surface.blit(
                range_surf,
                (int(self.x - self.range), int(self.y - self.range)),
            )
