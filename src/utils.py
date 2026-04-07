"""Utility helpers: math, geometry, grid conversions."""

from __future__ import annotations
import math
from settings import TILE_SIZE, MAP_AREA_X, MAP_AREA_Y


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Euclidean distance between two points."""
    return math.hypot(x2 - x1, y2 - y1)


def grid_to_pixel(col: int, row: int) -> tuple[float, float]:
    """Return the pixel centre of a grid cell (accounting for map offset)."""
    px = MAP_AREA_X + col * TILE_SIZE + TILE_SIZE // 2
    py = MAP_AREA_Y + row * TILE_SIZE + TILE_SIZE // 2
    return (px, py)


def pixel_to_grid(px: float, py: float) -> tuple[int, int]:
    """Return the grid (col, row) for a pixel position."""
    col = int((px - MAP_AREA_X) // TILE_SIZE)
    row = int((py - MAP_AREA_Y) // TILE_SIZE)
    return (col, row)


def normalize(dx: float, dy: float) -> tuple[float, float]:
    """Return a unit vector, or (0,0) if length is 0."""
    length = math.hypot(dx, dy)
    if length == 0:
        return (0.0, 0.0)
    return (dx / length, dy / length)


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t
