# entities/ghost_ai.py
import pygame
import random
from entities.ghost import Ghost
from config import *

class RedGhost(Ghost):
    """Red Ghost - Direct Chaser (Blinky)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, 'red', COLORS['ghost_red'])
        self.name = "Blinky"
    
    def ai_decision(self, player, maze):
        """
        Red ghost AI - Direct pursuit.
        Always chases player's current position.
        """
        if self.state == 'scatter':
            self.target_pos = self.scatter_target
        elif self.state == 'chase':
            # Directly target player's current position
            self.target_pos = (player.grid_x, player.grid_y)
        elif self.state == 'frightened':
            # Run to random corner
            corners = [(2, 2), (22, 2), (2, 18), (22, 18)]
            self.target_pos = random.choice(corners)
        
        self.next_direction = self.get_direction_to_target(maze)


class PinkGhost(Ghost):
    """Pink Ghost - Pattern Predictor (Pinky)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, 'pink', COLORS['ghost_pink'])
        self.name = "Pinky"
        self.player_move_history = []
    
    def ai_decision(self, player, maze):
        """
        Pink ghost AI - Predicts player movement.
        Analyzes last 5 moves to predict where player is going.
        """
        # Record player position
        self.player_move_history.append((player.grid_x, player.grid_y))
        if len(self.player_move_history) > PATTERN_MEMORY_LENGTH:
            self.player_move_history.pop(0)
        
        if self.state == 'scatter':
            self.target_pos = self.scatter_target
        elif self.state == 'chase':
            # Predict where player is heading
            predicted_pos = self.predict_player_position(player)
            self.target_pos = predicted_pos
        elif self.state == 'frightened':
            # Move away from player
            away_x = self.grid_x + (self.grid_x - player.grid_x)
            away_y = self.grid_y + (self.grid_y - player.grid_y)
            self.target_pos = (
                max(0, min(24, away_x)),
                max(0, min(20, away_y))
            )
        
        self.next_direction = self.get_direction_to_target(maze)
    
    def predict_player_position(self, player):
        """
        Predict where player will be based on movement history.
        
        Returns:
            tuple: (x, y) predicted position
        """
        if len(self.player_move_history) < 2:
            return (player.grid_x, player.grid_y)
        
        # Calculate average direction over last moves
        dx_sum = 0
        dy_sum = 0
        for i in range(1, len(self.player_move_history)):
            prev = self.player_move_history[i - 1]
            curr = self.player_move_history[i]
            dx_sum += curr[0] - prev[0]
            dy_sum += curr[1] - prev[1]
        
        # Predict 4 tiles ahead in that direction
        prediction_distance = 4
        predicted_x = player.grid_x + int(dx_sum / len(self.player_move_history) * prediction_distance)
        predicted_y = player.grid_y + int(dy_sum / len(self.player_move_history) * prediction_distance)
        
        # Clamp to maze bounds
        predicted_x = max(0, min(24, predicted_x))
        predicted_y = max(0, min(20, predicted_y))
        
        return (predicted_x, predicted_y)


