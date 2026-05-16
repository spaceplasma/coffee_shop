# customer.py - Customer class, satisfaction calc, movement

import random
import math
from src.constants import (
    CUSTOMER_TYPES, CUSTOMER_WEIGHTS, CUSTOMER_COLORS,
    STUDENT, BUSINESS, TOURIST, REGULAR,
    CUSTOMER_MOVE_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT
)

FIRST_NAMES = [
    "Emma", "Liam", "Olivia", "Noah", "Ava", "Ethan", "Sophia", "Mason",
    "Isabella", "William", "Mia", "James", "Charlotte", "Oliver", "Amelia",
    "Benjamin", "Harper", "Elijah", "Evelyn", "Lucas", "Abigail", "Michael",
    "Emily", "Alexander", "Elizabeth", "Daniel", "Sofia", "Matthew", "Avery",
    "Aiden", "Ella", "Henry", "Madison", "Joseph", "Scarlett", "Samuel",
    "Victoria", "David", "Aria", "Carter", "Grace", "Owen", "Chloe", "Wyatt",
    "Camila", "John", "Penelope", "Jack", "Riley", "Luke",
]

# Customer states
STATE_ENTERING  = "entering"
STATE_QUEUING   = "queuing"
STATE_ORDERING  = "ordering"
STATE_WAITING   = "waiting"
STATE_SITTING   = "sitting"
STATE_LEAVING   = "leaving"
STATE_DONE      = "done"


def calculate_stars(item, price: float, wait_minutes: float, customer_type: str) -> float:
    """Calculate star rating for a customer's experience."""
    price_ratio = item.fair_price / max(price, 0.01)
    price_score = min(1.5, max(0.2, price_ratio))

    wait_score = max(0.2, 1.0 - wait_minutes / 8.0)
    quality_score = item.quality  # 0.7 to 1.3

    pw, ww, qw = CUSTOMER_WEIGHTS[customer_type]
    score = pw * price_score + ww * wait_score + qw * quality_score

    # Normalize to 1–5 scale (score range roughly 0.2 to 1.5)
    stars = score * 5.0 / 1.5
    # Round to nearest 0.5
    stars = round(stars * 2) / 2
    return max(1.0, min(5.0, stars))


class Customer:
    """Represents a customer in the coffee shop."""

    _id_counter = 0

    def __init__(self, x: float, y: float, customer_type: str = None):
        Customer._id_counter += 1
        self.id = Customer._id_counter

        self.customer_type = customer_type or random.choice(CUSTOMER_TYPES)
        self.name = random.choice(FIRST_NAMES)
        self.color = CUSTOMER_COLORS[self.customer_type]

        # Position
        self.x = float(x)
        self.y = float(y)
        self.target_x = float(x)
        self.target_y = float(y)

        # State machine
        self.state = STATE_ENTERING
        self.state_timer = 0.0  # seconds in current state

        # Order info
        self.ordered_item = None
        self.order_price = 0.0
        self.wait_minutes = 0.0  # in-game minutes waited

        # Timing (in real seconds at 1x speed)
        self.queue_time = random.uniform(2.0, 5.0)     # real seconds
        self.order_time = random.uniform(1.0, 3.0)     # real seconds
        self.sit_time = random.uniform(3.0, 10.0)      # real seconds

        # Rating
        self.stars = None

        # Visual
        self.radius = 14
        self.thought_bubble_timer = 0.0
        self.show_thought = False
        self.bounce_offset = 0.0
        self.bounce_phase = random.uniform(0, math.pi * 2)

        # Queue position (set by shop)
        self.queue_index = 0

        # Table position (set by shop)
        self.table_pos = None

    def set_target(self, tx: float, ty: float):
        self.target_x = tx
        self.target_y = ty

    def update(self, dt: float, speed_mult: float = 1.0):
        """Update customer position and state timer."""
        effective_dt = dt * speed_mult

        # Movement
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        move_dist = CUSTOMER_MOVE_SPEED * dt * speed_mult
        if dist > 2:
            ratio = min(1.0, move_dist / dist)
            self.x += dx * ratio
            self.y += dy * ratio

        # Bounce animation
        self.bounce_phase += dt * 3.0
        self.bounce_offset = math.sin(self.bounce_phase) * 2.0

        # State timer
        self.state_timer += effective_dt

        # Thought bubble
        if self.ordered_item and self.state in (STATE_WAITING, STATE_SITTING):
            self.show_thought = True
        else:
            self.show_thought = False

        # Wait time accumulates while in queue
        if self.state in (STATE_QUEUING, STATE_ORDERING, STATE_WAITING):
            # Convert real seconds to in-game minutes (1 real sec = 1 game hour = 60 game minutes)
            self.wait_minutes += effective_dt * 60.0 / 60.0  # effectively effective_dt game-minutes per second

    def is_at_target(self, threshold: float = 5.0) -> bool:
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        return math.sqrt(dx * dx + dy * dy) < threshold

    def draw(self, surface):
        import pygame
        cx = int(self.x)
        cy = int(self.y + self.bounce_offset)
        r = self.radius

        # Shadow
        shadow_surf = pygame.Surface((r * 2 + 4, r + 4), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 60), (2, r // 2, r * 2, r // 2 + 2))
        surface.blit(shadow_surf, (cx - r - 2, cy + r // 2 - 2))

        # Body circle
        pygame.draw.circle(surface, self.color, (cx, cy), r)
        pygame.draw.circle(surface, (0, 0, 0), (cx, cy), r, 2)

        # Face
        eye_y = cy - r // 4
        pygame.draw.circle(surface, (0, 0, 0), (cx - r // 3, eye_y), 2)
        pygame.draw.circle(surface, (0, 0, 0), (cx + r // 3, eye_y), 2)
        # Smile
        smile_rect = pygame.Rect(cx - r // 3, cy, r * 2 // 3, r // 3)
        pygame.draw.arc(surface, (0, 0, 0), smile_rect, math.pi, 2 * math.pi, 2)

        # Customer type initial
        try:
            font = pygame.font.SysFont("Arial", 9, bold=True)
            label = font.render(self.customer_type[0], True, (255, 255, 255))
            surface.blit(label, (cx - label.get_width() // 2, cy + r // 2))
        except Exception:
            pass

        # Thought bubble
        if self.show_thought and self.ordered_item:
            self._draw_thought_bubble(surface, cx, cy - r - 5)

    def _draw_thought_bubble(self, surface, cx: int, cy: int):
        import pygame
        try:
            font = pygame.font.SysFont("Arial", 10)
            text = self.ordered_item.name
            text_surf = font.render(text, True, (40, 20, 10))
            tw = text_surf.get_width() + 12
            th = text_surf.get_height() + 8

            # Bubble
            bx = cx - tw // 2
            by = cy - th - 4
            pygame.draw.rect(surface, (255, 255, 240), (bx, by, tw, th), border_radius=6)
            pygame.draw.rect(surface, MEDIUM_BROWN_COLOR, (bx, by, tw, th), 1, border_radius=6)
            surface.blit(text_surf, (bx + 6, by + 4))

            # Tail dots
            pygame.draw.circle(surface, (255, 255, 240), (cx, cy - 2), 3)
            pygame.draw.circle(surface, (255, 255, 240), (cx, cy + 4), 2)
        except Exception:
            pass

# Module-level color reference for thought bubble
MEDIUM_BROWN_COLOR = (121, 85, 72)
