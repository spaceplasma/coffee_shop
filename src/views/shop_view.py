# shop_view.py - Animated shop floor with customers

import pygame
import random
import math
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TAB_BAR_HEIGHT,
    DARK_BROWN, MEDIUM_BROWN, LIGHT_BROWN, CREAM, WARM_ORANGE,
    WARM_YELLOW, COFFEE_BLACK, WHITE, BLACK, GRAY, LIGHT_GRAY,
    SEASON_BG_COLORS, SEASON_COLORS,
)
from src.ui import draw_text, get_font

# Layout constants
QUEUE_X = 30
QUEUE_Y_START = HUD_HEIGHT + 80
QUEUE_SLOT_H = 55

COUNTER_X = 220
COUNTER_Y = HUD_HEIGHT + 10
COUNTER_W = SCREEN_WIDTH - COUNTER_X - 10
COUNTER_H = 100

SEATING_X = 230
SEATING_Y = HUD_HEIGHT + 130
SEATING_W = SCREEN_WIDTH - SEATING_X - 10
SEATING_H = SCREEN_HEIGHT - HUD_HEIGHT - TAB_BAR_HEIGHT - 130 - 10

# Table grid: 4 cols x 3 rows
TABLE_COLS = 4
TABLE_ROWS = 3
TABLE_RADIUS = 28
CHAIR_RADIUS = 10

CONTENT_BOTTOM = SCREEN_HEIGHT - TAB_BAR_HEIGHT


def _make_table_positions():
    positions = []
    for row in range(TABLE_ROWS):
        for col in range(TABLE_COLS):
            tx = SEATING_X + int((col + 0.5) * SEATING_W / TABLE_COLS)
            ty = SEATING_Y + int((row + 0.5) * SEATING_H / TABLE_ROWS)
            positions.append((tx, ty))
    return positions


TABLE_POSITIONS = _make_table_positions()
MAX_QUEUE = 8


