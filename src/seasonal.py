# seasonal.py - Season logic, which items available by month

from src.constants import SEASON_MONTHS, MONTH_NAMES


def get_season(month: int) -> str:
    """Return the season name for a given month (1-12)."""
    for season, months in SEASON_MONTHS.items():
        if month in months:
            return season
    return "Winter"


def get_available_items(all_items: list, month: int) -> list:
    """Return items that are available in the given month.

    Year-round items (seasonal=None) are always available.
    Seasonal items are available only in their season.
    """
    current_season = get_season(month)
    available = []
    for item in all_items:
        if item.seasonal is None:
            available.append(item)
        elif item.seasonal == current_season:
            available.append(item)
    return available


def get_season_multiplier(season: str) -> float:
    """Return customer count multiplier for a season."""
    multipliers = {
        "Spring": 1.0,
        "Summer": 1.2,
        "Fall":   1.05,
        "Winter": 0.9,
    }
    return multipliers.get(season, 1.0)


def format_date(day: int, month: int, year: int) -> str:
    """Return a formatted date string."""
    month_name = MONTH_NAMES[month] if 1 <= month <= 12 else f"Month {month}"
    return f"{month_name} {day}, Year {year}"