class BlueGhost(Ghost):
    """Blue Ghost - Route Blocker (Inky)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, 'blue', COLORS['ghost_blue'])
        self.name = "Inky"
    
    def ai_decision(self, player, maze):
        """
        Blue ghost AI - Blocks escape routes.
        Positions itself to cut off player's escape.
        """
        if self.state == 'scatter':
            self.target_pos = self.scatter_target
        elif self.state == 'chase':
            # Find nearest escape route and block it
            escape_route = self.find_nearest_escape_route(player, maze)
            self.target_pos = escape_route
        elif self.state == 'frightened':
            # Patrol along edges
            edges = [(1, 1), (23, 1), (23, 19), (1, 19)]
            self.target_pos = min(edges, 
                                key=lambda pos: abs(pos[0] - self.grid_x) + abs(pos[1] - self.grid_y))
        
        self.next_direction = self.get_direction_to_target(maze)
    
    def find_nearest_escape_route(self, player, maze):
        """
        Find the nearest escape route from player and block it.
        
        Returns:
            tuple: (x, y) position to block
        """
        # Get player's possible moves
        possible_moves = [
            (player.grid_x, player.grid_y - 2),  # Up
            (player.grid_x, player.grid_y + 2),  # Down
            (player.grid_x - 2, player.grid_y),  # Left
            (player.grid_x + 2, player.grid_y),  # Right
        ]
        
        # Filter valid moves
        valid_escapes = []
        for pos in possible_moves:
            if maze.is_walkable(pos[0], pos[1]):
                valid_escapes.append(pos)
        
        if not valid_escapes:
            return (player.grid_x, player.grid_y)
        
        # Choose escape route closest to us
        nearest = min(valid_escapes,
                     key=lambda pos: abs(pos[0] - self.grid_x) + abs(pos[1] - self.grid_y))
        
        return nearest


class OrangeGhost(Ghost):
    """Orange Ghost - Ambush Splitter (Clyde)"""
    
    def __init__(self, grid_x, grid_y):
        super().__init__(grid_x, grid_y, 'orange', COLORS['ghost_orange'])
        self.name = "Clyde"
        self.split_timer = 0
        self.is_split = False
        self.clone = None
    
    def update(self, dt, player, maze, game_state):
        """Override update to handle splitting behavior."""
        super().update(dt, player, maze, game_state)
        
        # Handle splitting every 15 seconds
        self.split_timer += dt * 1000  # Convert to milliseconds
        if self.split_timer >= ORANGE_SPLIT_INTERVAL and not self.is_split:
            self.split()
            self.split_timer = 0
        
        # Update clone if exists
        if self.clone:
            self.clone.update(dt, player, maze, game_state)
            # Remove clone after 5 seconds
            if self.clone.split_timer > 5000:
                self.clone = None
                self.is_split = False
    
    def ai_decision(self, player, maze):
        """
        Orange ghost AI - Ambush mode.
        Switches between aggressive chase and retreat based on distance.
        """
        # Calculate distance to player
        distance_to_player = abs(self.grid_x - player.grid_x) + abs(self.grid_y - player.grid_y)
        
        if self.state == 'scatter':
            self.target_pos = self.scatter_target
        elif self.state == 'chase':
            # If far from player (>8 tiles), chase aggressively
            if distance_to_player > 8:
                self.target_pos = (player.grid_x, player.grid_y)
            else:
                # If close, retreat to scatter corner (ambush reset)
                self.target_pos = self.scatter_target
        elif self.state == 'frightened':
            # Circle around player at distance
            angle = self.state_timer * 2
            radius = 5
            circle_x = player.grid_x + int(radius * pygame.math.Vector2(1, 0).rotate(angle).x)
            circle_y = player.grid_y + int(radius * pygame.math.Vector2(1, 0).rotate(angle).y)
            self.target_pos = (
                max(0, min(24, circle_x)),
                max(0, min(20, circle_y))
            )
        
        self.next_direction = self.get_direction_to_target(maze)
    
    def split(self):
        """Create a temporary clone ghost."""
        if not self.is_split:
            # Create clone at offset position
            clone_x = max(0, min(24, self.grid_x + random.choice([-2, 2])))
            clone_y = max(0, min(20, self.grid_y + random.choice([-2, 2])))
            
            self.clone = OrangeGhostClone(clone_x, clone_y, self.ghost_type, self.color)
            self.is_split = True
            print(f"{self.name} split into 2!")
    
    def render(self, screen):
        """Render orange ghost and its clone."""
        super().render(screen)
        
        # Render clone if exists
        if self.clone:
            self.clone.render(screen)


class OrangeGhostClone(Ghost):
    """Temporary clone of orange ghost."""
    
    def __init__(self, grid_x, grid_y, ghost_type, color):
        super().__init__(grid_x, grid_y, ghost_type, color)
        self.split_timer = 0
        # Make clone slightly transparent/different
        self.color = tuple(min(255, c + 50) for c in color)
    
    def ai_decision(self, player, maze):
        """Clone mirrors the main orange ghost behavior."""
        distance_to_player = abs(self.grid_x - player.grid_x) + abs(self.grid_y - player.grid_y)
        
        if distance_to_player > 8:
            self.target_pos = (player.grid_x, player.grid_y)
        else:
            self.target_pos = self.scatter_target
        
        self.next_direction = self.get_direction_to_target(maze)
    
    def update(self, dt, player, maze, game_state):
        """Update clone (no splitting for clone)."""
        Ghost.update(self, dt, player, maze, game_state)
        self.split_timer += dt * 1000