class ShopView:
    def __init__(self, game):
        self.game = game
        # table_occupied[i] = customer or None
        self.table_occupied = [None] * len(TABLE_POSITIONS)
        self.queue_slots = [None] * MAX_QUEUE  # customers in queue
        self.barista_x = COUNTER_X + COUNTER_W // 2
        self.barista_y = COUNTER_Y + COUNTER_H // 2 - 10
        self.barista_bounce = 0.0
        self.coffee_particles = []  # [(x, y, vx, vy, life, color)]

    def update(self, dt):
        self.barista_bounce = math.sin(pygame.time.get_ticks() / 300) * 3

        # Update particles
        new_particles = []
        for p in self.coffee_particles:
            x, y, vx, vy, life, color = p
            x += vx * dt
            y += vy * dt
            vy += 30 * dt  # gravity
            life -= dt
            if life > 0:
                new_particles.append((x, y, vx, vy, life, color))
        self.coffee_particles = new_particles

    def assign_customer_target(self, customer):
        """Send entering customer to queue area."""
        idx = self._find_free_queue_slot()
        if idx >= 0:
            self.queue_slots[idx] = customer
            customer.queue_index = idx
            tx = QUEUE_X + 30
            ty = QUEUE_Y_START + idx * QUEUE_SLOT_H
            customer.set_target(tx, ty)
        else:
            # No queue space, send to counter directly
            customer.set_target(COUNTER_X + 30, COUNTER_Y + COUNTER_H // 2)

    def add_to_queue(self, customer):
        pass  # Already assigned in assign_customer_target

    def remove_from_queue(self, customer):
        for i, slot in enumerate(self.queue_slots):
            if slot is customer:
                self.queue_slots[i] = None

    def assign_table(self, customer):
        for i, occupied in enumerate(self.table_occupied):
            if occupied is None:
                self.table_occupied[i] = customer
                tx, ty = TABLE_POSITIONS[i]
                customer.set_target(tx, ty)
                customer.table_pos = TABLE_POSITIONS[i]
                # Emit coffee particles
                self._emit_coffee(COUNTER_X + 60, COUNTER_Y + COUNTER_H - 20)
                return
        # No table free, sit near counter
        customer.set_target(COUNTER_X + random.randint(20, 80),
                            COUNTER_Y + COUNTER_H + 20)

    def free_table(self, customer):
        for i, occupant in enumerate(self.table_occupied):
            if occupant is customer:
                self.table_occupied[i] = None
                return

    def _find_free_queue_slot(self):
        for i, slot in enumerate(self.queue_slots):
            if slot is None:
                return i
        return -1

    def _emit_coffee(self, x, y):
        for _ in range(8):
            vx = random.uniform(-40, 40)
            vy = random.uniform(-80, -20)
            self.coffee_particles.append((x, y, vx, vy, 0.8, WARM_ORANGE))

    def draw(self, surface):
        season = self.game.current_season
        bg = SEASON_BG_COLORS.get(season, (240, 230, 210))
        surface.fill(bg)

        self._draw_shop_floor(surface)
        self._draw_queue_area(surface)
        self._draw_counter(surface)
        self._draw_tables(surface)
        self._draw_barista(surface)

        # Draw customers
        for customer in self.game.customers:
            customer.draw(surface)

        # Draw particles
        for x, y, vx, vy, life, color in self.coffee_particles:
            alpha = int(255 * life)
            r = max(2, int(life * 5))
            pygame.draw.circle(surface, color, (int(x), int(y)), r)

        self._draw_event_banner(surface)
        self._draw_time_bar(surface)

    def _draw_shop_floor(self, surface):
        # Floor background
        floor_rect = pygame.Rect(0, HUD_HEIGHT, SCREEN_WIDTH,
                                 SCREEN_HEIGHT - HUD_HEIGHT - TAB_BAR_HEIGHT)
        pygame.draw.rect(surface, (230, 215, 190), floor_rect)

        # Floor tiles (subtle grid)
        tile_size = 60
        for gx in range(0, SCREEN_WIDTH, tile_size):
            for gy in range(HUD_HEIGHT, SCREEN_HEIGHT - TAB_BAR_HEIGHT, tile_size):
                pygame.draw.rect(surface, (220, 205, 180),
                                 (gx, gy, tile_size - 1, tile_size - 1), 1)

    def _draw_queue_area(self, surface):
        # Queue panel
        queue_rect = pygame.Rect(5, HUD_HEIGHT + 5, 195,
                                 SCREEN_HEIGHT - HUD_HEIGHT - TAB_BAR_HEIGHT - 10)
        pygame.draw.rect(surface, (210, 195, 170), queue_rect, border_radius=8)
        pygame.draw.rect(surface, MEDIUM_BROWN, queue_rect, 2, border_radius=8)

        draw_text(surface, "Queue", 102, HUD_HEIGHT + 12, size=13,
                  color=DARK_BROWN, bold=True, center=True)

        # Queue slots
        for i in range(MAX_QUEUE):
            sy = QUEUE_Y_START + i * QUEUE_SLOT_H
            slot_rect = pygame.Rect(15, sy - 20, 175, 42)
            occupied = self.queue_slots[i]
            slot_color = (200, 185, 160) if occupied else (215, 200, 178)
            pygame.draw.rect(surface, slot_color, slot_rect, border_radius=5)
            pygame.draw.rect(surface, LIGHT_BROWN, slot_rect, 1, border_radius=5)

            if not occupied:
                draw_text(surface, f"{i + 1}", 102, sy - 7, size=11,
                          color=LIGHT_BROWN, center=True)

    def _draw_counter(self, surface):
        # Counter backdrop
        backdrop = pygame.Rect(COUNTER_X - 5, COUNTER_Y, COUNTER_W + 10, COUNTER_H + 15)
        pygame.draw.rect(surface, DARK_BROWN, backdrop, border_radius=10)

        # Counter top
        counter_rect = pygame.Rect(COUNTER_X, COUNTER_Y, COUNTER_W, COUNTER_H)
        pygame.draw.rect(surface, MEDIUM_BROWN, counter_rect, border_radius=8)
        pygame.draw.rect(surface, DARK_BROWN, counter_rect, 3, border_radius=8)

        # Counter surface stripe
        stripe_rect = pygame.Rect(COUNTER_X + 5, COUNTER_Y + COUNTER_H - 25,
                                  COUNTER_W - 10, 20)
        pygame.draw.rect(surface, LIGHT_BROWN, stripe_rect, border_radius=4)

        # Espresso machine
        self._draw_espresso_machine(surface, COUNTER_X + 80, COUNTER_Y + 15)

        # Cash register
        self._draw_cash_register(surface, COUNTER_X + COUNTER_W - 90, COUNTER_Y + 20)

        draw_text(surface, "Counter", COUNTER_X + COUNTER_W // 2,
                  COUNTER_Y + COUNTER_H - 18, size=12, color=CREAM,
                  bold=True, center=True)

    def _draw_espresso_machine(self, surface, x, y):
        # Body
        pygame.draw.rect(surface, (60, 60, 70), (x, y, 70, 55), border_radius=6)
        pygame.draw.rect(surface, (80, 80, 90), (x, y, 70, 55), 2, border_radius=6)
        # Screen
        pygame.draw.rect(surface, (30, 180, 100), (x + 8, y + 8, 30, 20), border_radius=3)
        # Buttons
        for i in range(3):
            pygame.draw.circle(surface, (200, 50, 50), (x + 48, y + 12 + i * 12), 5)
        # Steam wand
        pygame.draw.line(surface, (150, 150, 160), (x + 65, y + 30), (x + 75, y + 50), 3)

    def _draw_cash_register(self, surface, x, y):
        pygame.draw.rect(surface, (50, 50, 60), (x, y, 55, 45), border_radius=5)
        pygame.draw.rect(surface, (80, 180, 80), (x + 5, y + 5, 35, 20), border_radius=3)
        pygame.draw.rect(surface, (40, 40, 50), (x, y + 35, 55, 10), border_radius=3)

    def _draw_tables(self, surface):
        for i, (tx, ty) in enumerate(TABLE_POSITIONS):
            occupied = self.table_occupied[i]

            # Table shadow
            pygame.draw.circle(surface, (180, 165, 140), (tx + 3, ty + 3), TABLE_RADIUS)

            # Table top
            table_color = (160, 120, 80) if occupied else (175, 135, 90)
            pygame.draw.circle(surface, table_color, (tx, ty), TABLE_RADIUS)
            pygame.draw.circle(surface, DARK_BROWN, (tx, ty), TABLE_RADIUS, 3)

            # Table leg
            pygame.draw.rect(surface, DARK_BROWN,
                             (tx - 4, ty + TABLE_RADIUS - 5, 8, 15))

            # Chairs around table (4 directions)
            for angle in [0, 90, 180, 270]:
                rad = math.radians(angle)
                cx_pos = tx + int(math.cos(rad) * (TABLE_RADIUS + CHAIR_RADIUS + 4))
                cy_pos = ty + int(math.sin(rad) * (TABLE_RADIUS + CHAIR_RADIUS + 4))
                chair_color = (140, 100, 65) if occupied else (155, 115, 75)
                pygame.draw.circle(surface, chair_color, (cx_pos, cy_pos), CHAIR_RADIUS)
                pygame.draw.circle(surface, DARK_BROWN, (cx_pos, cy_pos), CHAIR_RADIUS, 2)

            # Coffee cup on occupied table
            if occupied:
                pygame.draw.circle(surface, CREAM, (tx, ty - 5), 8)
                pygame.draw.circle(surface, DARK_BROWN, (tx, ty - 5), 8, 2)
                pygame.draw.circle(surface, COFFEE_BLACK, (tx, ty - 5), 5)

    def _draw_barista(self, surface):
        bx = self.barista_x
        by = int(self.barista_y + self.barista_bounce)

        # Barista body (behind counter)
        pygame.draw.circle(surface, (220, 180, 140), (bx, by), 18)
        pygame.draw.circle(surface, DARK_BROWN, (bx, by), 18, 2)

        # Apron
        apron_pts = [(bx - 12, by + 8), (bx + 12, by + 8),
                     (bx + 10, by + 28), (bx - 10, by + 28)]
        pygame.draw.polygon(surface, WARM_ORANGE, apron_pts)

        # Eyes
        pygame.draw.circle(surface, BLACK, (bx - 6, by - 3), 3)
        pygame.draw.circle(surface, BLACK, (bx + 6, by - 3), 3)

        # Smile
        smile_rect = pygame.Rect(bx - 7, by + 2, 14, 9)
        pygame.draw.arc(surface, BLACK, smile_rect, math.pi, 2 * math.pi, 2)

        # Chef hat
        pygame.draw.rect(surface, WHITE, (bx - 12, by - 28, 24, 12), border_radius=3)
        pygame.draw.rect(surface, WHITE, (bx - 8, by - 38, 16, 14), border_radius=8)
        pygame.draw.rect(surface, LIGHT_GRAY, (bx - 12, by - 28, 24, 3))

    def _draw_event_banner(self, surface):
        if not hasattr(self.game, 'active_notification'):
            return
        notif = self.game.active_notification
        if notif is None:
            return
        text, color, timer = notif
        if timer <= 0:
            return

        alpha = min(255, int(timer * 80))
        banner_h = 44
        banner_rect = pygame.Rect(200, HUD_HEIGHT + 10, SCREEN_WIDTH - 210, banner_h)
        banner_surf = pygame.Surface((banner_rect.width, banner_rect.height), pygame.SRCALPHA)
        r, g, b = color
        banner_surf.fill((r, g, b, min(220, alpha + 120)))
        surface.blit(banner_surf, banner_rect.topleft)
        pygame.draw.rect(surface, color, banner_rect, 2, border_radius=6)

        draw_text(surface, text, banner_rect.centerx, banner_rect.y + 12,
                  size=18, color=WHITE, bold=True, center=True)

    def _draw_time_bar(self, surface):
        hour = self.game.game_hour
        open_h = 8
        close_h = 22
        progress = max(0, min(1, (hour - open_h) / (close_h - open_h)))

        bar_y = SCREEN_HEIGHT - TAB_BAR_HEIGHT - 22
        bar_x = 230
        bar_w = SCREEN_WIDTH - 240
        bar_h = 14

        # Background
        pygame.draw.rect(surface, (180, 165, 140), (bar_x, bar_y, bar_w, bar_h),
                         border_radius=7)
        # Progress
        fill_w = int(bar_w * progress)
        if fill_w > 0:
            pygame.draw.rect(surface, WARM_ORANGE, (bar_x, bar_y, fill_w, bar_h),
                             border_radius=7)
        pygame.draw.rect(surface, DARK_BROWN, (bar_x, bar_y, bar_w, bar_h), 2,
                         border_radius=7)

        # Hour labels
        draw_text(surface, "8am", bar_x - 28, bar_y, size=10, color=DARK_BROWN)
        draw_text(surface, "10pm", bar_x + bar_w + 2, bar_y, size=10, color=DARK_BROWN)

        # Current hour marker
        if 8 <= hour <= 22:
            h_int = int(hour)
            ampm = "am" if h_int < 12 else "pm"
            display_h = h_int if h_int <= 12 else h_int - 12
            draw_text(surface, f"{display_h}{ampm}",
                      bar_x + fill_w, bar_y - 16, size=11, color=DARK_BROWN, bold=True)
