#!/usr/bin/env python3
"""Coffee Shop — a coffee shop management game."""

import sys
import pygame
from src.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from src.game import Game


def main():
    pygame.init()
    pygame.display.set_caption("Coffee Shop")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    # Draw a loading screen
    screen.fill((45, 28, 20))
    font = pygame.font.SysFont("Arial", 36, bold=True)
    surf = font.render("Coffee Shop", True, (255, 248, 220))
    screen.blit(surf, (SCREEN_WIDTH // 2 - surf.get_width() // 2,
                       SCREEN_HEIGHT // 2 - surf.get_height() // 2))
    sub = pygame.font.SysFont("Arial", 18).render("Loading...", True, (180, 140, 80))
    screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2,
                      SCREEN_HEIGHT // 2 + 50))
    pygame.display.flip()

    game = Game(screen)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 0.05)  # cap at 50ms to avoid spiral of death

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
                break
            game.handle_event(event)

        game.update(dt)
        game.draw()
        pygame.display.flip()

    game._save()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
