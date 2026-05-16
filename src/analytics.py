# analytics.py - DailyRecord, history storage, chart data

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DailyRecord:
    day: int
    month: int
    year: int
    season: str
    revenue: float = 0.0
    variable_cost: float = 0.0
    fixed_cost: float = 0.0
    customers_served: int = 0
    avg_stars: float = 0.0
    star_bonus: float = 0.0
    fine: float = 0.0
    event_name: str = ""
    item_sales: Dict[str, int] = field(default_factory=dict)

    @property
    def profit(self) -> float:
        return self.revenue - self.variable_cost - self.fixed_cost - self.fine

    @property
    def total_cost(self) -> float:
        return self.variable_cost + self.fixed_cost + self.fine


class Analytics:
    """Stores and computes analytics from daily records."""

    def __init__(self):
        self.history: List[DailyRecord] = []
        self.star_ratings: List[float] = []  # all individual star ratings

    def add_record(self, record: DailyRecord):
        self.history.append(record)

    def add_star_rating(self, stars: float):
        self.star_ratings.append(stars)

    def get_last_n_days(self, n: int) -> List[DailyRecord]:
        return self.history[-n:] if len(self.history) >= n else self.history[:]

    def get_revenue_series(self, n: int = 30) -> List[float]:
        records = self.get_last_n_days(n)
        return [r.revenue for r in records]

    def get_profit_series(self, n: int = 30) -> List[float]:
        records = self.get_last_n_days(n)
        return [r.profit for r in records]

    def get_top_items(self, n: int = 5) -> List[tuple]:
        """Return top n items by total units sold as (name, count) tuples."""
        totals: Dict[str, int] = {}
        for record in self.history:
            for item_name, count in record.item_sales.items():
                totals[item_name] = totals.get(item_name, 0) + count
        sorted_items = sorted(totals.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:n]

    def get_best_day(self) -> Optional[DailyRecord]:
        if not self.history:
            return None
        return max(self.history, key=lambda r: r.profit)

    def get_worst_day(self) -> Optional[DailyRecord]:
        if not self.history:
            return None
        return min(self.history, key=lambda r: r.profit)

    def get_avg_stars(self, last_n: int = 7) -> float:
        records = self.get_last_n_days(last_n)
        stars = [r.avg_stars for r in records if r.avg_stars > 0]
        return sum(stars) / len(stars) if stars else 3.0

    def get_total_customers(self) -> int:
        return sum(r.customers_served for r in self.history)

    def get_cumulative_profit(self) -> float:
        return sum(r.profit for r in self.history)

    def get_seasonal_revenue(self) -> Dict[str, float]:
        """Sum revenue by season."""
        seasonal: Dict[str, float] = {}
        for record in self.history:
            seasonal[record.season] = seasonal.get(record.season, 0.0) + record.revenue
        return seasonal

    def get_stars_trend(self, n: int = 30) -> List[float]:
        records = self.get_last_n_days(n)
        return [r.avg_stars for r in records]

    def to_dict(self) -> dict:
        return {
            "history": [
                {
                    "day": r.day,
                    "month": r.month,
                    "year": r.year,
                    "season": r.season,
                    "revenue": r.revenue,
                    "variable_cost": r.variable_cost,
                    "fixed_cost": r.fixed_cost,
                    "customers_served": r.customers_served,
                    "avg_stars": r.avg_stars,
                    "star_bonus": r.star_bonus,
                    "fine": r.fine,
                    "event_name": r.event_name,
                    "item_sales": r.item_sales,
                }
                for r in self.history
            ],
            "star_ratings": self.star_ratings,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Analytics":
        obj = cls()
        for rd in data.get("history", []):
            obj.history.append(
                DailyRecord(
                    day=rd["day"],
                    month=rd["month"],
                    year=rd["year"],
                    season=rd["season"],
                    revenue=rd["revenue"],
                    variable_cost=rd["variable_cost"],
                    fixed_cost=rd["fixed_cost"],
                    customers_served=rd["customers_served"],
                    avg_stars=rd["avg_stars"],
                    star_bonus=rd.get("star_bonus", 0.0),
                    fine=rd.get("fine", 0.0),
                    event_name=rd.get("event_name", ""),
                    item_sales=rd.get("item_sales", {}),
                )
            )
        obj.star_ratings = data.get("star_ratings", [])
        return obj
