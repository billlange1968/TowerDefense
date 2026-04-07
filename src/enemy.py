"""Enemy classes – movement along waypoints, health, status effects."""

from __future__ import annotations
import pygame
import math
from settings import ENEMY_DATA, COL_HP_BG, COL_HP_FG, MAX_SLOW
from utils import distance, normalize


class Enemy:
    """A single enemy that follows waypoints."""

    def __init__(self, enemy_type: str, waypoints: list[tuple[float, float]]):
        data = ENEMY_DATA[enemy_type]
        self.type = enemy_type
        self.name: str = data["name"]
        self.max_hp: float = data["hp"]
        self.hp: float = self.max_hp
        self.base_speed: float = data["speed"]
        self.reward: int = data["reward"]
        self.damage: int = data["damage"]
        self.color: tuple = data["color"]
        self.radius: int = data["radius"]

        # Healer-specific
        self.heal_range: float = data.get("heal_range", 0)
        self.heal_rate: float = data.get("heal_rate", 0)

        # Path following
        self.waypoints = waypoints
        self.wp_index = 0
        self.x, self.y = waypoints[0]

        # Status effects
        self.slow_amount: float = 0.0
        self.slow_timer: float = 0.0

        # State
        self.alive = True
        self.reached_end = False

        # Track distance travelled (for targeting priority)
        self.distance_travelled: float = 0.0

    # ── update ───────────────────────────────────────────────────────────
    def update(self, dt: float, all_enemies: list[Enemy]):
        if not self.alive:
            return

        # Slow decay
        if self.slow_timer > 0:
            self.slow_timer -= dt
        else:
            self.slow_amount = 0.0

        # Speed calculation
        slow = min(self.slow_amount, MAX_SLOW)
        speed = self.base_speed * (1.0 - slow)

        # Move towards current waypoint
        if self.wp_index < len(self.waypoints):
            tx, ty = self.waypoints[self.wp_index]
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            move = speed * dt

            if dist <= move:
                self.x, self.y = tx, ty
                self.distance_travelled += dist
                self.wp_index += 1
                if self.wp_index >= len(self.waypoints):
                    self.reached_end = True
                    self.alive = False
            else:
                nx, ny = normalize(dx, dy)
                self.x += nx * move
                self.y += ny * move
                self.distance_travelled += move

        # Healer ability
        if self.heal_rate > 0 and self.heal_range > 0:
            for other in all_enemies:
                if other is self or not other.alive:
                    continue
                if distance(self.x, self.y, other.x, other.y) <= self.heal_range:
                    other.hp = min(other.hp + self.heal_rate * dt, other.max_hp)

    # ── combat ───────────────────────────────────────────────────────────
    def take_damage(self, amount: float):
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    def apply_slow(self, amount: float, duration: float):
        # Keep strongest slow
        if amount > self.slow_amount:
            self.slow_amount = amount
        self.slow_timer = max(self.slow_timer, duration)

    # ── drawing ──────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface):
        if not self.alive:
            return

        # Body
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        # Outline
        pygame.draw.circle(surface, (0, 0, 0), (int(self.x), int(self.y)), self.radius, 1)

        # Slow indicator
        if self.slow_timer > 0:
            pygame.draw.circle(surface, (150, 220, 255),
                               (int(self.x), int(self.y)), self.radius + 2, 2)

        # Health bar
        bar_w = self.radius * 2 + 4
        bar_h = 4
        bar_x = int(self.x) - bar_w // 2
        bar_y = int(self.y) - self.radius - 8
        pygame.draw.rect(surface, COL_HP_BG, (bar_x, bar_y, bar_w, bar_h))
        hp_ratio = self.hp / self.max_hp
        pygame.draw.rect(surface, COL_HP_FG, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
