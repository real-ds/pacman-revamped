# game.py
import pygame
import sys
from config import *
from entities.player import Player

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
        
        # Initialize game systems
        self.init_game_systems()
        
    def init_game_systems(self):
        """Initialize all game systems."""
        # Initialize player at center of screen
        start_x = MAZE_WIDTH // 2
        start_y = MAZE_HEIGHT // 2
        self.player = Player(start_x, start_y)
        
        # TODO: Add other systems
        # self.level_manager = LevelManager(self.current_level)
        # self.ghosts = []
        # self.particles = ParticleSystem()
        # self.hud = HUD()
    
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
                    print("Speed Boost Activated!")
                elif event.key == pygame.K_2:
                    self.player.activate_powerup('shield')
                    print("Shield Activated!")
                elif event.key == pygame.K_3:
                    self.player.activate_powerup('freeze')
                    print("Freeze Activated!")
        
        return True
    
    def update(self, dt):
        """Update game logic."""
        self.player.update(dt, maze=None)  # We'll add maze later
    
    def render(self):
        """Render everything to screen."""
        # Clear screen with background color
        self.screen.fill(COLORS['bg'])
        
        # Draw simple grid for reference
        self.draw_debug_grid()
        
        # Render player
        self.player.render(self.screen)
        
        # Draw instructions
        self.draw_instructions()
        
        pygame.display.flip()
    
    def draw_debug_grid(self):
        """Draw a simple grid for visual reference."""
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, (30, 30, 60), (x, MAZE_OFFSET_Y), 
                           (x, SCREEN_HEIGHT), 1)
        for y in range(MAZE_OFFSET_Y, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, (30, 30, 60), (0, y), 
                           (SCREEN_WIDTH, y), 1)
    
    def draw_instructions(self):
        """Draw control instructions."""
        font = pygame.font.Font(None, 28)
        instructions = [
            "WASD / Arrow Keys - Move",
            "1 - Speed Boost | 2 - Shield | 3 - Freeze",
            "ESC - Quit"
        ]
        
        y_offset = 10
        for text in instructions:
            surface = font.render(text, True, COLORS['ui_text'])
            self.screen.blit(surface, (10, y_offset))
            y_offset += 25
    
    def run(self):
        """Main game loop iteration."""
        dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds
        
        if not self.handle_events():
            return False
        
        self.update(dt)
        self.render()
        
        return self.running