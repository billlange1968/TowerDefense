"""Projectile – homing bullet that travels toward a target and applies effects."""

from __future__ import annotations
import pygame
import math
from utils import normalize, distance


class Projectile:
    """A single homing projectile fired by a tower."""

    def __init__(
        self,
        x: float, y: float,
        target,  # Enemy reference
        damage: float,
        speed: float,
        color: tuple,
        splash_radius: float = 0,
        slow_amount: float = 0.0,
        slow_duration: float = 0.0,
        chain_count: int = 0,
    ):
        self.x = x
        self.y = y
        self.target = target
        self.damage = damage
        self.speed = speed
        self.color = color
        self.splash_radius = splash_radius
        self.slow_amount = slow_amount
        self.slow_duration = slow_duration
        self.chain_count = chain_count
        self.alive = True
        self.radius = 4

    # ── update ───────────────────────────────────────────────────────────
    def update(self, dt: float, all_enemies: list):
        if not self.alive:
            return

        # If target died, projectile disappears
        if self.target is None or not self.target.alive:
            self.alive = False
            return

        tx, ty = self.target.x, self.target.y
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        move = self.speed * dt

        if dist <= move + self.target.radius:
            # Hit!
            self._on_hit(all_enemies)
        else:
            nx, ny = normalize(dx, dy)
            self.x += nx * move
            self.y += ny * move

    # ── hit logic ────────────────────────────────────────────────────────
    def _on_hit(self, all_enemies: list):
        self.alive = False

        if self.splash_radius > 0:
            # Splash damage
            for enemy in all_enemies:
                if not enemy.alive:
                    continue
                if distance(self.x, self.y, enemy.x, enemy.y) <= self.splash_radius:
                    enemy.take_damage(self.damage)
                    if self.slow_amount > 0:
                        enemy.apply_slow(self.slow_amount, self.slow_duration)
        else:
            # Single-target
            if self.target and self.target.alive:
                self.target.take_damage(self.damage)
                if self.slow_amount > 0:
                    self.target.apply_slow(self.slow_amount, self.slow_duration)

        # Chain lightning
        if self.chain_count > 0 and self.target:
            chained = {self.target}
            current = self.target
            for _ in range(self.chain_count):
                nearest = None
                nearest_dist = float("inf")
                for enemy in all_enemies:
                    if not enemy.alive or enemy in chained:
                        continue
                    d = distance(current.x, current.y, enemy.x, enemy.y)
                    if d < nearest_dist and d <= 80:
                        nearest_dist = d
                        nearest = enemy
                if nearest is None:
                    break
                nearest.take_damage(self.damage * 0.6)
                chained.add(nearest)
                current = nearest

    # ── rendering ────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface):
        if not self.alive:
            return
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
