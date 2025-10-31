# entities/player.py
import pygame
import math
from config import *

class Player:
    def __init__(self, x, y):
        """
        Initialize PacMan player.
        
        Args:
            x: Starting X position (grid coordinates)
            y: Starting Y position (grid coordinates)
        """
        self.grid_x = x
        self.grid_y = y
        
        # Pixel positions (for smooth movement)
        self.x = x * CELL_SIZE + CELL_SIZE // 2
        self.y = y * CELL_SIZE + CELL_SIZE // 2
        
        # Movement
        self.direction = pygame.Vector2(0, 0)
        self.next_direction = pygame.Vector2(0, 0)
        self.speed = PLAYER_SPEED
        self.base_speed = PLAYER_SPEED
        
        # Visual properties
        self.size = PLAYER_SIZE
        self.color = COLORS['player']
        self.mouth_angle = 0  # For chomping animation
        self.mouth_opening = True
        self.rotation = 0  # Face direction
        
        # Power-ups
        self.active_powerups = {}
        self.has_shield = False
        
        # Animation
        self.chomp_speed = 0.2
        self.trail_particles = []
        
    def handle_input(self):
        """Handle keyboard input for movement."""
        keys = pygame.key.get_pressed()
        
        # Store next direction (for smooth corner turning)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.next_direction = pygame.Vector2(0, -1)
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.next_direction = pygame.Vector2(0, 1)
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.next_direction = pygame.Vector2(-1, 0)
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.next_direction = pygame.Vector2(1, 0)
    
    def update(self, dt, maze=None):
        """
        Update player position and state.
        
        Args:
            dt: Delta time in seconds
            maze: Maze object for collision detection
            
        Returns:
            list: Items collected this frame
        """
        self.handle_input()
        
        # Try to change direction if requested
        if self.next_direction.length() > 0:
            if self.can_turn(maze):
                self.direction = self.next_direction.copy()
                self.update_rotation()
                
        # Calculate new position
        new_x = self.x + self.direction.x * self.speed
        new_y = self.y + self.direction.y * self.speed
        
        # Check collision with walls
        if maze and maze.can_move_to(new_x, new_y, self.size):
            self.x = new_x
            self.y = new_y
        elif not maze:  # No maze, allow free movement
            self.x = new_x
            self.y = new_y
            
        # Update grid position
        self.grid_x = int(self.x / CELL_SIZE)
        self.grid_y = int((self.y - MAZE_OFFSET_Y) / CELL_SIZE)
        
        # Collect items - RETURN the collected items
        collected_items = []
        if maze:
            item = maze.collect_item(self.grid_x, self.grid_y)
            if item:
                collected_items.append(item)
                self.on_item_collected(item)
                
        # Update chomping animation
        self.update_chomp_animation(dt)
        
        # Update power-ups
        self.update_powerups(dt)
        
        # Screen wrapping (classic PacMan tunnels)
        self.handle_screen_wrap()
        
        return collected_items  # Return what was collected
    
    def can_turn(self, maze):
        """
        Check if player can turn in the next_direction.
        
        Args:
            maze: Maze object for collision
        
        Returns:
            bool: True if turn is valid
        """
        if not maze:
            return True
        
        # Check if turning would lead to a wall
        test_x = self.x + self.next_direction.x * self.speed
        test_y = self.y + self.next_direction.y * self.speed
        
        return maze.can_move_to(test_x, test_y, self.size)
    
    def on_item_collected(self, item_type):
        """
        Handle item collection (visual/audio feedback).
        
        Args:
            item_type: Type of item collected
        """
        if item_type == 'pellet':
            # Visual feedback (we can add particle effect later)
            pass
        elif item_type == 'power_pellet':
            self.activate_powerup('power_pellet')
            print("Power Pellet! Ghosts are scared!")
        elif item_type == 'key':
            print("Key collected!")
    
    def update_rotation(self):
        """Update facing direction based on movement."""
        if self.direction.x > 0:  # Right
            self.rotation = 0
        elif self.direction.x < 0:  # Left
            self.rotation = 180
        elif self.direction.y > 0:  # Down
            self.rotation = 90
        elif self.direction.y < 0:  # Up
            self.rotation = 270
    
    def update_chomp_animation(self, dt):
        """Animate the chomping mouth."""
        if self.direction.length() > 0:  # Only chomp when moving
            if self.mouth_opening:
                self.mouth_angle += self.chomp_speed
                if self.mouth_angle >= 45:
                    self.mouth_opening = False
            else:
                self.mouth_angle -= self.chomp_speed
                if self.mouth_angle <= 0:
                    self.mouth_opening = True
        else:
            # Close mouth when not moving
            self.mouth_angle = max(0, self.mouth_angle - self.chomp_speed)
    
    def update_powerups(self, dt):
        """Update active power-up timers."""
        expired = []
        for powerup_type, time_left in self.active_powerups.items():
            time_left -= dt * 1000  # Convert to milliseconds
            if time_left <= 0:
                expired.append(powerup_type)
                self.deactivate_powerup(powerup_type)
            else:
                self.active_powerups[powerup_type] = time_left
        
        # Remove expired power-ups
        for powerup_type in expired:
            del self.active_powerups[powerup_type]
    
    def activate_powerup(self, powerup_type):
        """
        Activate a power-up.
        
        Args:
            powerup_type: 'speed', 'shield', 'freeze', or 'power_pellet'
        """
        if powerup_type == 'speed':
            self.speed = PLAYER_BOOSTED_SPEED
            self.active_powerups['speed'] = POWERUP_DURATION['speed']
        elif powerup_type == 'shield':
            self.has_shield = True
        elif powerup_type == 'freeze':
            self.active_powerups['freeze'] = POWERUP_DURATION['freeze']
        elif powerup_type == 'power_pellet':
            self.active_powerups['power_pellet'] = POWERUP_DURATION['power_pellet']
    
    def deactivate_powerup(self, powerup_type):
        """Deactivate a power-up when it expires."""
        if powerup_type == 'speed':
            self.speed = self.base_speed
    
    def handle_screen_wrap(self):
        """Handle tunnel wrapping at screen edges."""
        # Left/Right wrap
        if self.x < -CELL_SIZE:
            self.x = SCREEN_WIDTH + CELL_SIZE
        elif self.x > SCREEN_WIDTH + CELL_SIZE:
            self.x = -CELL_SIZE
        
        # Top/Bottom wrap (if needed)
        if self.y < MAZE_OFFSET_Y - CELL_SIZE:
            self.y = SCREEN_HEIGHT + CELL_SIZE
        elif self.y > SCREEN_HEIGHT + CELL_SIZE:
            self.y = MAZE_OFFSET_Y - CELL_SIZE
    
    def render(self, screen):
        """
        Render PacMan with smooth animations.
        
        Args:
            screen: Pygame surface to draw on
        """
        # Draw shield effect if active
        if self.has_shield:
            self.draw_shield(screen)
        
        # Draw speed trail if active
        if 'speed' in self.active_powerups:
            self.draw_speed_trail(screen)
        
        # Draw PacMan body
        self.draw_pacman(screen)
    
    def draw_pacman(self, screen):
        """Draw PacMan with chomping animation."""
        center = (int(self.x), int(self.y))
        
        # Calculate mouth angles based on rotation
        start_angle = math.radians(self.rotation + self.mouth_angle)
        end_angle = math.radians(self.rotation + 360 - self.mouth_angle)
        
        # Draw main circle (PacMan body)
        pygame.draw.circle(screen, self.color, center, self.size // 2)
        
        # Draw mouth (black triangle to create chomping effect)
        if self.mouth_angle > 0:
            mouth_points = [center]
            
            # Calculate mouth edge points
            angle1 = self.rotation + self.mouth_angle
            angle2 = self.rotation - self.mouth_angle
            
            point1_x = center[0] + math.cos(math.radians(angle1)) * (self.size // 2 + 2)
            point1_y = center[1] + math.sin(math.radians(angle1)) * (self.size // 2 + 2)
            
            point2_x = center[0] + math.cos(math.radians(angle2)) * (self.size // 2 + 2)
            point2_y = center[1] + math.sin(math.radians(angle2)) * (self.size // 2 + 2)
            
            mouth_points.append((point1_x, point1_y))
            mouth_points.append((point2_x, point2_y))
            
            pygame.draw.polygon(screen, COLORS['bg'], mouth_points)
        
        # Draw eye
        eye_offset = 8
        eye_angle = self.rotation + 30 if self.rotation != 180 else self.rotation - 30
        eye_x = center[0] + math.cos(math.radians(eye_angle)) * eye_offset
        eye_y = center[1] + math.sin(math.radians(eye_angle)) * eye_offset
        pygame.draw.circle(screen, (0, 0, 0), (int(eye_x), int(eye_y)), 3)
    
    def draw_shield(self, screen):
        """Draw shield effect around PacMan."""
        center = (int(self.x), int(self.y))
        shield_radius = self.size // 2 + 8
        
        # Draw pulsing shield circle
        for i in range(3):
            alpha = 100 - i * 30
            radius = shield_radius + i * 3
            pygame.draw.circle(screen, COLORS['powerup_shield'], center, radius, 2)
    
    def draw_speed_trail(self, screen):
        """Draw motion trail when speed boosted."""
        trail_length = 5
        for i in range(trail_length):
            alpha = 255 - (i * 50)
            trail_x = self.x - (self.direction.x * i * 8)
            trail_y = self.y - (self.direction.y * i * 8)
            
            # Draw fading circles behind player
            color = COLORS['powerup_speed']
            radius = max(2, self.size // 2 - i * 2)
            pygame.draw.circle(screen, color, (int(trail_x), int(trail_y)), radius, 2)
    
    def get_rect(self):
        """Get collision rectangle for PacMan."""
        return pygame.Rect(
            self.x - self.size // 2,
            self.y - self.size // 2,
            self.size,
            self.size
        )