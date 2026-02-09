# Game Configuration
import pygame
import os

# Initialize pygame
pygame.init()

# Screen settings
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
TILE_SIZE = 64

# Colors
BACKGROUND = (40, 44, 52)
GRASS_GREEN = (76, 175, 80)
PATH_COLOR = (158, 158, 158)
WATER_BLUE = (33, 150, 243)
BUILDING_COLOR = (121, 85, 72)
TEXT_COLOR = (255, 255, 255)

# Chest settings
CHEST_SPAWN_RATE = 0.02  # Probability per tile
CHEST_RESPAWN_TIME = 30000  # 30 seconds in milliseconds

# Chest tiers with colors and money ranges
CHEST_TIERS = {
    "bronze": {"color": (205, 127, 50), "money_range": (10, 50), "weight": 30},
    "silver": {"color": (192, 192, 192), "money_range": (50, 150), "weight": 25},
    "gold": {"color": (255, 215, 0), "money_range": (150, 300), "weight": 20},
    "sapphire": {"color": (15, 82, 186), "money_range": (300, 500), "weight": 15},
    "diamond": {"color": (185, 242, 255), "money_range": (500, 800), "weight": 8},
    "ruby": {"color": (224, 17, 95), "money_range": (800, 1500), "weight": 2}
}

# Base weights for progressive chance system
CHEST_BASE_WEIGHTS = {
    "bronze": 30,
    "silver": 25,
    "gold": 20,
    "sapphire": 15,
    "diamond": 8,
    "ruby": 2
}

# Progressive chance system
CHEST_CHANCE_INCREASE_PER_MISS = 0.2  # Increase chance by 0.2% each miss
MAX_CHEST_CHANCE_INCREASE = 10.0  # Maximum 10% increase from base

# Player settings
PLAYER_SPEED = 5
PLAYER_SIZE = 48

# Game settings
INITIAL_MONEY = 100
MIN_BET = 10
# Add to config.py
CURSOR_COLOR = (255, 255, 255)
CURSOR_SIZE = 20