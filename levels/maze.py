# levels/maze.py
import pygame
import math
from config import *
from levels.level_data import LEVELS

class Maze:
    def __init__(self, level_number):
        """
        Initialize the maze for a specific level.
        
        Args:
            level_number: Level number (1-4)
        """
        self.level_number = level_number
        self.grid = [row[:] for row in LEVELS[level_number]]  # Deep copy
        self.width = len(self.grid[0])
        self.height = len(self.grid)
        
        # Collectibles tracking
        self.pellets_remaining = 0
        self.power_pellets_remaining = 0
        self.keys_collected = 0
        self.total_keys = 0
        
        # Count initial collectibles
        self.count_collectibles()
        
        # Visual effects
        self.wall_glow_offset = 0
        
    def count_collectibles(self):
        """Count pellets and keys in the maze."""
        self.pellets_remaining = 0
        self.power_pellets_remaining = 0
        self.total_keys = 0
        
        for row in self.grid:
            for cell in row:
                if cell == 2:
                    self.pellets_remaining += 1
                elif cell == 3:
                    self.power_pellets_remaining += 1
                elif cell == 4:
                    self.total_keys += 1
    
    def is_wall(self, grid_x, grid_y):
        """
        Check if a grid position contains a wall.
        
        Args:
            grid_x: X position in grid
            grid_y: Y position in grid
            
        Returns:
            bool: True if wall exists
        """
        if grid_x < 0 or grid_x >= self.width or grid_y < 0 or grid_y >= self.height:
            return True
        return self.grid[grid_y][grid_x] == 1
    
    def is_walkable(self, grid_x, grid_y):
        """
        Check if a grid position is walkable.
        
        Args:
            grid_x: X position in grid
            grid_y: Y position in grid
            
        Returns:
            bool: True if position is walkable
        """
        if grid_x < 0 or grid_x >= self.width or grid_y < 0 or grid_y >= self.height:
            return False
        return self.grid[grid_y][grid_x] != 1
    
    def get_cell(self, grid_x, grid_y):
        """
        Get the value of a cell in the maze.
        
        Args:
            grid_x: X position in grid
            grid_y: Y position in grid
            
        Returns:
            int: Cell value (0-5)
        """
        if grid_x < 0 or grid_x >= self.width or grid_y < 0 or grid_y >= self.height:
            return 1  # Treat out of bounds as wall
        return self.grid[grid_y][grid_x]
    
    def collect_item(self, grid_x, grid_y):
        """
        Collect an item at the given position.
        
        Args:
            grid_x: X position in grid
            grid_y: Y position in grid
            
        Returns:
            str: Type of item collected ('pellet', 'power_pellet', 'key', None)
        """
        if grid_x < 0 or grid_x >= self.width or grid_y < 0 or grid_y >= self.height:
            return None
        
        cell_value = self.grid[grid_y][grid_x]
        
        if cell_value == 2:  # Pellet
            self.grid[grid_y][grid_x] = 0
            self.pellets_remaining -= 1
            return 'pellet'
        elif cell_value == 3:  # Power pellet
            self.grid[grid_y][grid_x] = 0
            self.power_pellets_remaining -= 1
            return 'power_pellet'
        elif cell_value == 4:  # Key
            self.grid[grid_y][grid_x] = 0
            self.keys_collected += 1
            return 'key'
        
        return None
    
    def can_move_to(self, pixel_x, pixel_y, size):
        """
        Check if an entity can move to a pixel position.
        
        Args:
            pixel_x: X position in pixels
            pixel_y: Y position in pixels
            size: Size of the entity
            
        Returns:
            bool: True if movement is valid
        """
        # Check all corners of the entity
        half_size = size // 2
        corners = [
            (pixel_x - half_size, pixel_y - half_size),  # Top-left
            (pixel_x + half_size, pixel_y - half_size),  # Top-right
            (pixel_x - half_size, pixel_y + half_size),  # Bottom-left
            (pixel_x + half_size, pixel_y + half_size),  # Bottom-right
        ]
        
        for corner_x, corner_y in corners:
            grid_x = int(corner_x / CELL_SIZE)
            grid_y = int((corner_y - MAZE_OFFSET_Y) / CELL_SIZE)
            
            if self.is_wall(grid_x, grid_y):
                return False
        
        return True
    
    def update(self, dt):
        """
        Update maze animations.
        
        Args:
            dt: Delta time in seconds
        """
        # Animate wall glow
        self.wall_glow_offset += dt * 2
        if self.wall_glow_offset > math.pi * 2:
            self.wall_glow_offset = 0
    
    def render(self, screen):
        """
        Render the maze to the screen.
        
        Args:
            screen: Pygame surface
        """
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                pixel_x = x * CELL_SIZE
                pixel_y = y * CELL_SIZE + MAZE_OFFSET_Y
                
                if cell == 1:  # Wall
                    self.draw_wall(screen, pixel_x, pixel_y)
                elif cell == 2:  # Pellet
                    self.draw_pellet(screen, pixel_x, pixel_y)
                elif cell == 3:  # Power pellet
                    self.draw_power_pellet(screen, pixel_x, pixel_y)
                elif cell == 4:  # Key
                    self.draw_key(screen, pixel_x, pixel_y)
                elif cell == 5:  # Portal
                    self.draw_portal(screen, pixel_x, pixel_y)
    
    def draw_wall(self, screen, x, y):
        """Draw a wall tile with glow effect."""
        # Main wall
        wall_rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, COLORS['wall'], wall_rect)
        
        # Glow effect (pulsing)
        glow_intensity = (math.sin(self.wall_glow_offset) + 1) / 2
        glow_color = tuple(
            int(COLORS['wall'][i] + (COLORS['wall_glow'][i] - COLORS['wall'][i]) * glow_intensity * 0.3)
            for i in range(3)
        )
        
        # Draw border with glow
        pygame.draw.rect(screen, glow_color, wall_rect, 2)
    
    def draw_pellet(self, screen, x, y):
        """Draw a pellet."""
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        pygame.draw.circle(screen, COLORS['pellet'], center, 4)
    
    def draw_power_pellet(self, screen, x, y):
        """Draw a power pellet with pulsing animation."""
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        
        # Pulsing effect
        pulse = (math.sin(self.wall_glow_offset * 3) + 1) / 2
        radius = int(8 + pulse * 3)
        
        # Outer glow
        pygame.draw.circle(screen, COLORS['power_pellet'], center, radius + 2, 2)
        # Inner pellet
        pygame.draw.circle(screen, COLORS['power_pellet'], center, radius)
    
    def draw_key(self, screen, x, y):
        """Draw a key collectible."""
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        
        # Key head (circle)
        pygame.draw.circle(screen, COLORS['combo'], (center_x, center_y - 4), 6, 2)
        pygame.draw.circle(screen, COLORS['combo'], (center_x, center_y - 4), 3)
        
        # Key shaft
        pygame.draw.rect(screen, COLORS['combo'], 
                        (center_x - 2, center_y - 4, 4, 12))
        
        # Key teeth
        pygame.draw.rect(screen, COLORS['combo'], 
                        (center_x + 2, center_y + 4, 4, 2))
        pygame.draw.rect(screen, COLORS['combo'], 
                        (center_x + 2, center_y + 7, 4, 2))
    
    def draw_portal(self, screen, x, y):
        """Draw a portal point."""
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        
        # Animated portal effect
        for i in range(3):
            radius = 12 - i * 3
            alpha = 255 - i * 70
            color = COLORS['powerup_freeze']
            pygame.draw.circle(screen, color, center, radius, 2)