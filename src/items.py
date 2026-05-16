# items.py - MenuItem dataclass and all menu items defined

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MenuItem:
    name: str
    base_cost: float       # Variable cost per unit
    fair_price: float      # The "expected" price players should roughly match
    quality: float         # 0.7 to 1.3, affects quality score
    category: str          # "hot_drink", "cold_drink", "food"
    seasonal: Optional[str] = None  # "Spring", "Summer", "Fall", "Winter", or None
    description: str = ""
    # Player-settable price (initialized to fair_price)
    price: float = 0.0
    enabled: bool = True

    def __post_init__(self):
        if self.price == 0.0:
            self.price = self.fair_price

    def profit_margin(self) -> float:
        """Return profit margin as fraction (0-1)."""
        if self.price <= 0:
            return 0.0
        return (self.price - self.base_cost) / self.price

    def profit_per_unit(self) -> float:
        return self.price - self.base_cost


def get_all_items() -> list:
    """Return a fresh list of all MenuItem instances."""
    items = [
        # --- Year-round Hot Drinks ---
        MenuItem(
            name="Drip Coffee",
            base_cost=0.50,
            fair_price=2.50,
            quality=0.8,
            category="hot_drink",
            description="Classic brewed coffee",
        ),
        MenuItem(
            name="Espresso",
            base_cost=0.70,
            fair_price=3.00,
            quality=0.9,
            category="hot_drink",
            description="Rich single shot espresso",
        ),
        MenuItem(
            name="Latte",
            base_cost=1.00,
            fair_price=4.50,
            quality=1.0,
            category="hot_drink",
            description="Espresso with steamed milk",
        ),
        MenuItem(
            name="Cappuccino",
            base_cost=0.90,
            fair_price=4.25,
            quality=1.0,
            category="hot_drink",
            description="Espresso with frothy milk",
        ),
        MenuItem(
            name="Americano",
            base_cost=0.60,
            fair_price=3.25,
            quality=0.85,
            category="hot_drink",
            description="Espresso diluted with hot water",
        ),
        MenuItem(
            name="Mocha",
            base_cost=1.20,
            fair_price=5.00,
            quality=1.05,
            category="hot_drink",
            description="Espresso with chocolate and milk",
        ),
        MenuItem(
            name="Hot Chocolate",
            base_cost=0.80,
            fair_price=3.75,
            quality=0.9,
            category="hot_drink",
            description="Rich hot chocolate drink",
        ),
        # --- Year-round Food ---
        MenuItem(
            name="Croissant",
            base_cost=0.60,
            fair_price=3.00,
            quality=0.95,
            category="food",
            description="Buttery flaky pastry",
        ),
        MenuItem(
            name="Blueberry Muffin",
            base_cost=0.50,
            fair_price=2.75,
            quality=0.9,
            category="food",
            description="Fresh blueberry muffin",
        ),
        MenuItem(
            name="Chocolate Chip Cookie",
            base_cost=0.30,
            fair_price=2.00,
            quality=0.85,
            category="food",
            description="Classic chocolate chip cookie",
        ),
        # --- Spring Seasonal ---
        MenuItem(
            name="Cherry Blossom Latte",
            base_cost=1.30,
            fair_price=5.50,
            quality=1.15,
            category="hot_drink",
            seasonal="Spring",
            description="Floral cherry blossom latte",
        ),
        MenuItem(
            name="Lavender Honey Latte",
            base_cost=1.25,
            fair_price=5.25,
            quality=1.10,
            category="hot_drink",
            seasonal="Spring",
            description="Soothing lavender and honey latte",
        ),
        # --- Summer Seasonal ---
        MenuItem(
            name="Iced Coffee",
            base_cost=0.55,
            fair_price=3.00,
            quality=0.85,
            category="cold_drink",
            seasonal="Summer",
            description="Chilled brewed coffee over ice",
        ),
        MenuItem(
            name="Cold Brew",
            base_cost=0.90,
            fair_price=4.50,
            quality=1.05,
            category="cold_drink",
            seasonal="Summer",
            description="Smooth slow-steeped cold brew",
        ),
        MenuItem(
            name="Iced Latte",
            base_cost=1.05,
            fair_price=4.75,
            quality=1.0,
            category="cold_drink",
            seasonal="Summer",
            description="Espresso with cold milk over ice",
        ),
        MenuItem(
            name="Iced Mocha",
            base_cost=1.25,
            fair_price=5.25,
            quality=1.05,
            category="cold_drink",
            seasonal="Summer",
            description="Chocolate mocha over ice",
        ),
        MenuItem(
            name="Frappuccino",
            base_cost=1.40,
            fair_price=5.75,
            quality=1.1,
            category="cold_drink",
            seasonal="Summer",
            description="Blended iced coffee drink",
        ),
        # --- Fall Seasonal ---
        MenuItem(
            name="Pumpkin Spice Latte",
            base_cost=1.35,
            fair_price=5.75,
            quality=1.2,
            category="hot_drink",
            seasonal="Fall",
            description="The iconic fall pumpkin spice",
        ),
        MenuItem(
            name="Pumpkin Spice Coffee",
            base_cost=0.80,
            fair_price=4.00,
            quality=1.05,
            category="hot_drink",
            seasonal="Fall",
            description="Drip coffee with pumpkin spice",
        ),
        MenuItem(
            name="Caramel Apple Cider",
            base_cost=1.00,
            fair_price=4.50,
            quality=1.1,
            category="hot_drink",
            seasonal="Fall",
            description="Warm apple cider with caramel",
        ),
        # --- Winter Seasonal ---
        MenuItem(
            name="Peppermint Mocha",
            base_cost=1.30,
            fair_price=5.50,
            quality=1.15,
            category="hot_drink",
            seasonal="Winter",
            description="Mocha with cool peppermint",
        ),
        MenuItem(
            name="Peppermint Hot Chocolate",
            base_cost=1.00,
            fair_price=4.25,
            quality=1.1,
            category="hot_drink",
            seasonal="Winter",
            description="Hot chocolate with peppermint",
        ),
        MenuItem(
            name="Eggnog Latte",
            base_cost=1.20,
            fair_price=5.00,
            quality=1.15,
            category="hot_drink",
            seasonal="Winter",
            description="Festive eggnog espresso latte",
        ),
    ]
    return items
