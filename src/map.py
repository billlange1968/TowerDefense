"""Map loading, rendering, and random path generation."""

from __future__ import annotations
import json
import os
import random
import pygame
from settings import (
    TILE_SIZE, MAP_COLS, MAP_ROWS,
    MAP_AREA_X, MAP_AREA_Y,
    TILE_GROUND, TILE_PATH, TILE_ENTRY, TILE_EXIT,
    COL_GROUND, COL_PATH, COL_ENTRY, COL_EXIT, COL_GRID_LINE,
    MAPS_DIR,
)
from utils import grid_to_pixel


class Map:
    """Tile-based map with a randomly generated path each game."""

    def __init__(self, level_file: str = "level_01.json"):
        self.grid: list[list[int]] = []
        self.waypoints: list[tuple[float, float]] = []  # pixel centres
        self.entry_cell: tuple[int, int] = (0, 0)
        self.exit_cell: tuple[int, int] = (0, 0)
        self._load_random(level_file)

    # ── loading ──────────────────────────────────────────────────────────
    def _load_random(self, filename: str):
        """Load the reference map to get path length, then generate a random path."""
        ref_path = os.path.join(MAPS_DIR, filename)
        with open(ref_path, "r") as f:
            data = json.load(f)

        ref_grid = data["grid"]
        target_length = sum(
            1 for row in ref_grid for tile in row
            if tile in (TILE_PATH, TILE_ENTRY, TILE_EXIT)
        )

        result = self._generate_random_path(target_length)
        if result is not None:
            self.grid, wp_cells, self.entry_cell, self.exit_cell = result
            self.waypoints = [grid_to_pixel(c, r) for c, r in wp_cells]
        else:
            # Fallback to the reference map
            self._load_fallback(data)

    def _load_fallback(self, data: dict):
        """Use the original map data as a fallback."""
        self.grid = data["grid"]
        for r, row in enumerate(self.grid):
            for c, tile in enumerate(row):
                if tile == TILE_ENTRY:
                    self.entry_cell = (c, r)
                elif tile == TILE_EXIT:
                    self.exit_cell = (c, r)
        self.waypoints = [
            grid_to_pixel(wp[0], wp[1]) for wp in data["waypoints"]
        ]

    # ── random path generation ───────────────────────────────────────────
    def _generate_random_path(self, target_length: int):
        """Try to generate a valid random serpentine path of *target_length* tiles."""
        for _ in range(500):
            num_h = random.choice([3, 5])
            result = self._try_serpentine(target_length, num_h)
            if result is not None:
                return result
        return None

    def _try_serpentine(self, target_length: int, num_h: int):
        """Attempt a serpentine with *num_h* horizontal segments (must be odd)."""
        rows = self._pick_rows(num_h)
        if rows is None:
            return None

        v_total = sum(rows[i + 1] - rows[i] for i in range(num_h - 1))
        h_required = target_length - 1 - v_total
        if h_required < num_h * 2:
            return None

        # Alternating-sign constraint: L0 - L1 + L2 - … = MAP_COLS - 1
        # Plus sum constraint:          L0 + L1 + L2 + … = h_required
        diff = h_required - (MAP_COLS - 1)
        if diff % 2 != 0 or diff < 0:
            return None

        num_left = num_h // 2          # odd-indexed (left-going) segments
        num_right = num_h - num_left   # even-indexed (right-going) segments
        sum_l = diff // 2
        sum_r = h_required - sum_l

        if num_left > 0 and sum_l < num_left * 2:
            return None
        if sum_r < num_right * 2:
            return None

        left_lens = (self._random_partition(sum_l, num_left, 2, MAP_COLS - 1)
                     if num_left > 0 else [])
        right_lens = self._random_partition(sum_r, num_right, 2, MAP_COLS - 1)
        if right_lens is None or (num_left > 0 and left_lens is None):
            return None

        # Interleave right / left lengths
        seg_lengths: list[int] = []
        ri = li = 0
        for i in range(num_h):
            if i % 2 == 0:
                seg_lengths.append(right_lens[ri]); ri += 1
            else:
                seg_lengths.append(left_lens[li]); li += 1

        # Compute running column positions and validate bounds
        end_cols: list[int] = []
        col = 0
        for i in range(num_h):
            col += (1 if i % 2 == 0 else -1) * seg_lengths[i]
            if col < 0 or col > MAP_COLS - 1:
                return None
            end_cols.append(col)
        if end_cols[-1] != MAP_COLS - 1:
            return None

        # ── build waypoint list (grid coords) ───────────────────────────
        wp_cells: list[tuple[int, int]] = [(0, rows[0])]
        for i in range(num_h):
            wp_cells.append((end_cols[i], rows[i]))
            if i < num_h - 1:
                wp_cells.append((end_cols[i], rows[i + 1]))

        # ── fill the grid ────────────────────────────────────────────────
        grid = [[TILE_GROUND] * MAP_COLS for _ in range(MAP_ROWS)]
        for j in range(len(wp_cells) - 1):
            c1, r1 = wp_cells[j]
            c2, r2 = wp_cells[j + 1]
            if r1 == r2:                       # horizontal segment
                step = 1 if c2 >= c1 else -1
                for c in range(c1, c2 + step, step):
                    grid[r1][c] = TILE_PATH
            else:                               # vertical segment
                step = 1 if r2 >= r1 else -1
                for r in range(r1, r2 + step, step):
                    grid[r][c1] = TILE_PATH

        entry = wp_cells[0]
        exit_cell = wp_cells[-1]
        grid[entry[1]][entry[0]] = TILE_ENTRY
        grid[exit_cell[1]][exit_cell[0]] = TILE_EXIT

        return grid, wp_cells, entry, exit_cell

    # ── helpers ──────────────────────────────────────────────────────────
    def _pick_rows(self, num_h: int, min_gap: int = 2) -> list[int] | None:
        """Pick *num_h* distinct rows in [1, MAP_ROWS-2] with >= *min_gap* between them."""
        lo, hi = 1, MAP_ROWS - 2
        for _ in range(50):
            rows = sorted(random.sample(range(lo, hi + 1), num_h))
            if all(rows[i + 1] - rows[i] >= min_gap for i in range(num_h - 1)):
                return rows
        return None

    @staticmethod
    def _random_partition(total: int, n: int, min_val: int = 2,
                          max_val: int | None = None) -> list[int] | None:
        """Split *total* into *n* parts each in [min_val, max_val]."""
        if n <= 0:
            return []
        if total < n * min_val:
            return None
        if max_val is not None and total > n * max_val:
            return None
        parts = [min_val] * n
        remaining = total - n * min_val
        for _ in range(remaining):
            eligible = [i for i in range(n)
                        if max_val is None or parts[i] < max_val]
            if not eligible:
                return None
            parts[random.choice(eligible)] += 1
        random.shuffle(parts)
        return parts

    # ── queries ──────────────────────────────────────────────────────────
    def is_buildable(self, col: int, row: int) -> bool:
        if 0 <= col < MAP_COLS and 0 <= row < MAP_ROWS:
            return self.grid[row][col] == TILE_GROUND
        return False

    def get_spawn_pos(self) -> tuple[float, float]:
        return grid_to_pixel(*self.entry_cell)

    # ── rendering ────────────────────────────────────────────────────────
    _TILE_COLOURS = {
        TILE_GROUND: COL_GROUND,
        TILE_PATH: COL_PATH,
        TILE_ENTRY: COL_ENTRY,
        TILE_EXIT: COL_EXIT,
    }

    def draw(self, surface: pygame.Surface):
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                tile = self.grid[r][c]
                colour = self._TILE_COLOURS.get(tile, COL_GROUND)
                rect = pygame.Rect(
                    MAP_AREA_X + c * TILE_SIZE,
                    MAP_AREA_Y + r * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )
                pygame.draw.rect(surface, colour, rect)
                pygame.draw.rect(surface, COL_GRID_LINE, rect, 1)
