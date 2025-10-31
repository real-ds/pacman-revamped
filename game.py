# game.py
import pygame
import sys
from config import *
from entities.player import Player
from entities.ghost_ai import RedGhost, PinkGhost, BlueGhost, OrangeGhost
from levels.maze import Maze

class Game:
    def __init__(self):
        """Initialize the game."""
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("PacMan 2025 - Retro Future")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.current_level = 1
        self.score = 0
        self.combo = 0
        self.lives = 3
        self.level_complete = False
        self.completion_timer = 0
        
        # Define safe spawn positions (based on LEVEL_1_MAZE analysis)
        self.PLAYER_SPAWN = (12, 14)  # Safe position with pellets
        self.GHOST_SPAWNS = [
            (10, 11),  # Red - ghost house left
            (11, 9),  # Pink - ghost house center-left
            (12, 11),  # Blue - ghost house center-right
            (11, 8),  # Orange - ghost house top (where 0 exists)
        ]
        
        # Initialize game systems
        self.init_game_systems()
        
    def init_game_systems(self):
        """Initialize all game systems."""
        # Initialize maze
        self.maze = Maze(self.current_level)
        
        # Initialize player at safe starting position
        self.player = Player(self.PLAYER_SPAWN[0], self.PLAYER_SPAWN[1])
        
        # Initialize ghosts at verified safe positions
        self.ghosts = [
            RedGhost(self.GHOST_SPAWNS[0][0], self.GHOST_SPAWNS[0][1]),
            PinkGhost(self.GHOST_SPAWNS[1][0], self.GHOST_SPAWNS[1][1]),
            BlueGhost(self.GHOST_SPAWNS[2][0], self.GHOST_SPAWNS[2][1]),
            OrangeGhost(self.GHOST_SPAWNS[3][0], self.GHOST_SPAWNS[3][1])
        ]
        
        # Game state for ghosts
        self.game_state = {
            'freeze_active': False,
            'power_pellet_active': False,
        }
        
        # Debug: Verify spawn positions
        print(f"🎮 Player spawned at: {self.PLAYER_SPAWN} - Cell: {self.maze.get_cell(*self.PLAYER_SPAWN)}")
        for i, ghost in enumerate(self.ghosts):
            pos = self.GHOST_SPAWNS[i]
            cell_value = self.maze.get_cell(pos[0], pos[1])
            cell_name = {0: "Empty", 1: "WALL", 2: "Pellet", 3: "Power", 4: "Key"}.get(cell_value, "Unknown")
            print(f"👻 {ghost.name} spawned at: {pos} - Cell: {cell_value} ({cell_name})")
    
    def handle_events(self):
        """Handle input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    return False
                
                # Test power-ups with number keys
                if event.key == pygame.K_1:
                    self.player.activate_powerup('speed')
                    print("⚡ Speed Boost Activated!")
                elif event.key == pygame.K_2:
                    self.player.activate_powerup('shield')
                    print("🛡️ Shield Activated!")
                elif event.key == pygame.K_3:
                    self.player.activate_powerup('freeze')
                    self.game_state['freeze_active'] = True
                    print("❄️ Freeze Activated!")
                
                # Level switching for testing
                if event.key == pygame.K_n:
                    self.next_level()
        
        return True
    
    def reset_positions(self):
        """Reset player and ghost positions to spawn points."""
        # Reset player
        self.player.grid_x = self.PLAYER_SPAWN[0]
        self.player.grid_y = self.PLAYER_SPAWN[1]
        self.player.x = self.PLAYER_SPAWN[0] * CELL_SIZE + CELL_SIZE // 2
        self.player.y = self.PLAYER_SPAWN[1] * CELL_SIZE + CELL_SIZE // 2 + MAZE_OFFSET_Y
        self.player.direction = pygame.Vector2(0, 0)
        self.player.next_direction = pygame.Vector2(0, 0)
        
        # Reset ghosts
        for i, ghost in enumerate(self.ghosts):
            spawn_pos = self.GHOST_SPAWNS[i]
            ghost.grid_x = spawn_pos[0]
            ghost.grid_y = spawn_pos[1]
            ghost.x = spawn_pos[0] * CELL_SIZE + CELL_SIZE // 2
            ghost.y = spawn_pos[1] * CELL_SIZE + CELL_SIZE // 2 + MAZE_OFFSET_Y
            ghost.state = 'scatter'
            ghost.color = ghost.original_color
            ghost.speed = ghost.base_speed
            ghost.direction = pygame.Vector2(1, 0)  # Start moving right
            ghost.state_timer = 0
            
            # Verify position after reset
            cell = self.maze.get_cell(spawn_pos[0], spawn_pos[1])
            if cell == 1:
                print(f"⚠️ WARNING: {ghost.name} reset to WALL at {spawn_pos}!")
    
    def next_level(self):
        """Load next level."""
        self.current_level = (self.current_level % 4) + 1
        self.maze = Maze(self.current_level)
        self.combo = 0
        
        # Reset positions
        self.reset_positions()
        
        # Level 3+ ghosts get power-ups
        if self.current_level >= 3:
            self.ghosts[0].activate_powerup('speed', 999)  # Red gets permanent speed
            self.ghosts[2].activate_powerup('phase', 999)  # Blue can phase through walls
            print("⚡ Ghosts powered up for Level 3+!")
        
        print(f"📍 Level {self.current_level} loaded!")
    
    def update(self, dt):
        """Update game logic."""
        # If level is complete, wait before advancing
        if self.level_complete:
            self.completion_timer += dt
            if self.completion_timer >= 2.0:
                self.level_complete = False
                self.completion_timer = 0
                self.next_level()
            return
        
        # Update freeze state
        if 'freeze' in self.player.active_powerups:
            self.game_state['freeze_active'] = True
        else:
            self.game_state['freeze_active'] = False
        
        # Update power pellet state
        if 'power_pellet' in self.player.active_powerups:
            self.game_state['power_pellet_active'] = True
        else:
            self.game_state['power_pellet_active'] = False
        
        self.maze.update(dt)
        
        # Update player and get collected items
        collected_items = self.player.update(dt, self.maze)
        
        # Process collected items
        for item in collected_items:
            if item == 'pellet':
                self.score += SCORE_PELLET
                self.combo += 1
            elif item == 'power_pellet':
                self.score += SCORE_POWER_PELLET
                self.combo += 1
                # Make all ghosts frightened
                for ghost in self.ghosts:
                    ghost.enter_frightened_mode()
                print("👻 Power Pellet! Ghosts are frightened!")
            elif item == 'key':
                self.score += SCORE_KEY
                print(f"🔑 Key collected! ({self.maze.keys_collected}/{LEVEL_KEYS_REQUIRED})")
        
        # Update ghosts
        for ghost in self.ghosts:
            ghost.update(dt, self.player, self.maze, self.game_state)
            
            # Check collision with player
            if ghost.collides_with(self.player):
                self.handle_ghost_collision(ghost)
        
        # Check level completion
        if self.current_level == 1:
            if self.maze.pellets_remaining == 0 and self.maze.power_pellets_remaining == 0:
                print("🎉 LEVEL 1 COMPLETE! 🎉")
                print(f"Final Score: {self.score}")
                self.level_complete = True
        elif self.current_level == 2:
            if self.maze.keys_collected >= LEVEL_KEYS_REQUIRED:
                print(f"🎉 LEVEL 2 COMPLETE! 🎉")
                print(f"Collected all keys!")
                self.level_complete = True
    
    def handle_ghost_collision(self, ghost):
        """
        Handle collision between player and ghost.
        
        Args:
            ghost: Ghost that collided with player
        """
        if ghost.state == 'frightened':
            # Player eats ghost
            self.score += SCORE_GHOST
            self.combo += 1
            ghost.enter_eaten_mode()
            print(f"👻 Ate {ghost.name}! +{SCORE_GHOST} points!")
        elif ghost.state != 'eaten':
            # Ghost catches player
            if self.player.has_shield:
                # Shield protects player once
                self.player.has_shield = False
                print("🛡️ Shield protected you!")
            else:
                # Lose a life
                self.lives -= 1
                print(f"💀 Caught by {ghost.name}! Lives remaining: {self.lives}")
                
                if self.lives <= 0:
                    print("🎮 GAME OVER!")
                    self.running = False
                else:
                    # Reset positions using the new method
                    print("🔄 Resetting positions...")
                    self.reset_positions()
    
    def render(self):
        """Render everything to screen."""
        # Clear screen with background color
        self.screen.fill(COLORS['bg'])
        
        # Draw HUD area
        self.draw_hud()
        
        # Render maze
        self.maze.render(self.screen)
        
        # Render ghosts
        for ghost in self.ghosts:
            ghost.render(self.screen)
        
        # Render player (on top of ghosts)
        self.player.render(self.screen)
        
        # Draw level complete overlay if applicable
        if self.level_complete:
            self.draw_level_complete_message()
        
        # Draw instructions
        self.draw_instructions()
        
        pygame.display.flip()
    
    def draw_hud(self):
        """Draw HUD elements."""
        font = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 28)
        
        # Score
        score_text = font.render(f"Score: {self.score}", True, COLORS['ui_text'])
        self.screen.blit(score_text, (20, 20))
        
        # Combo
        if self.combo > 0:
            combo_text = font_small.render(f"Combo x{self.combo}", True, COLORS['combo'])
            self.screen.blit(combo_text, (20, 55))
        
        # Level
        level_text = font.render(f"Level: {self.current_level}", True, COLORS['ui_text'])
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - 50, 20))
        
        # Lives
        lives_text = font.render(f"Lives: {self.lives}", True, COLORS['ui_text'])
        self.screen.blit(lives_text, (SCREEN_WIDTH - 150, 20))
        
        # Level-specific info
        if self.current_level == 1:
            pellets_text = font_small.render(
                f"Pellets: {self.maze.pellets_remaining + self.maze.power_pellets_remaining}", 
                True, COLORS['pellet']
            )
            self.screen.blit(pellets_text, (SCREEN_WIDTH // 2 - 70, 55))
        elif self.current_level == 2:
            keys_text = font_small.render(
                f"Keys: {self.maze.keys_collected}/{LEVEL_KEYS_REQUIRED}", 
                True, COLORS['combo']
            )
            self.screen.blit(keys_text, (SCREEN_WIDTH // 2 - 60, 55))
        
        # Ghost AI state indicators
        self.draw_ghost_indicators()
    
    def draw_ghost_indicators(self):
        """Draw AI state for each ghost."""
        font_tiny = pygame.font.Font(None, 20)
        x_offset = 20
        y_start = SCREEN_HEIGHT - 120
        
        for i, ghost in enumerate(self.ghosts):
            y_pos = y_start + i * 25
            
            # Ghost name and state
            state_colors = {
                'chase': (255, 100, 100),
                'scatter': (100, 200, 255),
                'frightened': (150, 150, 255),
                'eaten': (100, 100, 100)
            }
            color = state_colors.get(ghost.state, COLORS['ui_text'])
            
            # Show position for debugging
            text = font_tiny.render(
                f"{ghost.name}: {ghost.state.upper()} ({ghost.grid_x},{ghost.grid_y})", 
                True, color
            )
            self.screen.blit(text, (x_offset, y_pos))
            
            # Intelligence level
            if ghost.intelligence_level > 0:
                intel_text = font_tiny.render(
                    f"⭐x{ghost.intelligence_level}", 
                    True, COLORS['combo']
                )
                self.screen.blit(intel_text, (x_offset + 200, y_pos))
    
    def draw_level_complete_message(self):
        """Draw level completion message."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        font_large = pygame.font.Font(None, 72)
        font_small = pygame.font.Font(None, 36)
        
        complete_text = font_large.render("LEVEL COMPLETE!", True, COLORS['combo'])
        complete_rect = complete_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        self.screen.blit(complete_text, complete_rect)
        
        score_text = font_small.render(f"Score: {self.score}", True, COLORS['ui_text'])
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        next_text = font_small.render("Loading next level...", True, COLORS['ui_text'])
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(next_text, next_rect)
    
    def draw_instructions(self):
        """Draw control instructions."""
        font = pygame.font.Font(None, 24)
        instructions = [
            "WASD/Arrows - Move | 1-Speed 2-Shield 3-Freeze | N-Next Level | ESC-Quit"
        ]
        
        y_offset = SCREEN_HEIGHT - 30
        for text in instructions:
            surface = font.render(text, True, COLORS['ui_text'])
            text_rect = surface.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(surface, text_rect)
            y_offset += 25
    
    def run(self):
        """Main game loop iteration."""
        dt = self.clock.tick(FPS) / 1000.0
        
        if not self.handle_events():
            return False
        
        self.update(dt)
        self.render()
        
        return self.running