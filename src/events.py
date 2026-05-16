# events.py - RandomEvent system

import random
from src.constants import (
    EVENT_TYPES, EVENT_NAMES, EVENT_DESCRIPTIONS, EVENT_COLORS
)


class GameEvent:
    """Represents a random game event."""

    def __init__(self, event_type: str, day: int, duration_days: int = 1):
        self.event_type = event_type
        self.name = EVENT_NAMES[event_type]
        self.description = EVENT_DESCRIPTIONS[event_type]
        self.color = EVENT_COLORS[event_type]
        self.start_day = day
        self.duration_days = duration_days
        self.active = True
        self.display_timer = 5.0  # seconds to show banner

    def is_expired(self, current_day: int) -> bool:
        return current_day >= self.start_day + self.duration_days

    def get_customer_multiplier(self) -> float:
        mults = {
            "festival": 1.5,
            "bad_weather": 0.7,
            "health_inspection_pass": 1.0,
            "health_inspection_fail": 1.0,
            "competitor_opens": 0.8,
            "influencer_visit": 1.0,
        }
        return mults.get(self.event_type, 1.0)

    def get_revenue_multiplier(self, avg_stars: float = 3.0) -> float:
        if self.event_type == "influencer_visit" and avg_stars >= 4.0:
            return 1.4
        return 1.0

    def get_star_bonus(self) -> float:
        if self.event_type == "health_inspection_pass":
            return 0.5
        return 0.0

    def get_fine(self) -> float:
        if self.event_type == "health_inspection_fail":
            return 200.0
        return 0.0


class EventSystem:
    """Manages random event firing."""

    # Probability per day of each event type firing
    BASE_EVENT_PROB = 0.15  # 15% chance of any event per day

    def __init__(self):
        self.active_events: list = []
        self.event_history: list = []
        self.days_since_last_event = 0
        # Track competitor effect separately (lasts 7 days)
        self.competitor_end_day = -1

    def update_day(self, game_day: int, avg_stars: float = 3.0) -> list:
        """Called at start of each day. Returns list of new events that fired."""
        # Expire old events
        self.active_events = [e for e in self.active_events if not e.is_expired(game_day)]

        new_events = []
        self.days_since_last_event += 1

        # Higher chance if it's been a while
        prob = self.BASE_EVENT_PROB
        if self.days_since_last_event >= 5:
            prob = 0.25
        if self.days_since_last_event >= 10:
            prob = 0.40

        if random.random() < prob:
            event_type = self._pick_event(avg_stars)
            duration = 1
            if event_type == "competitor_opens":
                duration = 7
                self.competitor_end_day = game_day + 7
            event = GameEvent(event_type, game_day, duration)
            self.active_events.append(event)
            self.event_history.append(event)
            new_events.append(event)
            self.days_since_last_event = 0

        return new_events

    def _pick_event(self, avg_stars: float) -> str:
        weights = {
            "festival": 15,
            "bad_weather": 15,
            "health_inspection_pass": 12,
            "health_inspection_fail": 8,
            "competitor_opens": 10,
            "influencer_visit": 10 if avg_stars >= 3.5 else 3,
        }
        types = list(weights.keys())
        wts = [weights[t] for t in types]
        return random.choices(types, weights=wts, k=1)[0]

    def get_total_customer_multiplier(self) -> float:
        mult = 1.0
        for event in self.active_events:
            mult *= event.get_customer_multiplier()
        return mult

    def get_total_revenue_multiplier(self, avg_stars: float = 3.0) -> float:
        mult = 1.0
        for event in self.active_events:
            mult *= event.get_revenue_multiplier(avg_stars)
        return mult

    def get_total_star_bonus(self) -> float:
        return sum(e.get_star_bonus() for e in self.active_events)

    def get_total_fine(self) -> float:
        return sum(e.get_fine() for e in self.active_events)

    def get_active_event_names(self) -> list:
        return [e.name for e in self.active_events]

    def to_dict(self) -> dict:
        return {
            "days_since_last_event": self.days_since_last_event,
            "competitor_end_day": self.competitor_end_day,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EventSystem":
        obj = cls()
        obj.days_since_last_event = data.get("days_since_last_event", 0)
        obj.competitor_end_day = data.get("competitor_end_day", -1)
        return obj
