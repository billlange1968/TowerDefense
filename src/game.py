"""Game state manager – ties everything together."""

from __future__ import annotations
import pygame
from settings import (
    STARTING_LIVES, STARTING_GOLD,
    MAP_AREA_X, MAP_AREA_Y, MAP_AREA_W, MAP_AREA_H,
    TILE_SIZE, WAVE_INTERMISSION,
)
from map import Map
from tower import Tower
from wave_manager import WaveManager
from ui import UI
from utils import pixel_to_grid


class Game:
    """Central game-state object."""

    def __init__(self):
        self.ui = UI()
        self.reset()

    def reset(self):
        self.state: str = "menu"  # menu | playing | paused | game_over

        # Core state
        self.lives: int = STARTING_LIVES
        self.gold: int = STARTING_GOLD
        self.score: int = 0
        self.wave_number: int = 0
        self.speed: int = 1  # 1 or 2

        # Map & managers
        self.game_map = Map()
        self.wave_manager = WaveManager(self.game_map.waypoints)
        self.enemies: list = []
        self.towers: list[Tower] = []
        self.projectiles: list = []

        # UI interaction
        self.placing_tower: str | None = None
        self.selected_tower: Tower | None = None

        # Wave intermission
        self.wave_ready: bool = True
        self.intermission_timer: float = 0.0

    # ── tower helpers ────────────────────────────────────────────────────
    def tower_at(self, col: int, row: int) -> Tower | None:
        for t in self.towers:
            if t.col == col and t.row == row:
                return t
        return None

    def place_tower(self, tower_type: str, col: int, row: int) -> bool:
        from settings import TOWER_DATA
        cost = TOWER_DATA[tower_type]["cost"]
        if self.gold < cost:
            return False
        if not self.game_map.is_buildable(col, row):
            return False
        if self.tower_at(col, row) is not None:
            return False
        tower = Tower(tower_type, col, row)
        self.towers.append(tower)
        self.gold -= cost
        return True

    def sell_tower(self, tower: Tower):
        self.gold += tower.sell_value
        self.towers.remove(tower)
        if self.selected_tower is tower:
            self.selected_tower = None

    def upgrade_tower(self, tower: Tower) -> bool:
        cost = tower.upgrade_cost()
        if cost is None or self.gold < cost:
            return False
        tower.upgrade()
        self.gold -= cost
        return True

    # ── event handling ───────────────────────────────────────────────────
    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            # Right-click cancel placement
            self.placing_tower = None
            self.selected_tower = None

    def _handle_key(self, key: int):
        if self.state == "menu":
            if key == pygame.K_RETURN:
                self.state = "playing"
            elif key == pygame.K_q:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif self.state == "game_over":
            if key == pygame.K_RETURN:
                self.reset()
                self.state = "playing"
            elif key == pygame.K_q:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
        elif self.state == "playing":
            if key == pygame.K_ESCAPE:
                self.placing_tower = None
                self.selected_tower = None
            elif key == pygame.K_p:
                self.state = "paused"
            elif key == pygame.K_SPACE and self.wave_ready:
                self._start_next_wave()
        elif self.state == "paused":
            if key == pygame.K_p or key == pygame.K_ESCAPE:
                self.state = "playing"

    def _handle_click(self, pos: tuple[int, int]):
        if self.state not in ("playing", "paused"):
            return

        # --- Control bar buttons ---
        if self.ui.pause_clicked(pos):
            self.state = "paused" if self.state == "playing" else "playing"
            return
        if self.ui.speed_clicked(pos):
            self.speed = 2 if self.speed == 1 else 1
            return
        if self.ui.next_wave_clicked(pos) and self.wave_ready:
            self._start_next_wave()
            return

        if self.state == "paused":
            return

        # --- Panel tower buttons ---
        ttype = self.ui.tower_button_at(pos)
        if ttype is not None:
            self.placing_tower = ttype
            self.selected_tower = None
            return

        # --- Upgrade / sell buttons (only when tower selected) ---
        if self.selected_tower is not None:
            if self.ui.upgrade_clicked(pos):
                self.upgrade_tower(self.selected_tower)
                return
            if self.ui.sell_clicked(pos):
                self.sell_tower(self.selected_tower)
                return

        # --- Map clicks ---
        if (MAP_AREA_X <= pos[0] < MAP_AREA_X + MAP_AREA_W and
                MAP_AREA_Y <= pos[1] < MAP_AREA_Y + MAP_AREA_H):
            col, row = pixel_to_grid(pos[0], pos[1])
            if self.placing_tower is not None:
                if self.place_tower(self.placing_tower, col, row):
                    # Keep placing mode (shift-like behaviour)
                    pass
                return
            else:
                # Select existing tower
                t = self.tower_at(col, row)
                self.selected_tower = t
                return

        # Click outside map/panel — deselect
        self.selected_tower = None
        self.placing_tower = None

    def _start_next_wave(self):
        self.wave_number = self.wave_manager.start_next_wave()
        self.wave_ready = False
        self.intermission_timer = 0.0

    # ── per-frame update ─────────────────────────────────────────────────
    def update(self, dt: float):
        if self.state != "playing":
            return

        effective_dt = dt * self.speed

        # Spawn enemies
        self.wave_manager.update(effective_dt, self.enemies)

        # Update enemies
        for enemy in self.enemies:
            enemy.update(effective_dt, self.enemies)

        # Update towers → they may add projectiles
        for tower in self.towers:
            tower.update(effective_dt, self.enemies, self.projectiles)

        # Update projectiles
        for proj in self.projectiles:
            proj.update(effective_dt, self.enemies)

        # Process dead enemies / reached end
        for enemy in self.enemies[:]:
            if not enemy.alive:
                if enemy.reached_end:
                    self.lives -= enemy.damage
                    if self.lives <= 0:
                        self.lives = 0
                        self.state = "game_over"
                        return
                else:
                    self.gold += enemy.reward
                    self.score += enemy.reward
                self.enemies.remove(enemy)

        # Remove dead projectiles
        self.projectiles = [p for p in self.projectiles if p.alive]

        # Wave completion / intermission
        if (self.wave_manager.all_spawned() and
                len(self.enemies) == 0 and
                not self.wave_ready and
                self.wave_number > 0):
            # Wave cleared – award bonus
            bonus = 25 + self.wave_number * 10
            self.gold += bonus
            self.score += bonus
            self.wave_ready = True

    # ── drawing ──────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface):
        if self.state == "menu":
            self.ui.draw_main_menu(surface)
            return

        # Map
        self.game_map.draw(surface)

        # Enemies
        for enemy in self.enemies:
            enemy.draw(surface)

        # Towers
        for tower in self.towers:
            tower.draw(surface, selected=(tower is self.selected_tower))

        # Projectiles
        for proj in self.projectiles:
            proj.draw(surface)

        # UI overlay
        self.ui.update_hover(pygame.mouse.get_pos(), self.gold)
        self.ui.draw(surface, self)

        # Game over overlay
        if self.state == "game_over":
            self.ui.draw_game_over(surface, self.score, self.wave_number)
