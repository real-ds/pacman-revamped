# config.py
import pygame

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 900
FPS = 60

# Grid settings (for maze)
CELL_SIZE = 32
MAZE_WIDTH = 25
MAZE_HEIGHT = 25

# Colors - Retro-Futuristic + Minimalist Modern
COLORS = {
    'bg': (10, 10, 25),              # Dark blue-black
    'wall': (45, 55, 100),            # Deep blue
    'wall_glow': (80, 120, 200),      # Bright blue glow
    'pellet': (255, 220, 100),        # Golden yellow
    'power_pellet': (255, 100, 255),  # Magenta
    'player': (255, 255, 50),         # Bright yellow
    'ui_text': (200, 220, 255),       # Light blue
    'combo': (100, 255, 150),         # Mint green
    
    # Ghost colors
    'ghost_red': (255, 50, 50),
    'ghost_pink': (255, 150, 200),
    'ghost_blue': (100, 200, 255),
    'ghost_orange': (255, 180, 100),
    'ghost_scared': (50, 100, 255),
    
    # Power-up colors
    'powerup_speed': (100, 255, 255),    # Cyan
    'powerup_shield': (150, 255, 150),   # Green
    'powerup_freeze': (200, 200, 255),   # Ice blue
}

# Player settings
PLAYER_SPEED = 4
PLAYER_BOOSTED_SPEED = 8
PLAYER_SIZE = 28

# Ghost settings
GHOST_SPEED = 3
GHOST_SIZE = 28
GHOST_SCATTER_TIME = 7000  # milliseconds
GHOST_CHASE_TIME = 20000

# Power-up durations (milliseconds)
POWERUP_DURATION = {
    'speed': 5000,
    'shield': 0,  # One-time use
    'freeze': 3000,
    'power_pellet': 8000
}

# Orange ghost split timing
ORANGE_SPLIT_INTERVAL = 15000  # 15 seconds

# AI settings
PATTERN_MEMORY_LENGTH = 5  # Pink ghost remembers last 5 moves
AI_UPDATE_INTERVAL = 500   # AI decision updates every 500ms

# Level objectives
LEVEL_KEYS_REQUIRED = 3  # For level 2

# Scoring
SCORE_PELLET = 10
SCORE_POWER_PELLET = 50
SCORE_GHOST = 200
SCORE_KEY = 100
SCORE_COMBO_MULTIPLIER = 1.5

# UI positions
UI_OFFSET_Y = 50
MAZE_OFFSET_X = 0
MAZE_OFFSET_Y = 100