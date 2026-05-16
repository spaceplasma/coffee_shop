# dashboard_view.py - Analytics dashboard with charts

import pygame
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TAB_BAR_HEIGHT,
    DARK_BROWN, MEDIUM_BROWN, LIGHT_BROWN, CREAM, WARM_ORANGE,
    WHITE, BLACK, GRAY, GREEN, RED, SEASON_COLORS,
)
from src.ui import (Panel, draw_text, get_font, draw_line_chart,
                    draw_bar_chart, draw_stars)

CONTENT_TOP = HUD_HEIGHT
CONTENT_BOTTOM = SCREEN_HEIGHT - TAB_BAR_HEIGHT
CONTENT_H = CONTENT_BOTTOM - CONTENT_TOP


class DashboardView:
    def __init__(self, game):
        self.game = game

    def handle_event(self, event):
        pass

    def draw(self, surface):
        surface.fill((228, 218, 198))

        # Header
        header_surf = pygame.Surface((SCREEN_WIDTH, 32), pygame.SRCALPHA)
        header_surf.fill((62, 39, 35, 220))
        surface.blit(header_surf, (0, CONTENT_TOP))
        draw_text(surface, "Analytics Dashboard", SCREEN_WIDTH // 2,
                  CONTENT_TOP + 7, size=15, color=CREAM, bold=True, center=True)

        analytics = self.game.analytics

        # Layout: two columns
        left_x = 14
        right_x = SCREEN_WIDTH // 2 + 6
        col_w = SCREEN_WIDTH // 2 - 20
        y1 = CONTENT_TOP + 42

        # --- Revenue chart (left, top) ---
        rev_data = analytics.get_revenue_series(30)
        rev_rect = pygame.Rect(left_x, y1, col_w, 180)
        draw_line_chart(surface, rev_rect, rev_data,
                        color=WARM_ORANGE, label="Daily Revenue (last 30 days)")

        # --- Profit chart (right, top) ---
        profit_data = analytics.get_profit_series(30)
        all_vals = profit_data if profit_data else [0]
        min_p = min(0, min(all_vals))
        max_p = max(1, max(all_vals))
        prof_rect = pygame.Rect(right_x, y1, col_w, 180)
        draw_line_chart(surface, prof_rect, profit_data,
                        color=(70, 170, 70), label="Daily Profit (last 30 days)",
                        min_val=min_p, max_val=max_p)

        y2 = y1 + 190

        # --- Stars trend (left, middle) ---
        stars_data = analytics.get_stars_trend(30)
        stars_rect = pygame.Rect(left_x, y2, col_w, 160)
        draw_line_chart(surface, stars_rect, stars_data,
                        color=(255, 193, 7), label="Avg Stars Trend (last 30 days)",
                        min_val=0, max_val=5)

        # --- Top items bar chart (right, middle) ---
        top_items = analytics.get_top_items(6)
        bar_rect = pygame.Rect(right_x, y2, col_w, 160)
        if top_items:
            names = [name[:16] for name, _ in top_items]
            counts = [count for _, count in top_items]
            draw_bar_chart(surface, bar_rect, counts, names,
                           color=MEDIUM_BROWN)
            draw_text(surface, "Top Items by Units Sold",
                      right_x + col_w // 2, y2 + 2, size=11,
                      color=DARK_BROWN, bold=True, center=True)
        else:
            pygame.draw.rect(surface, (240, 230, 210), bar_rect, border_radius=6)
            pygame.draw.rect(surface, MEDIUM_BROWN, bar_rect, 2, border_radius=6)
            draw_text(surface, "No sales data yet", bar_rect.centerx,
                      bar_rect.centery - 8, size=14, color=GRAY, center=True)

        y3 = y2 + 170

        # --- Stats row ---
        self._draw_stats_row(surface, left_x, y3, SCREEN_WIDTH - 28,
                             CONTENT_BOTTOM - y3 - 8)

    def _draw_stats_row(self, surface, x, y, w, h):
        analytics = self.game.analytics
        panel_rect = pygame.Rect(x, y, w, max(h, 60))
        pygame.draw.rect(surface, (240, 230, 210), panel_rect, border_radius=8)
        pygame.draw.rect(surface, MEDIUM_BROWN, panel_rect, 2, border_radius=8)

        stats = [
            ("Total Customers", f"{analytics.get_total_customers():,}"),
            ("Total Profit", f"${analytics.get_cumulative_profit():,.2f}"),
            ("Days Recorded", f"{len(analytics.history)}"),
            ("Avg Stars (7d)", f"{analytics.get_avg_stars(7):.1f} ★"),
            ("Best Day", f"${analytics.get_best_day().profit:.2f}" if analytics.get_best_day() else "—"),
            ("Worst Day", f"${analytics.get_worst_day().profit:.2f}" if analytics.get_worst_day() else "—"),
        ]

        cell_w = w // len(stats)
        for i, (label, value) in enumerate(stats):
            cx = x + i * cell_w + cell_w // 2
            cy = y + h // 2 - 14
            draw_text(surface, label, cx, cy, size=11, color=GRAY, center=True)
            color = DARK_BROWN
            if label == "Best Day" and analytics.get_best_day():
                color = GREEN
            elif label == "Worst Day" and analytics.get_worst_day():
                if analytics.get_worst_day().profit < 0:
                    color = RED
            draw_text(surface, value, cx, cy + 16, size=15,
                      color=color, bold=True, center=True)

            # Divider
            if i < len(stats) - 1:
                pygame.draw.line(surface, LIGHT_BROWN,
                                 (x + (i + 1) * cell_w, y + 8),
                                 (x + (i + 1) * cell_w, y + h - 8), 1)

        # Seasonal revenue breakdown
        seasonal = analytics.get_seasonal_revenue()
        if seasonal:
            sy = y + h - 26 if h > 60 else y + h + 4
            draw_text(surface, "Revenue by Season:", x + 8, sy, size=11,
                      color=DARK_BROWN, bold=True)
            sx = x + 145
            for season, rev in sorted(seasonal.items()):
                color = SEASON_COLORS.get(season, GRAY)
                pygame.draw.circle(surface, color, (sx, sy + 7), 6)
                draw_text(surface, f"{season}: ${rev:,.0f}", sx + 9, sy, size=11,
                          color=DARK_BROWN)
                sx += 165
