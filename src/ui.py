# ui.py - Reusable UI components

import pygame
from src.constants import (
    DARK_BROWN, MEDIUM_BROWN, CREAM, WARM_ORANGE, WHITE, BLACK,
    LIGHT_GRAY, GRAY, DARK_GRAY, GREEN, RED
)


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.SysFont("Arial", size, bold=bold)


class Button:
    def __init__(self, x, y, w, h, text, color=None, text_color=None,
                 font_size=16, border_radius=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color or WARM_ORANGE
        self.text_color = text_color or WHITE
        self.font_size = font_size
        self.border_radius = border_radius
        self.hovered = False
        self.enabled = True

    def handle_event(self, event) -> bool:
        """Return True if clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.enabled and self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface):
        color = self.color
        if not self.enabled:
            color = GRAY
        elif self.hovered:
            # Lighten on hover
            color = tuple(min(255, c + 30) for c in color)

        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, DARK_BROWN, self.rect, 2, border_radius=self.border_radius)

        font = get_font(self.font_size, bold=True)
        text_surf = font.render(self.text, True, self.text_color if self.enabled else (180, 180, 180))
        tx = self.rect.centerx - text_surf.get_width() // 2
        ty = self.rect.centery - text_surf.get_height() // 2
        surface.blit(text_surf, (tx, ty))


class Panel:
    def __init__(self, x, y, w, h, bg_color=None, border_color=None, border_radius=10):
        self.rect = pygame.Rect(x, y, w, h)
        self.bg_color = bg_color or (240, 230, 210)
        self.border_color = border_color or MEDIUM_BROWN
        self.border_radius = border_radius

    def draw(self, surface):
        pygame.draw.rect(surface, self.bg_color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(surface, self.border_color, self.rect, 2, border_radius=self.border_radius)


def draw_text(surface, text, x, y, size=16, color=BLACK, bold=False, center=False):
    font = get_font(size, bold=bold)
    surf = font.render(str(text), True, color)
    if center:
        x -= surf.get_width() // 2
    surface.blit(surf, (x, y))
    return surf.get_width(), surf.get_height()


def draw_stars(surface, stars: float, x: int, y: int, size: int = 16):
    """Draw star rating at position."""
    gold = (255, 193, 7)
    gray = (200, 200, 200)
    for i in range(5):
        color = gold if i < stars else gray
        cx = x + i * (size + 2) + size // 2
        cy = y + size // 2
        # Simple star: filled circle for now
        pygame.draw.circle(surface, color, (cx, cy), size // 2)
        pygame.draw.circle(surface, (180, 140, 0) if color == gold else (160, 160, 160),
                           (cx, cy), size // 2, 1)
    return 5 * (size + 2)


def draw_line_chart(surface, rect: pygame.Rect, data: list, color=(210, 105, 30),
                    bg_color=(240, 230, 210), label="", min_val=None, max_val=None):
    """Draw a simple line chart."""
    pygame.draw.rect(surface, bg_color, rect, border_radius=6)
    pygame.draw.rect(surface, MEDIUM_BROWN, rect, 2, border_radius=6)

    if len(data) < 2:
        draw_text(surface, "Not enough data yet", rect.centerx, rect.centery - 8,
                  size=14, color=GRAY, center=True)
        return

    pad = 30
    chart_x = rect.x + pad
    chart_y = rect.y + 10
    chart_w = rect.width - pad * 2
    chart_h = rect.height - 30

    lo = min_val if min_val is not None else min(data)
    hi = max_val if max_val is not None else max(data)
    if hi == lo:
        hi = lo + 1

    # Grid lines
    for i in range(4):
        gy = chart_y + chart_h - int(chart_h * i / 3)
        pygame.draw.line(surface, LIGHT_GRAY,
                         (chart_x, gy), (chart_x + chart_w, gy), 1)
        val = lo + (hi - lo) * i / 3
        draw_text(surface, f"${val:.0f}", chart_x - pad + 2, gy - 7, size=10, color=GRAY)

    # Data line
    points = []
    for i, val in enumerate(data):
        px = chart_x + int(i / (len(data) - 1) * chart_w)
        py = chart_y + chart_h - int((val - lo) / (hi - lo) * chart_h)
        points.append((px, py))

    if len(points) >= 2:
        pygame.draw.lines(surface, color, False, points, 2)
    for px, py in points:
        pygame.draw.circle(surface, color, (px, py), 3)

    if label:
        draw_text(surface, label, rect.centerx, rect.y + rect.height - 18,
                  size=11, color=DARK_BROWN, center=True)


def draw_bar_chart(surface, rect: pygame.Rect, data: list, labels: list,
                   color=(121, 85, 72), bg_color=(240, 230, 210)):
    """Draw a horizontal bar chart."""
    pygame.draw.rect(surface, bg_color, rect, border_radius=6)
    pygame.draw.rect(surface, MEDIUM_BROWN, rect, 2, border_radius=6)

    if not data:
        draw_text(surface, "No sales data yet", rect.centerx, rect.centery - 8,
                  size=14, color=GRAY, center=True)
        return

    pad_left = 130
    pad_right = 20
    pad_top = 10
    bar_area_w = rect.width - pad_left - pad_right
    n = len(data)
    bar_h = min(28, (rect.height - pad_top * 2) // max(n, 1) - 6)
    spacing = (rect.height - pad_top * 2) // max(n, 1)

    max_val = max(data) if data else 1

    for i, (val, label) in enumerate(zip(data, labels)):
        by = rect.y + pad_top + i * spacing + (spacing - bar_h) // 2
        bx = rect.x + pad_left

        # Label
        draw_text(surface, label[:18], rect.x + 4, by + bar_h // 2 - 7,
                  size=11, color=DARK_BROWN)

        # Bar
        bar_w = int(val / max_val * bar_area_w) if max_val > 0 else 0
        if bar_w > 0:
            pygame.draw.rect(surface, color, (bx, by, bar_w, bar_h), border_radius=4)
        pygame.draw.rect(surface, DARK_BROWN, (bx, by, bar_area_w, bar_h), 1, border_radius=4)

        # Value
        draw_text(surface, str(val), bx + bar_w + 4, by + bar_h // 2 - 7,
                  size=11, color=DARK_BROWN)
