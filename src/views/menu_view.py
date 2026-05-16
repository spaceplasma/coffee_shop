# menu_view.py - Menu editor with price controls

import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TAB_BAR_HEIGHT,
    DARK_BROWN, MEDIUM_BROWN, LIGHT_BROWN, CREAM, WARM_ORANGE,
    WHITE, BLACK, GRAY, GREEN, RED,
    SEASON_COLORS, SEASON_TEXT_COLORS,
    PRICE_MIN, PRICE_MAX, PRICE_STEP,
)
from src.ui import Button, Panel, draw_text, get_font, draw_stars

CONTENT_TOP = HUD_HEIGHT
CONTENT_BOTTOM = SCREEN_HEIGHT - TAB_BAR_HEIGHT
CONTENT_H = CONTENT_BOTTOM - CONTENT_TOP

CARD_W = 280
CARD_H = 120
CARD_PAD = 12
CARDS_PER_ROW = 4


class MenuView:
    def __init__(self, game):
        self.game = game
        self.scroll_y = 0
        self.max_scroll = 0
        # Map item name -> (minus_btn, plus_btn, toggle_btn)
        self._buttons = {}
        self._rebuild_buttons()

    def _rebuild_buttons(self):
        self._buttons = {}
        items = self.game.all_items
        for i, item in enumerate(items):
            col = i % CARDS_PER_ROW
            row = i // CARDS_PER_ROW
            cx = 20 + col * (CARD_W + CARD_PAD)
            cy = CONTENT_TOP + 20 + row * (CARD_H + CARD_PAD)
            name = item.name
            minus = Button(cx + CARD_W - 100, cy + CARD_H - 38, 26, 26,
                           "-", color=MEDIUM_BROWN, font_size=18)
            plus = Button(cx + CARD_W - 40, cy + CARD_H - 38, 26, 26,
                          "+", color=(80, 160, 80), font_size=18)
            toggle = Button(cx + 4, cy + CARD_H - 38, 60, 26,
                            "", color=GREEN, font_size=12)
            self._buttons[name] = (minus, plus, toggle)

    def handle_event(self, event):
        items = self.game.all_items
        for i, item in enumerate(items):
            if item.name not in self._buttons:
                continue
            minus_btn, plus_btn, toggle_btn = self._buttons[item.name]
            col = i % CARDS_PER_ROW
            row = i // CARDS_PER_ROW
            cx = 20 + col * (CARD_W + CARD_PAD)
            cy = CONTENT_TOP + 20 + row * (CARD_H + CARD_PAD) - self.scroll_y

            # Reposition buttons for current scroll
            minus_btn.rect.topleft = (cx + CARD_W - 100, cy + CARD_H - 38)
            plus_btn.rect.topleft = (cx + CARD_W - 40, cy + CARD_H - 38)
            toggle_btn.rect.topleft = (cx + 4, cy + CARD_H - 38)

            if minus_btn.handle_event(event):
                item.price = round(max(PRICE_MIN, item.price - PRICE_STEP), 2)
            if plus_btn.handle_event(event):
                item.price = round(min(PRICE_MAX, item.price + PRICE_STEP), 2)
            if toggle_btn.handle_event(event):
                item.enabled = not item.enabled

        # Scroll
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, min(self.max_scroll, self.scroll_y - event.y * 20))

    def draw(self, surface):
        surface.fill((235, 225, 205))

        # Clip to content area
        clip_rect = pygame.Rect(0, CONTENT_TOP, SCREEN_WIDTH, CONTENT_H)
        surface.set_clip(clip_rect)

        items = self.game.all_items
        season = self.game.current_season
        available_names = {item.name for item in self.game.available_items}

        rows = (len(items) + CARDS_PER_ROW - 1) // CARDS_PER_ROW
        total_h = rows * (CARD_H + CARD_PAD) + 20
        self.max_scroll = max(0, total_h - CONTENT_H + 40)

        for i, item in enumerate(items):
            col = i % CARDS_PER_ROW
            row = i // CARDS_PER_ROW
            cx = 20 + col * (CARD_W + CARD_PAD)
            cy = CONTENT_TOP + 20 + row * (CARD_H + CARD_PAD) - self.scroll_y

            # Skip if off-screen
            if cy + CARD_H < CONTENT_TOP or cy > CONTENT_BOTTOM:
                continue

            in_season = item.name in available_names
            self._draw_card(surface, item, cx, cy, season, in_season)

        surface.set_clip(None)

        # Header
        header_surf = pygame.Surface((SCREEN_WIDTH, 32), pygame.SRCALPHA)
        header_surf.fill((62, 39, 35, 220))
        surface.blit(header_surf, (0, CONTENT_TOP))
        draw_text(surface, f"Menu Editor  —  {season} Items Available",
                  SCREEN_WIDTH // 2, CONTENT_TOP + 7, size=15,
                  color=CREAM, bold=True, center=True)

        # Legend
        legend_y = CONTENT_TOP + 5
        for i, (s, col) in enumerate([("Spring", (144, 238, 144)),
                                       ("Summer", (135, 206, 235)),
                                       ("Fall",   (210, 105, 30)),
                                       ("Winter", (176, 224, 230))]):
            lx = SCREEN_WIDTH - 380 + i * 90
            pygame.draw.circle(surface, col, (lx, legend_y + 10), 7)
            draw_text(surface, s, lx + 10, legend_y + 3, size=10, color=CREAM)

        # Scroll indicator
        if self.max_scroll > 0:
            draw_text(surface, "Scroll ▼", SCREEN_WIDTH - 80,
                      CONTENT_BOTTOM - 22, size=12, color=MEDIUM_BROWN)

    def _draw_card(self, surface, item, cx, cy, current_season, in_season):
        # Card background
        if not in_season:
            bg = (200, 190, 175)
            border = GRAY
        elif not item.enabled:
            bg = (195, 185, 170)
            border = GRAY
        else:
            bg = (252, 246, 232)
            border = MEDIUM_BROWN

        pygame.draw.rect(surface, bg, (cx, cy, CARD_W, CARD_H), border_radius=10)
        pygame.draw.rect(surface, border, (cx, cy, CARD_W, CARD_H), 2, border_radius=10)

        # Seasonal badge
        if item.seasonal:
            s_color = SEASON_COLORS.get(item.seasonal, GRAY)
            t_color = SEASON_TEXT_COLORS.get(item.seasonal, (0, 0, 0))
            badge_rect = pygame.Rect(cx + CARD_W - 72, cy + 4, 68, 20)
            pygame.draw.rect(surface, s_color, badge_rect, border_radius=5)
            draw_text(surface, item.seasonal, badge_rect.centerx,
                      badge_rect.y + 3, size=10, color=t_color, bold=True, center=True)
            if not in_season:
                draw_text(surface, "Off-season", cx + CARD_W - 72,
                          cy + 26, size=9, color=GRAY)

        # Item name
        draw_text(surface, item.name, cx + 8, cy + 8, size=14,
                  color=DARK_BROWN if in_season else GRAY, bold=True)

        # Description
        draw_text(surface, item.description, cx + 8, cy + 28, size=10, color=GRAY)

        # Cost & margin
        margin = item.profit_margin() * 100
        margin_color = GREEN if margin > 40 else (WARM_ORANGE if margin > 20 else RED)
        draw_text(surface, f"Cost: ${item.base_cost:.2f}", cx + 8, cy + 48,
                  size=11, color=MEDIUM_BROWN)
        draw_text(surface, f"Margin: {margin:.0f}%", cx + 95, cy + 48,
                  size=11, color=margin_color, bold=True)

        # Price display
        draw_text(surface, f"${item.price:.2f}", cx + CARD_W // 2, cy + CARD_H - 30,
                  size=20, color=DARK_BROWN, bold=True, center=True)

        # Buttons
        if item.name in self._buttons:
            minus_btn, plus_btn, toggle_btn = self._buttons[item.name]
            minus_btn.rect.topleft = (cx + CARD_W - 100, cy + CARD_H - 38)
            plus_btn.rect.topleft = (cx + CARD_W - 40, cy + CARD_H - 38)
            toggle_btn.rect.topleft = (cx + 4, cy + CARD_H - 38)
            toggle_btn.text = "ON" if item.enabled else "OFF"
            toggle_btn.color = GREEN if item.enabled else (180, 60, 60)
            if in_season:
                minus_btn.draw(surface)
                plus_btn.draw(surface)
            toggle_btn.draw(surface)

        # Dimmed overlay if not enabled
        if not item.enabled:
            overlay = pygame.Surface((CARD_W, CARD_H), pygame.SRCALPHA)
            overlay.fill((150, 150, 150, 80))
            surface.blit(overlay, (cx, cy))
