# constants.py - Colors, sizes, season definitions, customer type definitions

# Window
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
HUD_HEIGHT = 50

# Colors - Warm coffee shop theme
DARK_BROWN = (62, 39, 35)
MEDIUM_BROWN = (121, 85, 72)
LIGHT_BROWN = (161, 116, 100)
CREAM = (255, 248, 220)
WARM_ORANGE = (210, 105, 30)
WARM_YELLOW = (255, 220, 100)
COFFEE_BLACK = (30, 20, 15)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (80, 80, 80)
RED = (220, 60, 60)
GREEN = (60, 180, 60)
BLUE = (60, 120, 220)
LIGHT_BLUE = (100, 180, 255)

# HUD colors
HUD_BG = (45, 28, 20)
HUD_TEXT = (255, 240, 200)
HUD_ACCENT = (210, 150, 80)

# Tab/UI colors
TAB_ACTIVE = WARM_ORANGE
TAB_INACTIVE = MEDIUM_BROWN
TAB_TEXT = CREAM
PANEL_BG = (240, 230, 210)
PANEL_BORDER = MEDIUM_BROWN

# Season Colors
SEASON_COLORS = {
    "Spring": (144, 238, 144),   # Light green
    "Summer": (135, 206, 235),   # Sky blue
    "Fall":   (210, 105, 30),    # Warm orange
    "Winter": (176, 224, 230),   # Ice blue (powder blue)
}

SEASON_TEXT_COLORS = {
    "Spring": (34, 100, 34),
    "Summer": (0, 80, 140),
    "Fall":   (100, 40, 0),
    "Winter": (50, 80, 120),
}

SEASON_BG_COLORS = {
    "Spring": (220, 255, 220),
    "Summer": (200, 240, 255),
    "Fall":   (255, 220, 180),
    "Winter": (220, 235, 255),
}

# Season months
SEASON_MONTHS = {
    "Spring": [3, 4, 5],
    "Summer": [6, 7, 8],
    "Fall":   [9, 10, 11],
    "Winter": [12, 1, 2],
}

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

# Customer types
STUDENT = "Student"
BUSINESS = "Business"
TOURIST = "Tourist"
REGULAR = "Regular"

CUSTOMER_TYPES = [STUDENT, BUSINESS, TOURIST, REGULAR]

# Customer colors
CUSTOMER_COLORS = {
    STUDENT:  (70, 130, 220),   # Blue
    BUSINESS: (140, 140, 150),  # Gray
    TOURIST:  (240, 210, 50),   # Yellow
    REGULAR:  (70, 180, 70),    # Green
}

CUSTOMER_WEIGHTS = {
    # (price_weight, wait_weight, quality_weight)
    STUDENT:  (0.5, 0.2, 0.3),
    BUSINESS: (0.2, 0.5, 0.3),
    TOURIST:  (0.2, 0.2, 0.6),
    REGULAR:  (0.33, 0.33, 0.34),
}

# Expansion thresholds
EXPANSION_THRESHOLDS = {
    2: 5000.0,
    3: 15000.0,
}

SHOP_RENTS = {1: 200.0, 2: 400.0, 3: 800.0}
STAFF_COST_PER_BARISTA = 100.0
BARISTAS_PER_SHOP = 2

# Game time
GAME_HOURS_PER_REAL_SECOND = 1  # 1 real second = 1 in-game hour
SHOP_OPEN_HOUR = 8
SHOP_CLOSE_HOUR = 22  # 10pm
DAYS_PER_MONTH = 30

# Speed multipliers
SPEED_NORMAL = 1
SPEED_FAST = 2
SPEED_FASTER = 3

# Price constraints
PRICE_MIN = 0.50
PRICE_MAX = 15.00
PRICE_STEP = 0.25

# Customer movement speeds (pixels per second at 1x speed)
CUSTOMER_MOVE_SPEED = 80

# Shop floor layout (within the main content area below HUD)
SHOP_FLOOR_X = 0
SHOP_FLOOR_Y = HUD_HEIGHT
SHOP_FLOOR_W = SCREEN_WIDTH
SHOP_FLOOR_H = SCREEN_HEIGHT - HUD_HEIGHT - 50  # leave room for tab bar at bottom

# Tab bar
TAB_BAR_HEIGHT = 50
TAB_NAMES = ["Shop", "Menu", "Dashboard", "Expand"]

# Events
EVENT_TYPES = [
    "festival",
    "bad_weather",
    "health_inspection_pass",
    "health_inspection_fail",
    "competitor_opens",
    "influencer_visit",
]

EVENT_COLORS = {
    "festival": (255, 200, 50),
    "bad_weather": (120, 120, 180),
    "health_inspection_pass": (80, 200, 80),
    "health_inspection_fail": (220, 80, 80),
    "competitor_opens": (200, 100, 100),
    "influencer_visit": (200, 100, 220),
}

EVENT_NAMES = {
    "festival": "Festival Nearby!",
    "bad_weather": "Bad Weather",
    "health_inspection_pass": "Health Inspection: PASSED",
    "health_inspection_fail": "Health Inspection: FAILED",
    "competitor_opens": "Competitor Opens Nearby",
    "influencer_visit": "Influencer Visit!",
}

EVENT_DESCRIPTIONS = {
    "festival": "+50% customers today!",
    "bad_weather": "-30% customers today",
    "health_inspection_pass": "+0.5 star bonus today!",
    "health_inspection_fail": "-$200 fine!",
    "competitor_opens": "-20% foot traffic for a week",
    "influencer_visit": "+40% revenue (if 4+ stars)!",
}
