"""Wave manager – spawns enemies in escalating waves."""

from __future__ import annotations
from enemy import Enemy
from settings import BOSS_WAVE_INTERVAL


class WaveManager:
    """Generates and spawns waves of enemies."""

    def __init__(self, waypoints: list[tuple[float, float]]):
        self.waypoints = waypoints
        self.wave_number = 0
        self.active = False       # True while a wave is being spawned
        self.wave_complete = True  # True when all enemies of wave are spawned

        # Spawn queue: list of (enemy_type, delay_before_spawn)
        self._queue: list[tuple[str, float]] = []
        self._spawn_timer: float = 0.0

    # ── wave generation ──────────────────────────────────────────────────
    def start_next_wave(self) -> int:
        """Build the next wave queue and return the wave number."""
        self.wave_number += 1
        self.active = True
        self.wave_complete = False
        self._queue = self._generate_wave(self.wave_number)
        self._spawn_timer = 0.0
        return self.wave_number

    def _generate_wave(self, n: int) -> list[tuple[str, float]]:
        """Procedurally generate groups for wave *n*."""
        queue: list[tuple[str, float]] = []

        # Boss every BOSS_WAVE_INTERVAL waves – spawns FIRST to soak damage
        if n % BOSS_WAVE_INTERVAL == 0:
            queue.append(("boss", 0.0))

        # Grunt group – scales with wave
        grunt_count = round((5 + n * 2) * 1.1)
        grunt_interval = max(0.3, 0.8 - n * 0.02)
        gap = 3.0 if queue else 0.0  # gap after boss
        for i in range(grunt_count):
            queue.append(("grunt", grunt_interval if i > 0 else gap))

        # Runners appear from wave 3
        if n >= 3:
            runner_count = round((2 + n) * 1.1)
            runner_interval = max(0.25, 0.5 - n * 0.015)
            queue.append(("runner", 2.0))  # gap between groups
            for i in range(runner_count):
                queue.append(("runner", runner_interval if i > 0 else 0.0))

        # Tanks from wave 5
        if n >= 5:
            tank_count = max(1, round((n // 3) * 1.1))
            queue.append(("tank", 2.5))
            for i in range(tank_count):
                queue.append(("tank", 1.2 if i > 0 else 0.0))

        # Healers from wave 7
        if n >= 7:
            healer_count = max(1, round((n // 4) * 1.1))
            queue.append(("healer", 2.0))
            for i in range(healer_count):
                queue.append(("healer", 1.0 if i > 0 else 0.0))

        return queue

    # ── per-frame update ─────────────────────────────────────────────────
    def update(self, dt: float, enemies: list):
        """Spawns enemies from queue. Appends new Enemy objects to *enemies*."""
        if not self.active or not self._queue:
            if self.active and not self._queue:
                self.wave_complete = True
                self.active = False
            return

        self._spawn_timer -= dt
        while self._queue and self._spawn_timer <= 0:
            enemy_type, delay = self._queue.pop(0)
            enemies.append(Enemy(enemy_type, list(self.waypoints)))
            if self._queue:
                self._spawn_timer += self._queue[0][1]
            else:
                break

    def all_spawned(self) -> bool:
        return self.wave_complete
