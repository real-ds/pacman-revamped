# entities/ghost.py
import pygame
import math
import random
from config import *

class Ghost:
    def __init__(self, grid_x, grid_y, ghost_type, color):
        """
        Initialize a ghost.
        
        Args:
            grid_x: Starting X position (grid coordinates)
            grid_y: Starting Y position (grid coordinates)
            ghost_type: Type of ghost ('red', 'pink', 'blue', 'orange')
            color: Ghost color from COLORS dict
        """
        self.ghost_type = ghost_type
        self.color = color
        self.original_color = color
        
        # Position
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * CELL_SIZE + CELL_SIZE // 2
        self.y = grid_y * CELL_SIZE + CELL_SIZE // 2 + MAZE_OFFSET_Y
        
        # Movement - START WITH AN INITIAL DIRECTION
        self.direction = pygame.Vector2(1, 0)  # Start moving right
        self.next_direction = pygame.Vector2(1, 0)
        self.speed = GHOST_SPEED
        self.base_speed = GHOST_SPEED
        
        # Visual
        self.size = GHOST_SIZE
        self.eye_offset = 0  # For eye animation
        
        # AI State
        self.state = 'scatter'  # 'scatter', 'chase', 'frightened', 'eaten'
        self.state_timer = 0
        self.target_pos = (0, 0)  # Target position for pathfinding
        
        # Scatter corner (each ghost has a home corner)
        self.scatter_target = self.get_scatter_corner()
        
        # Power-ups (for Level 3+)
        self.has_powerup = False
        self.powerup_type = None  # 'speed', 'phase' (walk through walls)
        self.powerup_timer = 0
        
        # AI learning (for adaptive behavior)
        self.intelligence_level = 0  # Increases as player survives longer
        self.last_player_positions = []  # For pattern prediction
        
        # Movement smoothing
        self.target_grid_x = grid_x
        self.target_grid_y = grid_y
        
    def get_scatter_corner(self):
        """
        Get the scatter corner for this ghost type.
        
        Returns:
            tuple: (x, y) grid coordinates of scatter corner
        """
        corners = {
            'red': (23, 1),      # Top-right
            'pink': (1, 1),      # Top-left
            'blue': (23, 19),    # Bottom-right
            'orange': (1, 19),   # Bottom-left
        }
        return corners.get(self.ghost_type, (12, 10))
    
    def update(self, dt, player, maze, game_state):
        """
        Update ghost position and AI.
        
        Args:
            dt: Delta time in seconds
            player: Player object
            maze: Maze object
            game_state: Current game state dict
        """
        self.state_timer += dt
        
        # Update AI state based on game conditions
        self.update_state(player, game_state)
        
        # Update power-ups (for Level 3+)
        if self.has_powerup:
            self.update_powerup(dt)
        
        # Get AI decision for next move (every 0.5 seconds)
        if int(self.state_timer * 2) != int((self.state_timer - dt) * 2):
            self.ai_decision(player, maze)
        
        # Move ghost
        self.move(maze)
        
        # Update eye animation
        self.eye_offset = (self.eye_offset + dt * 5) % (math.pi * 2)
    
    def update_state(self, player, game_state):
        """
        Update ghost state based on game conditions.
        
        Args:
            player: Player object
            game_state: Dict with 'freeze_active', 'power_pellet_active', etc.
        """
        # Check if frozen by player power-up
        if game_state.get('freeze_active', False):
            self.state = 'frightened'
            self.speed = 0
            return
        
        # Check if player has power pellet
        if game_state.get('power_pellet_active', False):
            if self.state != 'eaten':
                self.state = 'frightened'
                self.speed = GHOST_SPEED * 0.5
                self.color = COLORS['ghost_scared']
        else:
            # Normal behavior - alternate between scatter and chase
            if self.state == 'frightened':
                self.state = 'scatter'
                self.color = self.original_color
                self.speed = self.base_speed
            
            # Switch between scatter and chase modes
            if self.state == 'scatter' and self.state_timer > GHOST_SCATTER_TIME / 1000:
                self.state = 'chase'
                self.state_timer = 0
            elif self.state == 'chase' and self.state_timer > GHOST_CHASE_TIME / 1000:
                self.state = 'scatter'
                self.state_timer = 0
    
    def update_powerup(self, dt):
        """Update ghost power-ups (for Level 3+)."""
        self.powerup_timer -= dt
        if self.powerup_timer <= 0:
            self.has_powerup = False
            if self.powerup_type == 'speed':
                self.speed = self.base_speed
            self.powerup_type = None
    
    def ai_decision(self, player, maze):
        """
        Make AI decision for next move (will be overridden by subclasses).
        
        Args:
            player: Player object
            maze: Maze object
        """
        # Base implementation - random movement
        # This will be overridden by specific ghost AI
        if self.state == 'scatter':
            self.target_pos = self.scatter_target
        elif self.state == 'chase':
            self.target_pos = (player.grid_x, player.grid_y)
        elif self.state == 'frightened':
            # Run away randomly
            self.target_pos = (random.randint(1, 23), random.randint(1, 19))
        
        # Simple pathfinding - move towards target
        self.next_direction = self.get_direction_to_target(maze)
    
    def get_direction_to_target(self, maze):
        """
        Calculate best direction to move towards target.
        
        Args:
            maze: Maze object for collision
            
        Returns:
            Vector2: Direction to move
        """
        if not self.target_pos:
            return pygame.Vector2(1, 0)  # Default right
        
        # Calculate distances for each possible direction
        possible_moves = [
            pygame.Vector2(0, -1),  # Up
            pygame.Vector2(0, 1),   # Down
            pygame.Vector2(-1, 0),  # Left
            pygame.Vector2(1, 0),   # Right
        ]
        
        best_direction = self.direction if self.direction.length() > 0 else pygame.Vector2(1, 0)
        best_distance = float('inf')
        
        for move in possible_moves:
            # Don't reverse direction (ghosts can't turn 180° instantly)
            if self.direction.length() > 0 and move == -self.direction:
                continue
            
            # Check if move is valid
            next_x = self.grid_x + int(move.x)
            next_y = self.grid_y + int(move.y)
            
            # Allow phasing through walls if ghost has phase powerup
            if self.has_powerup and self.powerup_type == 'phase':
                can_move = True
            else:
                can_move = maze.is_walkable(next_x, next_y)
            
            if can_move:
                # Calculate distance to target
                distance = math.sqrt(
                    (next_x - self.target_pos[0]) ** 2 + 
                    (next_y - self.target_pos[1]) ** 2
                )
                
                if distance < best_distance:
                    best_distance = distance
                    best_direction = move
        
        return best_direction
    
    def move(self, maze):
        """
        Move the ghost based on current direction.
        
        Args:
            maze: Maze object for collision
        """
        # Check if we're centered on a grid tile
        center_x = self.grid_x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.grid_y * CELL_SIZE + CELL_SIZE // 2 + MAZE_OFFSET_Y
        
        # Check if close to grid center
        tolerance = self.speed
        is_centered = (abs(self.x - center_x) < tolerance and 
                      abs(self.y - center_y) < tolerance)
        
        # Try to change direction when centered on a tile
        if is_centered and self.next_direction.length() > 0:
            test_x = self.grid_x + int(self.next_direction.x)
            test_y = self.grid_y + int(self.next_direction.y)
            
            # Check if can move in next direction
            can_move = maze.is_walkable(test_x, test_y) or (self.has_powerup and self.powerup_type == 'phase')
            
            if can_move:
                # Snap to grid center before changing direction
                self.x = center_x
                self.y = center_y
                self.direction = self.next_direction.copy()
        
        # Move in current direction
        if self.direction.length() > 0:
            new_x = self.x + self.direction.x * self.speed
            new_y = self.y + self.direction.y * self.speed
            
            # Check if we can move to new position
            if self.has_powerup and self.powerup_type == 'phase':
                # Can phase through walls
                self.x = new_x
                self.y = new_y
            elif maze.can_move_to(new_x, new_y, self.size):
                self.x = new_x
                self.y = new_y
            else:
                # Hit a wall, try to find new direction
                self.next_direction = self.get_direction_to_target(maze)
            
            # Update grid position
            self.grid_x = int(self.x / CELL_SIZE)
            self.grid_y = int((self.y - MAZE_OFFSET_Y) / CELL_SIZE)
        
        # Screen wrapping
        self.handle_screen_wrap()
    
    def handle_screen_wrap(self):
        """Handle tunnel wrapping at screen edges."""
        if self.x < -CELL_SIZE:
            self.x = SCREEN_WIDTH + CELL_SIZE
            self.grid_x = int(self.x / CELL_SIZE)
        elif self.x > SCREEN_WIDTH + CELL_SIZE:
            self.x = -CELL_SIZE
            self.grid_x = int(self.x / CELL_SIZE)
    
    def activate_powerup(self, powerup_type, duration=10.0):
        """
        Activate a ghost power-up (for Level 3+).
        
        Args:
            powerup_type: 'speed' or 'phase'
            duration: Duration in seconds
        """
        self.has_powerup = True
        self.powerup_type = powerup_type
        self.powerup_timer = duration
        
        if powerup_type == 'speed':
            self.speed = GHOST_SPEED * 1.5
    
    def level_up_intelligence(self):
        """Increase ghost intelligence (color change visual)."""
        self.intelligence_level += 1
        
        # Visual feedback - darken color
        if self.state != 'frightened':
            self.color = tuple(max(0, c - 20) for c in self.original_color)
    
    def enter_frightened_mode(self):
        """Enter frightened mode (when player eats power pellet)."""
        if self.state != 'eaten':
            self.state = 'frightened'
            self.speed = GHOST_SPEED * 0.5
            self.color = COLORS['ghost_scared']
            self.state_timer = 0
            # Reverse direction
            if self.direction.length() > 0:
                self.direction = -self.direction
    
    def enter_eaten_mode(self):
        """Ghost was eaten by player."""
        self.state = 'eaten'
        self.speed = GHOST_SPEED * 2  # Fast return to home
        self.target_pos = (12, 9)  # Return to ghost house
        # Make semi-transparent (just eyes)
        self.color = (100, 100, 100)
    
    def respawn(self):
        """Respawn ghost at home."""
        self.grid_x = 12
        self.grid_y = 9
        self.x = 12 * CELL_SIZE + CELL_SIZE // 2
        self.y = 9 * CELL_SIZE + CELL_SIZE // 2 + MAZE_OFFSET_Y
        self.state = 'scatter'
        self.color = self.original_color
        self.speed = self.base_speed
        self.direction = pygame.Vector2(1, 0)  # Reset to move right
        self.state_timer = 0
    
    def render(self, screen):
        """
        Render the ghost.
        
        Args:
            screen: Pygame surface
        """
        center = (int(self.x), int(self.y))
        
        # Draw ghost body
        self.draw_body(screen, center)
        
        # Draw eyes (unless eaten)
        if self.state != 'eaten':
            self.draw_eyes(screen, center)
        
        # Draw power-up indicator
        if self.has_powerup:
            self.draw_powerup_indicator(screen, center)
        
        # Draw intelligence level indicator
        if self.intelligence_level > 0:
            self.draw_intelligence_indicator(screen, center)
    
    def draw_body(self, screen, center):
        """Draw ghost body with classic shape."""
        # Main body (circle on top)
        body_rect = pygame.Rect(
            center[0] - self.size // 2,
            center[1] - self.size // 2,
            self.size,
            self.size
        )
        
        # Draw rounded top
        pygame.draw.circle(screen, self.color, center, self.size // 2)
        
        # Draw rectangular bottom
        bottom_rect = pygame.Rect(
            center[0] - self.size // 2,
            center[1],
            self.size,
            self.size // 2
        )
        pygame.draw.rect(screen, self.color, bottom_rect)
        
        # Draw wavy bottom edge (classic ghost skirt)
        wave_points = []
        num_waves = 4
        for i in range(num_waves + 1):
            x = center[0] - self.size // 2 + (self.size * i // num_waves)
            y = center[1] + self.size // 2
            if i % 2 == 0:
                y -= 4
            wave_points.append((x, y))
        
        # Fill in the waves
        for i in range(len(wave_points) - 1):
            pygame.draw.line(screen, self.color, wave_points[i], wave_points[i + 1], 5)
    
    def draw_eyes(self, screen, center):
        """Draw ghost eyes."""
        eye_y_offset = -5
        
        # Determine eye direction based on movement
        look_x = 0
        look_y = 0
        if self.direction.length() > 0:
            look_x = int(self.direction.x * 3)
            look_y = int(self.direction.y * 3)
        
        # Left eye
        left_eye_pos = (center[0] - 6, center[1] + eye_y_offset)
        pygame.draw.circle(screen, (255, 255, 255), left_eye_pos, 5)
        pygame.draw.circle(screen, (0, 0, 255), 
                         (left_eye_pos[0] + look_x, left_eye_pos[1] + look_y), 3)
        
        # Right eye
        right_eye_pos = (center[0] + 6, center[1] + eye_y_offset)
        pygame.draw.circle(screen, (255, 255, 255), right_eye_pos, 5)
        pygame.draw.circle(screen, (0, 0, 255), 
                         (right_eye_pos[0] + look_x, right_eye_pos[1] + look_y), 3)
    
    def draw_powerup_indicator(self, screen, center):
        """Draw indicator when ghost has power-up."""
        if self.powerup_type == 'speed':
            # Speed lines
            for i in range(3):
                start_x = center[0] - self.size // 2 - 10 - i * 5
                end_x = start_x - 8
                y = center[1] - 8 + i * 8
                pygame.draw.line(screen, (255, 255, 100), (start_x, y), (end_x, y), 2)
        elif self.powerup_type == 'phase':
            # Transparent outline
            pygame.draw.circle(screen, (150, 150, 255), center, self.size // 2 + 4, 2)
    
    def draw_intelligence_indicator(self, screen, center):
        """Draw stars to show intelligence level."""
        star_y = center[1] - self.size // 2 - 12
        for i in range(min(self.intelligence_level, 3)):
            star_x = center[0] - 8 + i * 8
            # Simple star representation
            pygame.draw.circle(screen, (255, 255, 100), (star_x, star_y), 3)
    
    def get_rect(self):
        """Get collision rectangle."""
        return pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )
    
    def collides_with(self, player):
        """
        Check collision with player.
        
        Args:
            player: Player object
            
        Returns:
            bool: True if colliding
        """
        return self.get_rect().colliderect(player.get_rect())