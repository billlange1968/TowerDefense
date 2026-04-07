"""UI – HUD bar, side panel with tower buttons, control bar, and tower info."""

from __future__ import annotations
import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    HUD_HEIGHT, MAP_AREA_W, MAP_AREA_H,
    PANEL_X, PANEL_Y, PANEL_W, PANEL_H,
    CONTROL_BAR_Y, CONTROL_BAR_H,
    TILE_SIZE, MAP_AREA_X, MAP_AREA_Y,
    TOWER_DATA, UPGRADE_LEVELS,
    COL_HUD_BG, COL_PANEL_BG, COL_CONTROL_BG,
    COL_WHITE, COL_YELLOW, COL_RED, COL_GREEN, COL_GRAY,
    COL_DARK_GRAY, COL_BLUE, COL_ORANGE, COL_CYAN,
)


class Button:
    """Simple clickable rectangle."""

    def __init__(self, x: int, y: int, w: int, h: int,
                 text: str, color: tuple, text_color: tuple = COL_WHITE):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.enabled = True
        self.hovered = False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        col = self.color if self.enabled else COL_DARK_GRAY
        if self.hovered and self.enabled:
            col = tuple(min(c + 30, 255) for c in col)
        pygame.draw.rect(surface, col, self.rect)
        pygame.draw.rect(surface, COL_WHITE if self.enabled else COL_GRAY, self.rect, 1)
        txt_surf = font.render(self.text, True, self.text_color if self.enabled else COL_GRAY)
        tx = self.rect.x + (self.rect.w - txt_surf.get_width()) // 2
        ty = self.rect.y + (self.rect.h - txt_surf.get_height()) // 2
        surface.blit(txt_surf, (tx, ty))

    def contains(self, pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)


