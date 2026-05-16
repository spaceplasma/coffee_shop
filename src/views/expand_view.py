# expand_view.py - Shop expansion UI

import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TAB_BAR_HEIGHT,
    DARK_BROWN, MEDIUM_BROWN, LIGHT_BROWN, CREAM, WARM_ORANGE,
    WHITE, BLACK, GRAY, GREEN, RED, LIGHT_GRAY,
    EXPANSION_THRESHOLDS,
)
from src.ui import Button, draw_text, get_font

CONTENT_TOP = HUD_HEIGHT
CONTENT_BOTTOM = SCREEN_HEIGHT - TAB_BAR_HEIGHT

SHOP_DEFS = {
    1: {
        "name": "Corner Kiosk",
        "description": "A cozy corner kiosk.\nPerfect for getting started.",
        "capacity": "20 customers/day",
        "rent": "$25/day",
        "staff": "$15/day",
        "color": (180, 130, 80),
    },
    2: {
        "name": "Neighbourhood Cafe",
        "description": "A proper cafe with\nseating for regulars.",
        "capacity": "50 customers/day",
        "rent": "$50/day",
        "staff": "$30/day",
        "color": (100, 160, 100),
        "unlock_profit": 300.0,
    },
    3: {
        "name": "Premium Roastery",
        "description": "An upscale roastery\nin a prime location.",
        "capacity": "100 customers/day",
        "rent": "$100/day",
        "staff": "$60/day",
        "color": (100, 120, 200),
        "unlock_profit": 1000.0,
    },
}


