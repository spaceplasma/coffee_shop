# game.py - Main game state machine and coordinator

import pygame
import random
import json
import os

from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TAB_BAR_HEIGHT,
    DARK_BROWN, MEDIUM_BROWN, LIGHT_BROWN, CREAM, WARM_ORANGE,
    WARM_YELLOW, WHITE, BLACK, GRAY, GREEN, RED,
    CUSTOMER_TYPES, STUDENT, BUSINESS, TOURIST, REGULAR,
    SEASON_COLORS, SEASON_BG_COLORS, MONTH_NAMES,
    TAB_NAMES, SPEED_NORMAL, SPEED_FAST, SPEED_FASTER,
    SHOP_OPEN_HOUR, SHOP_CLOSE_HOUR, DAYS_PER_MONTH,
    EXPANSION_THRESHOLDS,
)
from src.items import get_all_items
from src.seasonal import get_season, get_available_items, get_season_multiplier, format_date
from src.customer import (Customer, calculate_stars,
                           STATE_ENTERING, STATE_QUEUING, STATE_ORDERING,
                           STATE_WAITING, STATE_SITTING, STATE_LEAVING, STATE_DONE)
from src.analytics import Analytics, DailyRecord
from src.events import EventSystem
from src.ui import draw_text, get_font, draw_stars
from src.views.shop_view import ShopView
from src.views.menu_view import MenuView
from src.views.dashboard_view import DashboardView
from src.views.expand_view import ExpandView

SAVE_PATH = os.path.join(os.path.dirname(__file__), '..', 'save.json')

# Economics (scaled for simulation speed)
RENT_PER_DAY = {1: 25.0, 2: 50.0, 3: 100.0}
STAFF_PER_DAY = {1: 15.0, 2: 30.0, 3: 60.0}

# How many game-hours pass per real second (at 1x speed)
HOURS_PER_SECOND = 0.4   # 1 real second = 0.4 game hours → 14-hr day ≈ 35 sec


class Notification:
    def __init__(self, text, color, duration=4.0):
        self.text = text
        self.color = color
        self.timer = duration