class UI:
    """Manages all UI drawing and tower-button interaction."""

    TOWER_ORDER = ["arrow", "cannon", "ice", "lightning", "sniper"]

    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont("consolas", 14)
        self.font_big = pygame.font.SysFont("consolas", 16, bold=True)
        self.font_title = pygame.font.SysFont("consolas", 22, bold=True)

        # Tower selection buttons
        self.tower_buttons: list[tuple[str, Button]] = []
        btn_w, btn_h = PANEL_W - 20, 32
        start_y = PANEL_Y + 10
        for i, ttype in enumerate(self.TOWER_ORDER):
            data = TOWER_DATA[ttype]
            label = f"{data['name']} ${data['cost']}"
            btn = Button(PANEL_X + 10, start_y + i * (btn_h + 6), btn_w, btn_h,
                         label, data["color"])
            self.tower_buttons.append((ttype, btn))

        # Action buttons
        action_y = PANEL_Y + PANEL_H - 110
        self.btn_upgrade = Button(PANEL_X + 10, action_y, btn_w, btn_h,
                                  "Upgrade", COL_GREEN)
        self.btn_sell = Button(PANEL_X + 10, action_y + btn_h + 6, btn_w, btn_h,
                               "Sell", COL_RED)

        # Control bar buttons
        cb_btn_w = 100
        self.btn_pause = Button(10, CONTROL_BAR_Y + 5, cb_btn_w, 28, "Pause", COL_BLUE)
        self.btn_speed = Button(120, CONTROL_BAR_Y + 5, cb_btn_w, 28, "Speed: 1x", COL_BLUE)
        self.btn_next_wave = Button(230, CONTROL_BAR_Y + 5, cb_btn_w + 20, 28,
                                     "Next Wave", COL_ORANGE)

    # ── drawing ──────────────────────────────────────────────────────────
    def draw(self, surface: pygame.Surface, game_state):
        self._draw_hud(surface, game_state)
        self._draw_panel(surface, game_state)
        self._draw_control_bar(surface, game_state)
        self._draw_placement_preview(surface, game_state)

    def _draw_hud(self, surface: pygame.Surface, gs):
        pygame.draw.rect(surface, COL_HUD_BG, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        lives_text = self.font_big.render(f"♥ Lives: {gs.lives}", True, COL_RED)
        gold_text = self.font_big.render(f"$ Gold: {gs.gold}", True, COL_YELLOW)
        wave_text = self.font_big.render(f"Wave: {gs.wave_number}", True, COL_WHITE)
        score_text = self.font_big.render(f"Score: {gs.score}", True, COL_WHITE)

        surface.blit(lives_text, (10, 10))
        surface.blit(gold_text, (170, 10))
        surface.blit(wave_text, (370, 10))
        surface.blit(score_text, (530, 10))

    def _draw_panel(self, surface: pygame.Surface, gs):
        pygame.draw.rect(surface, COL_PANEL_BG, (PANEL_X, PANEL_Y, PANEL_W, PANEL_H))
        pygame.draw.line(surface, COL_GRAY, (PANEL_X, PANEL_Y),
                         (PANEL_X, PANEL_Y + PANEL_H))

        # Tower buttons
        for ttype, btn in self.tower_buttons:
            cost = TOWER_DATA[ttype]["cost"]
            btn.enabled = gs.gold >= cost and gs.state == "playing"
            btn.draw(surface, self.font)
            # Highlight active selection
            if gs.placing_tower == ttype:
                pygame.draw.rect(surface, COL_YELLOW, btn.rect, 2)

        # Selected tower info
        if gs.selected_tower is not None:
            self._draw_tower_info(surface, gs.selected_tower)

    def _draw_tower_info(self, surface: pygame.Surface, tower):
        info_x = PANEL_X + 8
        info_y = PANEL_Y + 240
        lines = [
            f"── {tower.name} Lv{tower.level + 1} ──",
            f"Damage: {tower.damage:.0f}",
            f"Range:  {tower.range:.0f}",
            f"Rate:   {tower.fire_rate:.2f}s",
        ]
        uc = tower.upgrade_cost()
        if uc is not None:
            lines.append(f"Upgrade: ${uc}")
        lines.append(f"Sell:    ${tower.sell_value}")

        for i, line in enumerate(lines):
            col = COL_CYAN if i == 0 else COL_WHITE
            txt = self.font.render(line, True, col)
            surface.blit(txt, (info_x, info_y + i * 18))

        # Upgrade / sell buttons
        if tower.can_upgrade():
            self.btn_upgrade.text = f"Upgrade ${uc}"
            self.btn_upgrade.enabled = uc is not None and uc <= getattr(
                self, '_cached_gold', 99999)
        else:
            self.btn_upgrade.text = "MAX"
            self.btn_upgrade.enabled = False
        self.btn_upgrade.draw(surface, self.font)
        self.btn_sell.text = f"Sell ${tower.sell_value}"
        self.btn_sell.draw(surface, self.font)

    def _draw_control_bar(self, surface: pygame.Surface, gs):
        pygame.draw.rect(surface, COL_CONTROL_BG,
                         (0, CONTROL_BAR_Y, SCREEN_WIDTH, CONTROL_BAR_H))

        self.btn_pause.text = "Resume" if gs.state == "paused" else "Pause"
        self.btn_speed.text = f"Speed: {gs.speed}x"
        self.btn_next_wave.enabled = gs.wave_ready and gs.state == "playing"

        self.btn_pause.draw(surface, self.font)
        self.btn_speed.draw(surface, self.font)
        self.btn_next_wave.draw(surface, self.font)

        # State label
        if gs.state == "paused":
            label = self.font_big.render("PAUSED", True, COL_YELLOW)
            surface.blit(label, (SCREEN_WIDTH - 100, CONTROL_BAR_Y + 10))
        elif gs.state == "game_over":
            label = self.font_big.render("GAME OVER", True, COL_RED)
            surface.blit(label, (SCREEN_WIDTH - 130, CONTROL_BAR_Y + 10))

    def _draw_placement_preview(self, surface: pygame.Surface, gs):
        """Draw a ghost tower at the mouse position when placing."""
        if gs.placing_tower is None or gs.state != "playing":
            return
        mx, my = pygame.mouse.get_pos()
        # Check bounds
        if not (MAP_AREA_X <= mx < MAP_AREA_X + MAP_AREA_W and
                MAP_AREA_Y <= my < MAP_AREA_Y + MAP_AREA_H):
            return
        from utils import pixel_to_grid
        col, row = pixel_to_grid(mx, my)
        cx = MAP_AREA_X + col * TILE_SIZE + TILE_SIZE // 2
        cy = MAP_AREA_Y + row * TILE_SIZE + TILE_SIZE // 2
        data = TOWER_DATA[gs.placing_tower]
        color = data["color"]
        size = TILE_SIZE - 6
        can_build = gs.game_map.is_buildable(col, row) and not gs.tower_at(col, row)

        # Ghost square
        ghost = pygame.Surface((size, size), pygame.SRCALPHA)
        a = 140 if can_build else 80
        ghost.fill((*color, a))
        surface.blit(ghost, (cx - size // 2, cy - size // 2))

        # Range preview
        rng = data["range"]
        range_surf = pygame.Surface((int(rng * 2), int(rng * 2)), pygame.SRCALPHA)
        rc = COL_GREEN if can_build else COL_RED
        pygame.draw.circle(range_surf, (*rc[:3], 30), (int(rng), int(rng)), int(rng))
        pygame.draw.circle(range_surf, (*rc[:3], 60), (int(rng), int(rng)), int(rng), 1)
        surface.blit(range_surf, (cx - int(rng), cy - int(rng)))

    # ── update hover states ─────────────────────────────────────────────
    def update_hover(self, pos: tuple[int, int], gold: int):
        """Call each frame with mouse pos to update button hover states."""
        self._cached_gold = gold
        all_buttons = [btn for _, btn in self.tower_buttons]
        all_buttons += [self.btn_upgrade, self.btn_sell,
                        self.btn_pause, self.btn_speed, self.btn_next_wave]
        for btn in all_buttons:
            btn.hovered = btn.contains(pos)

    # ── hit tests ────────────────────────────────────────────────────────
    def tower_button_at(self, pos: tuple[int, int]) -> str | None:
        for ttype, btn in self.tower_buttons:
            if btn.contains(pos) and btn.enabled:
                return ttype
        return None

    def upgrade_clicked(self, pos: tuple[int, int]) -> bool:
        return self.btn_upgrade.contains(pos) and self.btn_upgrade.enabled

    def sell_clicked(self, pos: tuple[int, int]) -> bool:
        return self.btn_sell.contains(pos)

    def pause_clicked(self, pos: tuple[int, int]) -> bool:
        return self.btn_pause.contains(pos)

    def speed_clicked(self, pos: tuple[int, int]) -> bool:
        return self.btn_speed.contains(pos)

    def next_wave_clicked(self, pos: tuple[int, int]) -> bool:
        return self.btn_next_wave.contains(pos) and self.btn_next_wave.enabled

    # ── menu / game over screens ─────────────────────────────────────────
    def draw_main_menu(self, surface: pygame.Surface):
        surface.fill((15, 15, 30))
        title = self.font_title.render("TOWER DEFENSE", True, COL_YELLOW)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 180))
        sub = self.font_big.render("Press ENTER to Start", True, COL_WHITE)
        surface.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 280))
        sub2 = self.font.render("Press Q to Quit", True, COL_GRAY)
        surface.blit(sub2, (SCREEN_WIDTH // 2 - sub2.get_width() // 2, 340))

    def draw_game_over(self, surface: pygame.Surface, score: int, wave: int):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))
        title = self.font_title.render("GAME OVER", True, COL_RED)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
        sc = self.font_big.render(f"Score: {score}   Wave: {wave}", True, COL_YELLOW)
        surface.blit(sc, (SCREEN_WIDTH // 2 - sc.get_width() // 2, 270))
        sub = self.font_big.render("Press ENTER to Restart | Q to Quit", True, COL_WHITE)
        surface.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 330))
