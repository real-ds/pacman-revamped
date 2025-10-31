# main.py
import asyncio
import pygame
from game import Game

async def main():
    """
    Main entry point for the game.
    Uses asyncio for Pygbag web compatibility.
    """
    pygame.init()
    game = Game()
    
    # Game loop
    running = True
    while running:
        running = game.run()
        await asyncio.sleep(0)  # Required for Pygbag
    
    pygame.quit()

# Run the game
if __name__ == "__main__":
    asyncio.run(main())