class Game:
    def __init__(self, screen):
        self.screen = screen

        # State
        self.cash = 200.0
        self.num_shops = 1

        # Calendar
        self.game_day = 1
        self.game_month = 1
        self.game_year = 1
        self.game_hour = float(SHOP_OPEN_HOUR)
        self.absolute_day = 1  # monotonically increasing day counter

        # Items
        self.all_items = get_all_items()
        self.available_items = []
        self._refresh_available()

        # Simulation
        self.customers = []
        self.spawn_timer = 0.0
        self.day_ended = False

        # Analytics & events
        self.analytics = Analytics()
        self.event_system = EventSystem()
        self.today_record = self._new_day_record()

        # UI state
        self.active_tab = "Shop"
        self.speed = SPEED_NORMAL
        self.paused = False
        self.notifications = []          # List[Notification]
        self.active_notification = None  # (text, color, timer) shown in shop banner
        self.day_summary = None          # shown briefly at day end
        self.day_summary_timer = 0.0

        # Views
        self.shop_view = ShopView(self)
        self.menu_view = MenuView(self)
        self.dashboard_view = DashboardView(self)
        self.expand_view = ExpandView(self)

        # Load save if present
        self._load()

    # ------------------------------------------------------------------ properties
    @property
    def current_season(self) -> str:
        return get_season(self.game_month)

    # ------------------------------------------------------------------ internals

    def _refresh_available(self):
        self.available_items = get_available_items(self.all_items, self.game_month)

    def _new_day_record(self) -> DailyRecord:
        season = get_season(self.game_month)
        fixed = RENT_PER_DAY[self.num_shops] + STAFF_PER_DAY[self.num_shops]
        rec = DailyRecord(
            day=self.game_day,
            month=self.game_month,
            year=self.game_year,
            season=season,
        )
        rec.fixed_cost = fixed
        return rec

    def _start_day(self):
        self.game_hour = float(SHOP_OPEN_HOUR)
        self.day_ended = False
        self.customers = []
        self.spawn_timer = 0.0
        self.shop_view.table_occupied = [None] * len(self.shop_view.table_occupied)
        self.shop_view.queue_slots = [None] * len(self.shop_view.queue_slots)

        # Fire events
        new_events = self.event_system.update_day(
            self.absolute_day,
            self.analytics.get_avg_stars(7)
        )
        for ev in new_events:
            self.add_notification(f"{ev.name}: {ev.description}", ev.color, 6.0)
            self.active_notification = (f"{ev.name} — {ev.description}",
                                        ev.color, 6.0)

        # Apply fine immediately
        fine = self.event_system.get_total_fine()
        if fine > 0:
            self.today_record.fine = fine
            self.cash -= fine

    def _end_day(self):
        """Close the day, save record, advance calendar."""
        if self.day_ended:
            return
        self.day_ended = True

        # Subtract fixed costs
        self.cash -= self.today_record.fixed_cost

        # Record
        self.analytics.add_record(self.today_record)
        self.day_summary = self.today_record
        self.day_summary_timer = 4.0

        # Check expansion
        cum = self.analytics.get_cumulative_profit()
        for shop_num, thresh in EXPANSION_THRESHOLDS.items():
            if self.num_shops < shop_num and cum >= thresh:
                pass  # expansion must be manually triggered in expand tab

        # Advance calendar
        self.game_day += 1
        self.absolute_day += 1
        if self.game_day > DAYS_PER_MONTH:
            self.game_day = 1
            self.game_month += 1
            if self.game_month > 12:
                self.game_month = 1
                self.game_year += 1
            self._refresh_available()
            old_season = get_season(self.game_month - 1 if self.game_month > 1 else 12)
            new_season = get_season(self.game_month)
            if old_season != new_season:
                self.add_notification(
                    f"🍂 Season changed to {new_season}! New menu items available!",
                    SEASON_COLORS.get(new_season, WARM_ORANGE), 6.0
                )

        self.today_record = self._new_day_record()
        self._start_day()
        self._save()

    # ------------------------------------------------------------------ spawning

    def _spawn_interval(self) -> float:
        """Real seconds between spawns at 1x speed."""
        h = self.game_hour
        if 8 <= h < 10:
            base = 1.5
        elif 10 <= h < 12:
            base = 3.0
        elif 12 <= h < 14:
            base = 2.2
        elif 14 <= h < 17:
            base = 4.0
        elif 17 <= h < 19:
            base = 1.8
        else:
            base = 5.0

        season_mult = get_season_multiplier(self.current_season)
        event_mult = self.event_system.get_total_customer_multiplier()
        # More shops → more customers
        shop_mult = 1.0 + (self.num_shops - 1) * 0.4
        base /= (season_mult * event_mult * shop_mult)
        return max(0.5, base)

    def _try_spawn(self):
        active = [c for c in self.customers if c.state != STATE_DONE]
        if len(active) >= 16:
            return

        enabled = [it for it in self.available_items if it.enabled]
        if not enabled:
            return

        # Spawn from left edge at random height in seating area
        sy = random.randint(200, SCREEN_HEIGHT - TAB_BAR_HEIGHT - 80)
        c = Customer(0, sy)
        self.customers.append(c)
        self.shop_view.assign_customer_target(c)

    # ------------------------------------------------------------------ state machine

    def _update_customer(self, customer, dt, effective_dt):
        customer.update(dt, self.speed)

        if customer.state == STATE_ENTERING:
            if customer.is_at_target(8):
                customer.state = STATE_QUEUING
                customer.state_timer = 0.0

        elif customer.state == STATE_QUEUING:
            if customer.state_timer >= customer.queue_time:
                customer.state = STATE_ORDERING
                customer.state_timer = 0.0
                enabled = [it for it in self.available_items if it.enabled]
                if enabled:
                    # Weight selection by customer type
                    weights = []
                    for it in enabled:
                        w = 1.0
                        if customer.customer_type == STUDENT and it.price < 3.5:
                            w = 2.0
                        elif customer.customer_type == TOURIST and it.quality >= 1.1:
                            w = 2.5
                        elif customer.customer_type == BUSINESS and it.category == "hot_drink":
                            w = 1.8
                        weights.append(w)
                    customer.ordered_item = random.choices(enabled, weights=weights, k=1)[0]
                    customer.order_price = customer.ordered_item.price
                # Move to counter
                customer.set_target(220 + random.randint(20, 100),
                                    HUD_HEIGHT + 50 + random.randint(0, 40))

        elif customer.state == STATE_ORDERING:
            if customer.state_timer >= customer.order_time:
                customer.state = STATE_WAITING
                customer.state_timer = 0.0
                if customer.ordered_item:
                    rev_mult = self.event_system.get_total_revenue_multiplier(
                        self.analytics.get_avg_stars()
                    )
                    sale_price = customer.ordered_item.price * rev_mult
                    self.today_record.revenue += sale_price
                    self.today_record.variable_cost += customer.ordered_item.base_cost
                    self.today_record.item_sales[customer.ordered_item.name] = (
                        self.today_record.item_sales.get(customer.ordered_item.name, 0) + 1
                    )
                    self.cash += sale_price

        elif customer.state == STATE_WAITING:
            if customer.state_timer >= 0.8:
                customer.state = STATE_SITTING
                customer.state_timer = 0.0
                self.shop_view.assign_table(customer)

        elif customer.state == STATE_SITTING:
            if customer.state_timer >= customer.sit_time:
                customer.state = STATE_LEAVING
                customer.state_timer = 0.0
                if customer.ordered_item:
                    stars = calculate_stars(
                        customer.ordered_item,
                        customer.order_price,
                        customer.wait_minutes,
                        customer.customer_type
                    )
                    bonus = self.event_system.get_total_star_bonus()
                    customer.stars = min(5.0, stars + bonus)
                    self.analytics.add_star_rating(customer.stars)

                    # Update today avg
                    today_stars = self.analytics.star_ratings[-30:]
                    if today_stars:
                        self.today_record.avg_stars = sum(today_stars) / len(today_stars)
                    self.today_record.customers_served += 1

                self.shop_view.free_table(customer)
                self.shop_view.remove_from_queue(customer)
                customer.set_target(SCREEN_WIDTH + 60, customer.y)

        elif customer.state == STATE_LEAVING:
            if customer.is_at_target(25):
                customer.state = STATE_DONE

    # ------------------------------------------------------------------ public API

    def add_notification(self, text: str, color: tuple, duration: float = 4.0):
        self.notifications.append(Notification(text, color, duration))
        self.active_notification = (text, color, duration)

    def update(self, dt: float):
        if self.paused:
            return

        effective_dt = dt * self.speed

        # Advance game clock
        self.game_hour += effective_dt * HOURS_PER_SECOND

        # End of day
        if self.game_hour >= SHOP_CLOSE_HOUR and not self.day_ended:
            self._end_day()
            return

        # Spawn customers during open hours
        if SHOP_OPEN_HOUR <= self.game_hour < SHOP_CLOSE_HOUR:
            self.spawn_timer -= dt * self.speed
            if self.spawn_timer <= 0:
                self._try_spawn()
                self.spawn_timer = self._spawn_interval()

        # Update customers
        for customer in self.customers:
            self._update_customer(customer, dt, effective_dt)
        self.customers = [c for c in self.customers if c.state != STATE_DONE]

        # Update notifications
        for n in self.notifications:
            n.timer -= dt
        self.notifications = [n for n in self.notifications if n.timer > 0]
        if self.active_notification:
            text, color, t = self.active_notification
            t -= dt
            self.active_notification = (text, color, t) if t > 0 else None

        # Day summary timer
        if self.day_summary_timer > 0:
            self.day_summary_timer -= dt
            if self.day_summary_timer <= 0:
                self.day_summary = None

        # Update active view
        if self.active_tab == "Shop":
            self.shop_view.update(dt)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.paused = not self.paused
            elif event.key == pygame.K_1:
                self.speed = SPEED_NORMAL
            elif event.key == pygame.K_2:
                self.speed = SPEED_FAST
            elif event.key == pygame.K_3:
                self.speed = SPEED_FASTER

        if event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_tab_click(event.pos)

        if self.active_tab == "Menu":
            self.menu_view.handle_event(event)
        elif self.active_tab == "Dashboard":
            self.dashboard_view.handle_event(event)
        elif self.active_tab == "Expand":
            self.expand_view.handle_event(event)

    def _handle_tab_click(self, pos):
        tab_y = SCREEN_HEIGHT - TAB_BAR_HEIGHT
        if pos[1] >= tab_y:
            tab_w = SCREEN_WIDTH // len(TAB_NAMES)
            idx = pos[0] // tab_w
            if 0 <= idx < len(TAB_NAMES):
                self.active_tab = TAB_NAMES[idx]

    # ------------------------------------------------------------------ draw

    def draw(self):
        if self.active_tab == "Shop":
            self.shop_view.draw(self.screen)
        elif self.active_tab == "Menu":
            self.menu_view.draw(self.screen)
        elif self.active_tab == "Dashboard":
            self.dashboard_view.draw(self.screen)
        elif self.active_tab == "Expand":
            self.expand_view.draw(self.screen)

        self._draw_hud()
        self._draw_tab_bar()
        self._draw_day_summary()

        if self.paused:
            self._draw_pause_overlay()

    def _draw_hud(self):
        s = self.screen
        # Background
        pygame.draw.rect(s, (45, 28, 20), (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(s, WARM_ORANGE, (0, HUD_HEIGHT - 2), (SCREEN_WIDTH, HUD_HEIGHT - 2), 2)

        # Date & season
        date_str = format_date(self.game_day, self.game_month, self.game_year)
        season = self.current_season
        season_color = SEASON_COLORS.get(season, WARM_ORANGE)

        draw_text(s, date_str, 12, 8, size=15, color=CREAM, bold=True)

        # Season badge
        badge_w = 90
        badge_rect = pygame.Rect(12, 28, badge_w, 18)
        pygame.draw.rect(s, season_color, badge_rect, border_radius=4)
        t_color = (40, 20, 0) if season in ("Summer", "Spring") else CREAM
        draw_text(s, season, badge_rect.centerx, badge_rect.y + 2,
                  size=12, color=t_color, bold=True, center=True)

        # Speed indicator
        speed_labels = {1: "1x", 2: "2x", 3: "3x"}
        draw_text(s, f"Speed: {speed_labels.get(self.speed, '?')}",
                  120, 30, size=11, color=CREAM)

        # Cash
        cash_color = GREEN if self.cash >= 0 else RED
        draw_text(s, f"Cash: ${self.cash:,.2f}", 340, 8, size=17,
                  color=cash_color, bold=True)

        # Today's profit/loss
        today_p = (self.today_record.revenue
                   - self.today_record.variable_cost
                   - self.today_record.fixed_cost
                   - self.today_record.fine)
        p_color = GREEN if today_p >= 0 else RED
        sign = "+" if today_p >= 0 else ""
        draw_text(s, f"Today: {sign}${today_p:,.2f}", 340, 30, size=12,
                  color=p_color)

        # Cumulative profit
        cum = self.analytics.get_cumulative_profit()
        cum_color = GREEN if cum >= 0 else RED
        draw_text(s, f"Total Profit: ${cum:,.2f}", 560, 8, size=14,
                  color=cum_color, bold=True)

        # Shops owned
        draw_text(s, f"Shops: {self.num_shops}", 560, 28, size=12, color=CREAM)

        # Star rating
        avg = self.analytics.get_avg_stars(7)
        draw_text(s, f"Avg Rating (7d):", 820, 8, size=12, color=CREAM)
        star_x = 820
        star_y = 26
        gold = (255, 215, 0)
        gray_c = (100, 100, 100)
        for i in range(5):
            c = gold if i < avg else gray_c
            pygame.draw.circle(s, c, (star_x + i * 20 + 8, star_y + 8), 8)

        draw_text(s, f"{avg:.1f}", star_x + 108, star_y, size=13,
                  color=WARM_YELLOW, bold=True)

        # Controls hint
        draw_text(s, "1/2/3: Speed  |  Space: Pause",
                  SCREEN_WIDTH - 240, 10, size=11, color=GRAY)

        # Customers today
        draw_text(s, f"Customers: {self.today_record.customers_served}",
                  SCREEN_WIDTH - 240, 30, size=11, color=CREAM)

    def _draw_tab_bar(self):
        s = self.screen
        tab_y = SCREEN_HEIGHT - TAB_BAR_HEIGHT
        tab_w = SCREEN_WIDTH // len(TAB_NAMES)

        pygame.draw.rect(s, (45, 28, 20), (0, tab_y, SCREEN_WIDTH, TAB_BAR_HEIGHT))
        pygame.draw.line(s, WARM_ORANGE, (0, tab_y), (SCREEN_WIDTH, tab_y), 2)

        for i, name in enumerate(TAB_NAMES):
            tx = i * tab_w
            active = self.active_tab == name
            bg = WARM_ORANGE if active else (70, 45, 30)
            pygame.draw.rect(s, bg, (tx, tab_y, tab_w, TAB_BAR_HEIGHT))
            if active:
                pygame.draw.rect(s, CREAM, (tx, tab_y, tab_w, 3))
            draw_text(s, name, tx + tab_w // 2, tab_y + 14,
                      size=15, color=CREAM if not active else DARK_BROWN,
                      bold=active, center=True)
            if i > 0:
                pygame.draw.line(s, MEDIUM_BROWN, (tx, tab_y + 5),
                                 (tx, tab_y + TAB_BAR_HEIGHT - 5), 1)

    def _draw_day_summary(self):
        if self.day_summary is None or self.day_summary_timer <= 0:
            return
        s = self.screen
        rec = self.day_summary
        alpha = min(255, int(self.day_summary_timer * 100))
        panel_w, panel_h = 340, 160
        px = (SCREEN_WIDTH - panel_w) // 2
        py = (SCREEN_HEIGHT - panel_h) // 2

        overlay = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        overlay.fill((45, 28, 20, min(230, alpha + 60)))
        s.blit(overlay, (px, py))
        pygame.draw.rect(s, WARM_ORANGE, (px, py, panel_w, panel_h), 3, border_radius=12)

        draw_text(s, "Day Complete!", px + panel_w // 2, py + 12,
                  size=18, color=CREAM, bold=True, center=True)
        draw_text(s, format_date(rec.day, rec.month, rec.year),
                  px + panel_w // 2, py + 36, size=13, color=WARM_YELLOW, center=True)

        p = rec.profit
        p_color = GREEN if p >= 0 else RED
        sign = "+" if p >= 0 else ""
        draw_text(s, f"Revenue:  ${rec.revenue:.2f}", px + 20, py + 62, size=13, color=CREAM)
        draw_text(s, f"Costs:    -${rec.total_cost:.2f}", px + 20, py + 80, size=13, color=CREAM)
        draw_text(s, f"Profit:   {sign}${p:.2f}", px + 20, py + 98,
                  size=15, color=p_color, bold=True)
        draw_text(s, f"Customers: {rec.customers_served}   Stars: {rec.avg_stars:.1f}★",
                  px + 20, py + 120, size=12, color=CREAM)
        draw_text(s, "Starting new day...", px + panel_w // 2, py + 140,
                  size=11, color=GRAY, center=True)

    def _draw_pause_overlay(self):
        s = self.screen
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        s.blit(overlay, (0, 0))
        draw_text(s, "PAUSED — Press SPACE to resume",
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 15,
                  size=28, color=CREAM, bold=True, center=True)

    # ------------------------------------------------------------------ save/load

    def _save(self):
        try:
            items_data = {
                item.name: {"price": item.price, "enabled": item.enabled}
                for item in self.all_items
            }
            data = {
                "cash": self.cash,
                "num_shops": self.num_shops,
                "game_day": self.game_day,
                "game_month": self.game_month,
                "game_year": self.game_year,
                "absolute_day": self.absolute_day,
                "analytics": self.analytics.to_dict(),
                "event_system": self.event_system.to_dict(),
                "items": items_data,
            }
            with open(SAVE_PATH, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _load(self):
        try:
            if not os.path.exists(SAVE_PATH):
                return
            with open(SAVE_PATH, 'r') as f:
                data = json.load(f)
            self.cash = data.get("cash", 200.0)
            self.num_shops = data.get("num_shops", 1)
            self.game_day = data.get("game_day", 1)
            self.game_month = data.get("game_month", 1)
            self.game_year = data.get("game_year", 1)
            self.absolute_day = data.get("absolute_day", 1)
            self.analytics = Analytics.from_dict(data.get("analytics", {}))
            self.event_system = EventSystem.from_dict(data.get("event_system", {}))
            # Restore item prices
            items_data = data.get("items", {})
            for item in self.all_items:
                if item.name in items_data:
                    item.price = items_data[item.name].get("price", item.price)
                    item.enabled = items_data[item.name].get("enabled", item.enabled)
            self._refresh_available()
            self.today_record = self._new_day_record()
        except Exception:
            pass