class ExpandView:
    def __init__(self, game):
        self.game = game
        self._buy_buttons = {}
        for shop_num, threshold in EXPANSION_THRESHOLDS.items():
            btn = Button(0, 0, 180, 44, f"Buy Shop #{shop_num}",
                         color=WARM_ORANGE, font_size=15)
            self._buy_buttons[shop_num] = btn

    def handle_event(self, event):
        for shop_num, btn in self._buy_buttons.items():
            if btn.handle_event(event):
                self._try_buy(shop_num)

    def _try_buy(self, shop_num: int):
        threshold = EXPANSION_THRESHOLDS.get(shop_num, float('inf'))
        cum_profit = self.game.analytics.get_cumulative_profit()
        if (self.game.num_shops < shop_num and cum_profit >= threshold):
            self.game.num_shops = shop_num
            self.game.add_notification(
                f"Congratulations! {SHOP_DEFS[shop_num]['name']} unlocked!",
                (80, 200, 80)
            )

    def draw(self, surface):
        surface.fill((228, 218, 198))

        # Header
        header_surf = pygame.Surface((SCREEN_WIDTH, 32), pygame.SRCALPHA)
        header_surf.fill((62, 39, 35, 220))
        surface.blit(header_surf, (0, CONTENT_TOP))
        draw_text(surface, "Shop Expansion", SCREEN_WIDTH // 2, CONTENT_TOP + 7,
                  size=15, color=CREAM, bold=True, center=True)

        cum_profit = self.game.analytics.get_cumulative_profit()

        card_w = 340
        card_h = 300
        total_w = len(SHOP_DEFS) * card_w + (len(SHOP_DEFS) - 1) * 20
        start_x = (SCREEN_WIDTH - total_w) // 2
        card_y = CONTENT_TOP + 60

        for i, (shop_num, info) in enumerate(SHOP_DEFS.items()):
            cx = start_x + i * (card_w + 20)
            self._draw_shop_card(surface, cx, card_y, card_w, card_h,
                                 shop_num, info, cum_profit)

        # Progress info
        next_threshold = None
        for shop_num in sorted(EXPANSION_THRESHOLDS.keys()):
            if self.game.num_shops < shop_num:
                next_threshold = (shop_num, EXPANSION_THRESHOLDS[shop_num])
                break

        info_y = card_y + card_h + 30
        if next_threshold:
            shop_num, thresh = next_threshold
            progress = min(1.0, cum_profit / thresh)
            draw_text(surface, f"Progress toward {SHOP_DEFS[shop_num]['name']}:",
                      SCREEN_WIDTH // 2, info_y, size=15, color=DARK_BROWN,
                      bold=True, center=True)

            bar_x = SCREEN_WIDTH // 4
            bar_w = SCREEN_WIDTH // 2
            bar_h = 22
            bar_y = info_y + 28
            pygame.draw.rect(surface, LIGHT_GRAY, (bar_x, bar_y, bar_w, bar_h),
                             border_radius=11)
            fill_w = int(bar_w * progress)
            if fill_w > 0:
                pygame.draw.rect(surface, WARM_ORANGE, (bar_x, bar_y, fill_w, bar_h),
                                 border_radius=11)
            pygame.draw.rect(surface, DARK_BROWN, (bar_x, bar_y, bar_w, bar_h), 2,
                             border_radius=11)

            draw_text(surface, f"${cum_profit:,.0f} / ${thresh:,.0f}",
                      SCREEN_WIDTH // 2, bar_y + 3, size=13, color=WHITE,
                      bold=True, center=True)
        else:
            draw_text(surface, "All shops unlocked! You're a coffee empire!",
                      SCREEN_WIDTH // 2, info_y, size=18, color=WARM_ORANGE,
                      bold=True, center=True)

    def _draw_shop_card(self, surface, cx, cy, w, h, shop_num, info, cum_profit):
        owned = self.game.num_shops >= shop_num
        unlockable = (not owned and self.game.num_shops == shop_num - 1
                      and cum_profit >= EXPANSION_THRESHOLDS.get(shop_num, float('inf')))
        locked = not owned and not unlockable

        bg = (245, 235, 215) if owned else (215, 205, 190) if unlockable else (195, 185, 175)
        border = info['color'] if owned else (WARM_ORANGE if unlockable else GRAY)

        pygame.draw.rect(surface, bg, (cx, cy, w, h), border_radius=12)
        pygame.draw.rect(surface, border, (cx, cy, w, h), 3 if owned else 2,
                         border_radius=12)

        # Shop illustration
        self._draw_shop_illustration(surface, cx + w // 2, cy + 70, shop_num,
                                     info['color'], owned)

        # Status badge
        if owned:
            badge_color = GREEN
            badge_text = "OWNED"
        elif unlockable:
            badge_color = WARM_ORANGE
            badge_text = "AVAILABLE!"
        else:
            badge_color = GRAY
            badge_text = "LOCKED"

        badge_rect = pygame.Rect(cx + w - 90, cy + 8, 82, 24)
        pygame.draw.rect(surface, badge_color, badge_rect, border_radius=5)
        draw_text(surface, badge_text, badge_rect.centerx, badge_rect.y + 4,
                  size=12, color=WHITE, bold=True, center=True)

        # Name
        draw_text(surface, f"Shop {shop_num}: {info['name']}",
                  cx + w // 2, cy + 8, size=14, color=DARK_BROWN,
                  bold=True, center=True)

        # Stats
        sy = cy + 140
        draw_text(surface, info['capacity'], cx + w // 2, sy, size=12,
                  color=MEDIUM_BROWN, center=True)
        draw_text(surface, f"Rent: {info['rent']}  Staff: {info['staff']}",
                  cx + w // 2, sy + 20, size=11, color=GRAY, center=True)

        # Description
        for j, line in enumerate(info['description'].split('\n')):
            draw_text(surface, line, cx + w // 2, sy + 44 + j * 16,
                      size=12, color=DARK_BROWN, center=True)

        # Unlock requirement
        if not owned:
            threshold = EXPANSION_THRESHOLDS.get(shop_num, 0)
            req_color = GREEN if cum_profit >= threshold else RED
            draw_text(surface, f"Requires ${threshold:,.0f} profit",
                      cx + w // 2, cy + h - 66, size=12,
                      color=req_color, bold=True, center=True)

        # Buy button
        if shop_num in self._buy_buttons and not owned:
            btn = self._buy_buttons[shop_num]
            btn.rect.topleft = (cx + (w - 180) // 2, cy + h - 52)
            btn.enabled = unlockable
            btn.draw(surface)

        # Lock overlay
        if locked:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((100, 100, 100, 60))
            surface.blit(overlay, (cx, cy))

    def _draw_shop_illustration(self, surface, cx, cy, shop_num, color, owned):
        # Simple building silhouette
        scale = 0.8 + shop_num * 0.15
        bw = int(60 * scale)
        bh = int(50 * scale)
        bx = cx - bw // 2
        by = cy - bh

        c = color if owned else tuple(max(0, v - 40) for v in color)
        # Building body
        pygame.draw.rect(surface, c, (bx, by, bw, bh), border_radius=4)
        pygame.draw.rect(surface, DARK_BROWN, (bx, by, bw, bh), 2, border_radius=4)

        # Roof
        roof_pts = [(bx - 8, by), (cx, by - 20 * scale), (bx + bw + 8, by)]
        pygame.draw.polygon(surface, tuple(min(255, v + 30) for v in c), roof_pts)
        pygame.draw.polygon(surface, DARK_BROWN, roof_pts, 2)

        # Door
        dw, dh = 14, 20
        pygame.draw.rect(surface, DARK_BROWN, (cx - dw // 2, by + bh - dh, dw, dh),
                         border_radius=3)

        # Windows
        for wx in [bx + 8, bx + bw - 20]:
            pygame.draw.rect(surface, (200, 230, 255) if owned else LIGHT_GRAY,
                             (wx, by + 10, 12, 12), border_radius=2)

        # Stars above owned shop
        if owned:
            for s in range(shop_num):
                sx = cx - (shop_num - 1) * 10 + s * 20
                pygame.draw.circle(surface, (255, 215, 0), (sx, by - 28), 6)
